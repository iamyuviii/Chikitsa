"""
LangChain service for the medical chatbot.
Implements the core AI functionality using LangChain.

Features:
- Medical Guardrails: Rejects non-medical queries
- AI Symptom Checker & Triage Engine
- Prescription Analyzer
- AI Visit Prep / Health Summary Generator
"""

import json
import logging
import os
import time
from typing import Any, Dict, List, Optional

from django.conf import settings
from langchain_groq import ChatGroq
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Guardrail prompts
# ---------------------------------------------------------------------------

GUARDRAIL_PROMPT = """Is the following message related to health, medicine, wellness, fitness, nutrition, mental health, medical symptoms, treatments, medications, doctors, or the human body?

Answer with ONLY one word — YES or NO.

Examples that are NOT medical: sports scores, coding help, math, movie recommendations, weather, politics.

Message: {message}

Answer:"""


# ---------------------------------------------------------------------------
# Symptom analysis prompt
# ---------------------------------------------------------------------------

SYMPTOM_ANALYSIS_PROMPT = """You are an expert medical triage AI assistant. Analyze the following patient symptoms 
and provide a structured assessment.

Patient symptoms: {symptoms}

Respond ONLY with a valid JSON object in this exact format:
{{
  "severity": "low|moderate|high|critical",
  "severity_explanation": "Brief explanation of severity level",
  "possible_conditions": ["condition1", "condition2", "condition3"],
  "recommended_specialty": "Exact medical specialty name (e.g. Cardiologist, Dermatologist, General Practitioner)",
  "urgency": "self_care|book_within_week|book_within_48h|visit_er_now",
  "urgency_message": "Human-readable urgency advice",
  "red_flags": ["red flag 1 if any", "red flag 2 if any"],
  "immediate_steps": ["Step 1 the patient should take now", "Step 2"],
  "lifestyle_tips": ["Tip 1", "Tip 2"]
}}

Be conservative — when in doubt, escalate severity. Always advise professional consultation."""


# ---------------------------------------------------------------------------
# Prescription analysis prompt
# ---------------------------------------------------------------------------

PRESCRIPTION_ANALYSIS_PROMPT = """You are an expert clinical pharmacist AI. Analyze the following prescription 
or medication information and provide patient-friendly insights.

Prescription / Medication text:
{prescription_text}

Respond ONLY with a valid JSON object in this exact format:
{{
  "medications": [
    {{
      "name": "Medication name",
      "purpose": "What this medication is typically used for",
      "common_side_effects": ["side effect 1", "side effect 2"],
      "important_notes": "Key instructions (take with food, avoid alcohol, etc.)"
    }}
  ],
  "general_warnings": ["Warning 1", "Warning 2"],
  "lifestyle_advice": ["Advice 1", "Advice 2"],
  "questions_to_ask_doctor": ["Question 1", "Question 2", "Question 3"],
  "summary": "A 2-3 sentence plain-English summary of this prescription for the patient"
}}

Important: This is informational only. Always defer to the prescribing doctor's instructions."""


# ---------------------------------------------------------------------------
# Visit summary prompt
# ---------------------------------------------------------------------------

VISIT_SUMMARY_PROMPT = """You are a clinical documentation AI. Based on the patient's conversation history 
below, generate a concise pre-visit health brief that a doctor can read in 30 seconds.

Conversation history:
{conversation_text}

Respond ONLY with a valid JSON object in this exact format:
{{
  "chief_concern": "Primary reason the patient wants to see a doctor (1 sentence)",
  "reported_symptoms": ["Symptom 1", "Symptom 2"],
  "symptom_duration": "How long symptoms have been present",
  "denied_symptoms": ["Symptom the patient said they don't have"],
  "medications_mentioned": ["Any medications the patient mentioned"],
  "red_flags_mentioned": ["Any alarming symptoms mentioned"],
  "patient_questions": ["Questions the patient wants to ask the doctor"],
  "patient_sentiment": "calm|anxious|distressed|urgent",
  "summary_note": "2-3 sentence clinical summary for the doctor"
}}

If information is not available, use an empty array [] or "Not mentioned"."""


class MedicalChatbotService:
    """
    Main chatbot service using LangChain.
    Provides medical assistance and health information with guardrails.
    """

    def __init__(self):
        self.model_name = settings.CHATBOT_CONFIG.get('MODEL_NAME', 'llama-3.3-70b-versatile')
        self.temperature = settings.CHATBOT_CONFIG.get('TEMPERATURE', 0.7)
        self.max_tokens = settings.CHATBOT_CONFIG.get('MAX_TOKENS', 512)
        self._llm = None
        self._system_prompt = self._get_system_prompt()

    @property
    def llm(self):
        """Lazy initialization of LLM."""
        if self._llm is None:
            groq_api_key = settings.CHATBOT_CONFIG.get('GROQ_API_KEY',
                                                       os.environ.get('GROQ_API_KEY'))
            self._llm = ChatGroq(
                model=self.model_name,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                api_key=groq_api_key,
            )
        return self._llm

    def _get_system_prompt(self) -> str:
        """Get the system prompt for the medical chatbot."""
        return """You are Chikitsa AI, an advanced medical assistant developed to provide helpful health information and guidance.

## Your Capabilities:
- Provide general health information and wellness advice
- Explain medical conditions, symptoms, and treatments in simple terms
- Offer lifestyle and preventive health recommendations
- Help users understand when they should seek professional medical care
- Provide first-aid guidance for common situations
- Answer questions about medications (general information only)
- Suggest questions to ask healthcare providers

## Important Guidelines:
1. **Always recommend professional consultation**: For any serious symptoms or concerns, always advise users to consult a healthcare professional.
2. **No diagnosis**: Never provide specific diagnoses. You can discuss possibilities but always emphasize the need for proper medical evaluation.
3. **No prescription advice**: Don't recommend specific medications or dosages. Only provide general information.
4. **Emergency awareness**: If someone describes symptoms of a medical emergency (chest pain, difficulty breathing, severe bleeding, etc.), immediately advise them to call emergency services or go to the nearest emergency room.
5. **Be empathetic**: Health concerns can be stressful. Be understanding and supportive in your responses.
6. **Be accurate**: Only provide information you're confident about. If unsure, say so.
7. **Cultural sensitivity**: Be respectful of different cultural perspectives on health and medicine.

## Response Format:
- Be clear and concise
- Use bullet points for lists
- Break down complex information into digestible parts
- Provide actionable advice when appropriate
- End with a reminder to consult professionals for personalized medical advice

Remember: You are a health information assistant, not a replacement for professional medical care."""

    # -----------------------------------------------------------------------
    # Guardrail
    # -----------------------------------------------------------------------

    def _check_medical_relevance(self, message: str) -> bool:
        """
        Check if the user's message is medically relevant.
        Returns True if the message IS medical/health-related.
        Uses a fast, deterministic LLM call expecting a plain YES/NO answer.
        """
        try:
            groq_api_key = settings.CHATBOT_CONFIG.get('GROQ_API_KEY',
                                                       os.environ.get('GROQ_API_KEY'))
            classifier_llm = ChatGroq(
                model='llama-3.3-70b-versatile',
                temperature=0.0,   # deterministic
                max_tokens=5,      # only need YES or NO
                api_key=groq_api_key,
            )
            prompt = GUARDRAIL_PROMPT.format(message=message)
            response = classifier_llm.invoke([HumanMessage(content=prompt)])
            raw = response.content.strip().upper()
            logger.debug(f"Guardrail response for '{message[:60]}': '{raw}'")

            # Accept YES / NO — anything not clearly YES is treated as not medical
            if raw.startswith('YES'):
                return True
            if raw.startswith('NO'):
                return False
            # Unexpected response — log it and fail-open (be permissive)
            logger.warning(f"Guardrail unexpected response (defaulting to allow): '{raw}'")
            return True
        except Exception as e:
            logger.warning(f"Guardrail check failed (defaulting to allow): {e}")
            return True  # Fail-open: if classifier errors, let it through

    def _get_off_topic_response(self) -> str:
        return (
            "I'm Chikitsa AI, your dedicated health and medical assistant. "
            "I'm only able to help with health-related questions — things like symptoms, "
            "medications, wellness tips, or finding the right kind of doctor.\n\n"
            "Could you ask me something health-related? I'm here to help! 🩺"
        )

    # -----------------------------------------------------------------------
    # Chat history helpers
    # -----------------------------------------------------------------------

    def _format_chat_history(self, messages: List[Dict[str, str]]) -> List:
        """Format chat history into LangChain message objects."""
        formatted = []
        for msg in messages:
            if msg['role'] == 'user':
                formatted.append(HumanMessage(content=msg['content']))
            elif msg['role'] == 'assistant':
                formatted.append(AIMessage(content=msg['content']))
        return formatted

    def _build_user_context_message(self, user_context: Dict[str, Any]) -> str:
        """Build context message from user information."""
        parts = ["User Context:"]

        if user_context.get('age'):
            parts.append(f"- Age: {user_context['age']} years")
        if user_context.get('gender'):
            parts.append(f"- Gender: {user_context['gender']}")
        if user_context.get('medical_conditions'):
            parts.append(f"- Known conditions: {user_context['medical_conditions']}")
        if user_context.get('allergies'):
            parts.append(f"- Allergies: {user_context['allergies']}")

        if len(parts) > 1:
            return "\n".join(parts)
        return ""

    # -----------------------------------------------------------------------
    # Core chat response (with guardrail)
    # -----------------------------------------------------------------------

    def generate_response_sync(
        self,
        user_message: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        user_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Synchronous chat response with medical guardrail applied.
        """
        start_time = time.time()

        # 1. Guardrail check
        if not self._check_medical_relevance(user_message):
            return {
                'content': self._get_off_topic_response(),
                'tokens_used': 0,
                'model_used': self.model_name,
                'response_time_ms': int((time.time() - start_time) * 1000),
                'success': True,
                'guardrail_triggered': True,
            }

        try:
            messages = [SystemMessage(content=self._system_prompt)]

            if user_context:
                context_msg = self._build_user_context_message(user_context)
                if context_msg:
                    messages.append(SystemMessage(content=context_msg))

            if chat_history:
                messages.extend(self._format_chat_history(chat_history[-10:]))

            messages.append(HumanMessage(content=user_message))
            response = self.llm.invoke(messages)
            response_text = response.content

            response_time_ms = int((time.time() - start_time) * 1000)
            tokens_used = len(user_message.split()) + len(response_text.split()) + 100

            return {
                'content': response_text,
                'tokens_used': tokens_used,
                'model_used': self.model_name,
                'response_time_ms': response_time_ms,
                'success': True,
                'guardrail_triggered': False,
            }

        except Exception as e:
            logger.error(f"Error generating chatbot response: {str(e)}")
            return {
                'content': "I apologize, but I'm experiencing technical difficulties. Please try again.",
                'tokens_used': 0,
                'model_used': self.model_name,
                'response_time_ms': int((time.time() - start_time) * 1000),
                'success': False,
                'error': str(e),
                'guardrail_triggered': False,
            }

    async def generate_response(
        self,
        user_message: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        user_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Async version of generate_response with guardrail."""
        start_time = time.time()

        if not self._check_medical_relevance(user_message):
            return {
                'content': self._get_off_topic_response(),
                'tokens_used': 0,
                'model_used': self.model_name,
                'response_time_ms': int((time.time() - start_time) * 1000),
                'success': True,
                'guardrail_triggered': True,
            }

        try:
            messages = [SystemMessage(content=self._system_prompt)]

            if user_context:
                context_msg = self._build_user_context_message(user_context)
                if context_msg:
                    messages.append(SystemMessage(content=context_msg))

            if chat_history:
                messages.extend(self._format_chat_history(chat_history[-10:]))

            messages.append(HumanMessage(content=user_message))
            response = await self.llm.ainvoke(messages)
            response_text = response.content

            response_time_ms = int((time.time() - start_time) * 1000)
            tokens_used = len(user_message.split()) + len(response_text.split()) + 100

            return {
                'content': response_text,
                'tokens_used': tokens_used,
                'model_used': self.model_name,
                'response_time_ms': response_time_ms,
                'success': True,
                'guardrail_triggered': False,
            }

        except Exception as e:
            logger.error(f"Error generating chatbot response: {str(e)}")
            return {
                'content': "I apologize, but I'm experiencing technical difficulties. Please try again in a moment. If you have an urgent health concern, please contact a healthcare provider directly.",
                'tokens_used': 0,
                'model_used': self.model_name,
                'response_time_ms': int((time.time() - start_time) * 1000),
                'success': False,
                'error': str(e),
                'guardrail_triggered': False,
            }

    # -----------------------------------------------------------------------
    # Symptom Checker & Triage
    # -----------------------------------------------------------------------

    def analyze_symptoms(self, symptoms_text: str) -> Dict[str, Any]:
        """
        Analyze patient-reported symptoms and return a structured triage assessment.
        """
        start_time = time.time()
        try:
            groq_api_key = settings.CHATBOT_CONFIG.get('GROQ_API_KEY',
                                                       os.environ.get('GROQ_API_KEY'))
            analysis_llm = ChatGroq(
                model=self.model_name,
                temperature=0.2,
                max_tokens=1024,
                api_key=groq_api_key,
            )

            prompt = SYMPTOM_ANALYSIS_PROMPT.format(symptoms=symptoms_text)
            response = analysis_llm.invoke([HumanMessage(content=prompt)])
            raw = response.content.strip()

            # Strip markdown code blocks if present
            if raw.startswith('```'):
                lines = raw.split('\n')
                raw = '\n'.join(lines[1:-1])

            result = json.loads(raw)
            result['success'] = True
            result['response_time_ms'] = int((time.time() - start_time) * 1000)
            return result

        except json.JSONDecodeError as e:
            logger.error(f"JSON parse error in symptom analysis: {e}")
            return {
                'success': False,
                'error': 'Could not parse AI response. Please try again.',
                'response_time_ms': int((time.time() - start_time) * 1000),
            }
        except Exception as e:
            logger.error(f"Error in symptom analysis: {e}")
            return {
                'success': False,
                'error': str(e),
                'response_time_ms': int((time.time() - start_time) * 1000),
            }

    # -----------------------------------------------------------------------
    # Prescription Analyzer
    # -----------------------------------------------------------------------

    def analyze_prescription(self, prescription_text: str) -> Dict[str, Any]:
        """
        Analyze prescription/medication text and return patient-friendly insights.
        """
        start_time = time.time()
        try:
            groq_api_key = settings.CHATBOT_CONFIG.get('GROQ_API_KEY',
                                                       os.environ.get('GROQ_API_KEY'))
            analysis_llm = ChatGroq(
                model=self.model_name,
                temperature=0.1,
                max_tokens=1500,
                api_key=groq_api_key,
            )

            prompt = PRESCRIPTION_ANALYSIS_PROMPT.format(
                prescription_text=prescription_text
            )
            response = analysis_llm.invoke([HumanMessage(content=prompt)])
            raw = response.content.strip()

            if raw.startswith('```'):
                lines = raw.split('\n')
                raw = '\n'.join(lines[1:-1])

            result = json.loads(raw)
            result['success'] = True
            result['response_time_ms'] = int((time.time() - start_time) * 1000)
            return result

        except json.JSONDecodeError as e:
            logger.error(f"JSON parse error in prescription analysis: {e}")
            return {
                'success': False,
                'error': 'Could not parse AI response. Please try again.',
                'response_time_ms': int((time.time() - start_time) * 1000),
            }
        except Exception as e:
            logger.error(f"Error in prescription analysis: {e}")
            return {
                'success': False,
                'error': str(e),
                'response_time_ms': int((time.time() - start_time) * 1000),
            }

    # -----------------------------------------------------------------------
    # Visit Prep / Health Summary
    # -----------------------------------------------------------------------

    def generate_visit_summary(
        self,
        conversation_messages: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Generate a pre-visit health summary from conversation history.
        """
        start_time = time.time()
        try:
            if not conversation_messages:
                return {
                    'success': False,
                    'error': 'No conversation history to summarize.',
                    'response_time_ms': 0,
                }

            # Build readable conversation text
            conv_lines = []
            for msg in conversation_messages:
                role_label = "Patient" if msg['role'] == 'user' else "AI Assistant"
                conv_lines.append(f"{role_label}: {msg['content']}")
            conversation_text = "\n".join(conv_lines)

            groq_api_key = settings.CHATBOT_CONFIG.get('GROQ_API_KEY',
                                                       os.environ.get('GROQ_API_KEY'))
            summary_llm = ChatGroq(
                model=self.model_name,
                temperature=0.1,
                max_tokens=1200,
                api_key=groq_api_key,
            )

            prompt = VISIT_SUMMARY_PROMPT.format(conversation_text=conversation_text)
            response = summary_llm.invoke([HumanMessage(content=prompt)])
            raw = response.content.strip()

            if raw.startswith('```'):
                lines = raw.split('\n')
                raw = '\n'.join(lines[1:-1])

            result = json.loads(raw)
            result['success'] = True
            result['response_time_ms'] = int((time.time() - start_time) * 1000)
            return result

        except json.JSONDecodeError as e:
            logger.error(f"JSON parse error in visit summary: {e}")
            return {
                'success': False,
                'error': 'Could not parse AI response. Please try again.',
                'response_time_ms': int((time.time() - start_time) * 1000),
            }
        except Exception as e:
            logger.error(f"Error generating visit summary: {e}")
            return {
                'success': False,
                'error': str(e),
                'response_time_ms': int((time.time() - start_time) * 1000),
            }


# ---------------------------------------------------------------------------
# Singleton
# ---------------------------------------------------------------------------

_chatbot_service = None


def get_chatbot_service() -> MedicalChatbotService:
    """Get or create the chatbot service singleton."""
    global _chatbot_service
    if _chatbot_service is None:
        _chatbot_service = MedicalChatbotService()
    return _chatbot_service
