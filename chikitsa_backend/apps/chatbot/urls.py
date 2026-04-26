"""
URL configuration for chatbot app.
"""

from django.urls import path

from .views import ChatView, SymptomCheckerView, PrescriptionAnalyzerView, VisitSummaryView

app_name = 'chatbot'

urlpatterns = [
    # Main chat endpoint (with medical guardrail)
    path('chat/', ChatView.as_view(), name='chat'),

    # AI Symptom Checker & Triage Engine
    path('symptoms/', SymptomCheckerView.as_view(), name='symptom-checker'),

    # AI Prescription Analyzer
    path('prescription/', PrescriptionAnalyzerView.as_view(), name='prescription-analyzer'),

    # AI Visit Prep / Health Summary
    path('visit-summary/', VisitSummaryView.as_view(), name='visit-summary'),
]
