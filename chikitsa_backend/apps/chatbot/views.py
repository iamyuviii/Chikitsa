"""
Views for chatbot app.
Includes main chat, symptom checker, prescription analyzer, and visit summary.
"""

import uuid
from rest_framework import permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Conversation, Message, PrescriptionAnalysis
from .serializers import (
    ChatMessageInputSerializer,
    SymptomCheckerInputSerializer,
    PrescriptionAnalyzerInputSerializer,
    VisitSummaryInputSerializer,
)
from .services import get_chatbot_service


class ChatView(APIView):
    """
    Main chat endpoint for the medical chatbot.
    Includes medical guardrail — non-medical questions are politely redirected.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Send a message to the chatbot and get a response."""
        serializer = ChatMessageInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_message = serializer.validated_data['message']
        conversation_id = serializer.validated_data.get('conversation_id')

        # Get or create conversation
        if conversation_id:
            try:
                conversation = Conversation.objects.get(id=conversation_id)
            except Conversation.DoesNotExist:
                conversation = self._create_conversation(request)
        else:
            conversation = self._create_conversation(request)

        # Save user message
        Message.objects.create(
            conversation=conversation,
            role=Message.Role.USER,
            content=user_message
        )

        # Get chat history
        chat_history = [
            {'role': msg.role, 'content': msg.content}
            for msg in conversation.messages.order_by('created_at')[:20]
        ]

        # Get user context if authenticated
        user_context = None
        if request.user.is_authenticated:
            user_context = self._get_user_context(request.user)

        # Generate response (guardrail is applied inside the service)
        chatbot = get_chatbot_service()
        result = chatbot.generate_response_sync(
            user_message=user_message,
            chat_history=chat_history[:-1],  # Exclude current message
            user_context=user_context
        )

        # Save assistant message
        assistant_msg = Message.objects.create(
            conversation=conversation,
            role=Message.Role.ASSISTANT,
            content=result['content'],
            tokens_used=result['tokens_used'],
            model_used=result['model_used'],
            response_time_ms=result['response_time_ms'],
            guardrail_triggered=result.get('guardrail_triggered', False),
        )

        # Update conversation stats
        conversation.total_messages = conversation.messages.count()
        conversation.total_tokens_used += result['tokens_used']
        conversation.save(update_fields=['total_messages', 'total_tokens_used', 'updated_at'])

        return Response({
            'message_id': assistant_msg.id,
            'content': result['content'],
            'conversation_id': str(conversation.id),
            'tokens_used': result['tokens_used'],
            'response_time_ms': result['response_time_ms'],
            'guardrail_triggered': result.get('guardrail_triggered', False),
        }, status=status.HTTP_200_OK)

    def _create_conversation(self, request):
        """Create a new conversation."""
        return Conversation.objects.create(
            user=request.user if request.user.is_authenticated else None,
            session_id=str(uuid.uuid4()),
            title='New Conversation'
        )

    def _get_user_context(self, user):
        """Get user context for personalized responses."""
        context = {}

        if hasattr(user, 'date_of_birth') and user.date_of_birth:
            from apps.core.utils import calculate_age
            context['age'] = calculate_age(user.date_of_birth)

        if hasattr(user, 'gender') and user.gender:
            context['gender'] = user.gender

        return context if context else None


class SymptomCheckerView(APIView):
    """
    AI Symptom Checker & Triage Engine.
    POST /api/v1/chatbot/symptoms/
    Returns a structured triage assessment with severity, possible conditions,
    recommended specialty, urgency level, and actionable steps.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = SymptomCheckerInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        symptoms = serializer.validated_data['symptoms']

        chatbot = get_chatbot_service()
        result = chatbot.analyze_symptoms(symptoms)

        if not result.get('success'):
            return Response(
                {'error': result.get('error', 'Analysis failed. Please try again.')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return Response(result, status=status.HTTP_200_OK)


class PrescriptionAnalyzerView(APIView):
    """
    AI Prescription Analyzer.
    POST /api/v1/chatbot/prescription/
    Accepts prescription text and returns patient-friendly insights:
    medication purposes, side effects, lifestyle advice, and doctor questions.
    Optionally injects the result as a chat message into an existing conversation.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PrescriptionAnalyzerInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        prescription_text = serializer.validated_data['prescription_text']
        conversation_id = serializer.validated_data.get('conversation_id')

        chatbot = get_chatbot_service()
        result = chatbot.analyze_prescription(prescription_text)

        if not result.get('success'):
            return Response(
                {'error': result.get('error', 'Analysis failed. Please try again.')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        # Persist the analysis
        analysis = PrescriptionAnalysis.objects.create(
            user=request.user if request.user.is_authenticated else None,
            prescription_text=prescription_text,
            analysis_result=result,
        )

        # Optionally inject a summary message into an existing conversation
        if conversation_id:
            try:
                conversation = Conversation.objects.get(id=conversation_id)
                analysis.conversation = conversation
                analysis.save(update_fields=['conversation'])

                # Build a human-readable chat message from the analysis
                summary_text = self._build_chat_summary(result)

                Message.objects.create(
                    conversation=conversation,
                    role=Message.Role.ASSISTANT,
                    content=summary_text,
                    model_used='prescription-analyzer',
                )
                conversation.total_messages = conversation.messages.count()
                conversation.save(update_fields=['total_messages', 'updated_at'])

            except Conversation.DoesNotExist:
                pass  # Silently skip if conversation not found

        return Response({
            'analysis_id': str(analysis.id),
            **result
        }, status=status.HTTP_200_OK)

    def _build_chat_summary(self, result: dict) -> str:
        """Convert structured prescription analysis into a readable chat message."""
        lines = ["📋 **Prescription Analysis**\n"]

        summary = result.get('summary', '')
        if summary:
            lines.append(f"{summary}\n")

        medications = result.get('medications', [])
        if medications:
            lines.append("**Your Medications:**")
            for med in medications:
                lines.append(f"\n💊 **{med.get('name', 'Unknown')}**")
                if med.get('purpose'):
                    lines.append(f"   • Purpose: {med['purpose']}")
                side_effects = med.get('common_side_effects', [])
                if side_effects:
                    lines.append(f"   • Watch for: {', '.join(side_effects[:3])}")
                if med.get('important_notes'):
                    lines.append(f"   • Note: {med['important_notes']}")

        lifestyle = result.get('lifestyle_advice', [])
        if lifestyle:
            lines.append("\n**Lifestyle Tips:**")
            for tip in lifestyle:
                lines.append(f"• {tip}")

        questions = result.get('questions_to_ask_doctor', [])
        if questions:
            lines.append("\n**Questions to ask your doctor:**")
            for q in questions:
                lines.append(f"• {q}")

        lines.append("\n⚕️ *Always follow your doctor's instructions. This analysis is for informational purposes only.*")

        return "\n".join(lines)


class VisitSummaryView(APIView):
    """
    AI Visit Prep Summary Generator.
    POST /api/v1/chatbot/visit-summary/
    Generates a structured pre-visit health brief from the patient's conversation history.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = VisitSummaryInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        conversation_id = serializer.validated_data['conversation_id']

        try:
            conversation = Conversation.objects.get(id=conversation_id)
        except Conversation.DoesNotExist:
            return Response(
                {'error': 'Conversation not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Fetch all messages from the conversation
        messages = list(conversation.messages.order_by('created_at').values('role', 'content'))

        if len(messages) < 2:
            return Response(
                {'error': 'Not enough conversation history to generate a summary. Have a chat first!'},
                status=status.HTTP_400_BAD_REQUEST
            )

        chatbot = get_chatbot_service()
        result = chatbot.generate_visit_summary(messages)

        if not result.get('success'):
            return Response(
                {'error': result.get('error', 'Summary generation failed. Please try again.')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return Response({
            'conversation_id': str(conversation_id),
            **result
        }, status=status.HTTP_200_OK)
