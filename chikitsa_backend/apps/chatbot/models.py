"""
Chatbot models for Chikitsa.
Stores conversation history, prescription analyses, and analytics.
"""

from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _

from apps.core.models import BaseModel, TimeStampedModel


class Conversation(BaseModel):
    """
    Represents a chat conversation/session.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='conversations',
        null=True,
        blank=True  # Allow anonymous conversations
    )
    session_id = models.CharField(max_length=100, db_index=True)
    title = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)

    # Metadata
    total_messages = models.PositiveIntegerField(default=0)
    total_tokens_used = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = _('conversation')
        verbose_name_plural = _('conversations')
        ordering = ['-updated_at']

    def __str__(self):
        return f'Conversation {self.session_id[:8]}'

    def get_messages_for_context(self, limit: int = 10):
        """Get recent messages for context."""
        return self.messages.order_by('-created_at')[:limit][::-1]


class Message(TimeStampedModel):
    """
    Individual message in a conversation.
    """

    class Role(models.TextChoices):
        USER = 'user', _('User')
        ASSISTANT = 'assistant', _('Assistant')
        SYSTEM = 'system', _('System')

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    role = models.CharField(
        max_length=10,
        choices=Role.choices
    )
    content = models.TextField()

    # AI Response metadata
    tokens_used = models.PositiveIntegerField(default=0)
    model_used = models.CharField(max_length=50, blank=True)
    response_time_ms = models.PositiveIntegerField(default=0)

    # Guardrail flag
    guardrail_triggered = models.BooleanField(default=False)

    # User feedback
    is_helpful = models.BooleanField(null=True, blank=True)
    feedback_text = models.TextField(blank=True)

    class Meta:
        verbose_name = _('message')
        verbose_name_plural = _('messages')
        ordering = ['created_at']

    def __str__(self):
        return f'{self.role}: {self.content[:50]}...'


class PrescriptionAnalysis(BaseModel):
    """
    Stores a prescription analysis performed by the AI.
    Linked optionally to a user and a conversation.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='prescription_analyses',
        null=True,
        blank=True
    )
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.SET_NULL,
        related_name='prescription_analyses',
        null=True,
        blank=True
    )

    # Input
    prescription_text = models.TextField(
        help_text='Raw prescription text provided by the patient'
    )

    # AI output (stored as JSON text)
    analysis_result = models.JSONField(
        default=dict,
        help_text='Structured AI analysis of the prescription'
    )

    class Meta:
        verbose_name = _('prescription analysis')
        verbose_name_plural = _('prescription analyses')
        ordering = ['-created_at']

    def __str__(self):
        user_str = str(self.user) if self.user else 'Anonymous'
        return f'Prescription Analysis for {user_str} at {self.created_at}'
