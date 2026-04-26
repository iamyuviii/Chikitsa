"""
Serializers for chatbot app.
"""

from rest_framework import serializers


class ChatMessageInputSerializer(serializers.Serializer):
    """Serializer for chat message input."""
    message = serializers.CharField(max_length=4000)
    conversation_id = serializers.UUIDField(required=False, allow_null=True)


class SymptomCheckerInputSerializer(serializers.Serializer):
    """Serializer for symptom checker input."""
    symptoms = serializers.CharField(
        max_length=2000,
        help_text="Patient-described symptoms including duration and severity"
    )


class PrescriptionAnalyzerInputSerializer(serializers.Serializer):
    """Serializer for prescription analyzer input."""
    prescription_text = serializers.CharField(
        max_length=5000,
        help_text="Raw text of the prescription or medication list"
    )
    conversation_id = serializers.UUIDField(
        required=False,
        allow_null=True,
        help_text="Optional: inject result as a chat message in this conversation"
    )


class VisitSummaryInputSerializer(serializers.Serializer):
    """Serializer for visit prep summary input."""
    conversation_id = serializers.UUIDField(
        help_text="The conversation ID to summarize"
    )
