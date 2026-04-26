from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt


OUTPUT_FILE = Path("Chikitsa_Project_Presentation_18_Slides.pptx")

TITLE_COLOR = RGBColor(15, 76, 117)
BODY_COLOR = RGBColor(35, 35, 35)
ACCENT_COLOR = RGBColor(230, 242, 255)


def _get_or_add_run(paragraph):
    if paragraph.runs:
        return paragraph.runs[0]
    return paragraph.add_run()


def style_title_paragraph(paragraph, size=Pt(34)):
    run = _get_or_add_run(paragraph)
    run.font.name = "Calibri"
    run.font.bold = True
    run.font.size = size
    run.font.color.rgb = TITLE_COLOR


def style_body_paragraph(paragraph, level=0):
    run = _get_or_add_run(paragraph)
    run.font.name = "Calibri"
    run.font.bold = False
    run.font.size = Pt(23 if level == 0 else 19)
    run.font.color.rgb = BODY_COLOR


def add_footer(slide):
    footer = slide.shapes.add_textbox(Inches(0.4), Inches(7.12), Inches(12.5), Inches(0.25))
    footer_text = footer.text_frame
    footer_text.clear()
    paragraph = footer_text.paragraphs[0]
    paragraph.text = "Chikitsa | AI-Powered Healthcare Assistant | April 2026"
    paragraph.alignment = 2
    run = _get_or_add_run(paragraph)
    run.font.name = "Calibri"
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(105, 105, 105)


def add_accent_bar(slide):
    bar = slide.shapes.add_shape(
        autoshape_type_id=1,
        left=Inches(0),
        top=Inches(0),
        width=Inches(13.333),
        height=Inches(0.22),
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_COLOR
    bar.line.fill.background()


def add_title_slide(prs, title, subtitle):
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    add_accent_bar(slide)

    slide.shapes.title.text = title
    style_title_paragraph(slide.shapes.title.text_frame.paragraphs[0], size=Pt(44))

    subtitle_placeholder = slide.placeholders[1]
    subtitle_placeholder.text = subtitle
    subtitle_para = subtitle_placeholder.text_frame.paragraphs[0]
    run = _get_or_add_run(subtitle_para)
    run.font.name = "Calibri"
    run.font.size = Pt(24)
    run.font.color.rgb = RGBColor(70, 70, 70)

    add_footer(slide)


def add_bullet_slide(prs, title, bullets, notes=""):
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    add_accent_bar(slide)

    slide.shapes.title.text = title
    style_title_paragraph(slide.shapes.title.text_frame.paragraphs[0], size=Pt(34))

    text_frame = slide.placeholders[1].text_frame
    text_frame.clear()

    for index, item in enumerate(bullets):
        if isinstance(item, tuple):
            text, level = item
        else:
            text, level = item, 0

        paragraph = text_frame.paragraphs[0] if index == 0 else text_frame.add_paragraph()
        paragraph.text = text
        paragraph.level = level
        style_body_paragraph(paragraph, level=level)

    if notes:
        notes_frame = slide.notes_slide.notes_text_frame
        notes_frame.clear()
        notes_frame.text = notes

    add_footer(slide)


def build_presentation(output_path: Path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    add_title_slide(
        prs,
        "Chikitsa: AI-Powered Healthcare Assistant Platform",
        "Healthcare guidance + doctor booking in one system",
    )

    add_bullet_slide(
        prs,
        "Problem Statement",
        [
            "Patients face delays in getting initial guidance",
            "Healthcare information is often confusing",
            "Appointment booking is fragmented",
            "Prescription understanding is difficult for non-medical users",
        ],
        notes=(
            "The platform addresses early-stage uncertainty and reduces friction "
            "from symptom concern to doctor consultation."
        ),
    )

    add_bullet_slide(
        prs,
        "Solution Overview",
        [
            "24/7 AI medical assistant",
            "Symptom triage and urgency guidance",
            "Prescription explanation module",
            "Doctor search + booking + reviews",
            "Notification-driven patient/doctor workflow",
        ],
        notes="Chikitsa supports better and faster decisions before and between consultations.",
    )

    add_bullet_slide(
        prs,
        "Product Objectives",
        [
            "Improve access to first-line health guidance",
            "Accelerate doctor discovery and booking",
            "Improve appointment adherence with notifications",
            "Improve visit quality using AI-generated visit briefs",
        ],
        notes="The AI layer focuses on actionable, structured outputs and safety disclaimers.",
    )

    add_bullet_slide(
        prs,
        "User Roles",
        [
            "Patient",
            "Doctor",
            "Admin (backend/admin endpoints)",
        ],
        notes="Patients, doctors, and administrators each have scoped features and permissions.",
    )

    add_bullet_slide(
        prs,
        "System Architecture",
        [
            "React frontend <-> Django REST API <-> AI (LangChain + Groq)",
            "Data layer for users, doctors, appointments, conversations, notifications",
            "Versioned REST APIs under /api/v1",
            "AI outputs persisted for continuity and analytics",
        ],
        notes="Backend orchestrates business rules, data integrity, and AI service calls.",
    )

    add_bullet_slide(
        prs,
        "Tech Stack",
        [
            "Frontend: React 18, TypeScript, Vite, Tailwind CSS",
            "State and data: TanStack Query, Zustand, Axios",
            "Backend: Django 5, DRF, SimpleJWT, dj-rest-auth",
            "AI: LangChain + Groq (Llama 3.3 70B)",
            "Data and infra: SQLite, PostgreSQL support, Docker",
        ],
        notes="The stack is optimized for developer speed, modularity, and cloud readiness.",
    )

    add_bullet_slide(
        prs,
        "Authentication and Access Control",
        [
            "Email-based custom user model",
            "JWT access + refresh token flow",
            "Frontend interceptor auto-refreshes token on 401",
            "Role-based route and endpoint protection",
            "Optional doctor verification gate via environment flag",
        ],
        notes="Security controls include login throttling and role checks.",
    )

    add_bullet_slide(
        prs,
        "Patient Flow (End-to-End)",
        [
            "1. Register/Login as patient",
            "2. Search doctor by specialty/city",
            "3. Check real-time availability",
            "4. Book slot with optional symptoms",
            "5. Payment simulation confirms appointment",
            "6. Receive notifications and track status",
            "7. Attend consultation and submit review",
        ],
        notes="A complete transactional flow from discovery to post-consultation feedback.",
    )

    add_bullet_slide(
        prs,
        "Doctor Flow (End-to-End)",
        [
            "1. Register as doctor",
            "2. Build profile with specialty and clinic details",
            "3. Manage schedule and leave windows",
            "4. Confirm/cancel/complete appointments",
            "5. Add notes, diagnosis, and prescription",
            "6. Monitor analytics and reviews",
        ],
        notes="Doctor tools support operational workflow for daily practice.",
    )

    add_bullet_slide(
        prs,
        "Appointment Engine",
        [
            "Slot conflict prevention for pending/confirmed appointments",
            "Validation: no past booking, 90-day window, schedule checks",
            "Leave conflict detection before booking",
            "Lifecycle actions: create, confirm, reschedule, cancel, complete, pay",
            "Consistency enforced with serializer rules + model constraints",
        ],
        notes="Strict backend validations avoid double-booking and data inconsistency.",
    )

    add_bullet_slide(
        prs,
        "Notification and Dashboard Intelligence",
        [
            "Notifications: booked, confirmed, cancelled, completed, reminders, system",
            "Patient dashboard: totals + upcoming preview",
            "Doctor dashboard: appointments, earnings, ratings, trends, reviews",
            "Unread count and mark-as-read workflows",
        ],
        notes="Analytics are computed from transactional data for near real-time insights.",
    )

    add_bullet_slide(
        prs,
        "AI Bot: Core Chat Working",
        [
            "1. Accept user message",
            "2. Find/create conversation session",
            "3. Save user message",
            "4. Run medical relevance guardrail",
            "5. Off-topic: return health-only redirection",
            "6. Relevant: build prompt + history + user context",
            "7. Invoke LLM and return response",
            "8. Save assistant metadata (tokens, latency, model)",
        ],
        notes="Supports both anonymous and authenticated usage with stored history.",
    )

    add_bullet_slide(
        prs,
        "AI Feature 1: Symptom Checker + Triage",
        [
            "Input: free-text symptom description",
            "Structured output fields:",
            ("severity and explanation", 1),
            ("possible conditions and recommended specialty", 1),
            ("urgency class and urgency message", 1),
            ("red flags, immediate steps, and lifestyle tips", 1),
            "Conservative escalation guidance in uncertain cases",
        ],
        notes="JSON-style structured outputs simplify frontend rendering and user clarity.",
    )

    add_bullet_slide(
        prs,
        "AI Feature 2: Prescription Analyzer",
        [
            "Input: prescription text or medication list",
            "Output includes purpose, side effects, usage notes, and warnings",
            "Generates lifestyle advice and doctor discussion questions",
            "Provides plain-language summary",
            "Can optionally inject summary into active chat",
        ],
        notes="Improves medication literacy and consultation readiness for patients.",
    )

    add_bullet_slide(
        prs,
        "AI Feature 3: Visit Prep Summary",
        [
            "Input: conversation ID",
            "Doctor-ready brief includes:",
            ("chief concern and symptom timeline", 1),
            ("medications mentioned and red flags", 1),
            ("patient questions and sentiment", 1),
            ("concise summary note", 1),
            "Designed to compress long chats into a fast clinical snapshot",
        ],
        notes="Helps doctors quickly understand patient context before consultation.",
    )

    add_bullet_slide(
        prs,
        "Security, Reliability, and Operations",
        [
            "Security: JWT auth, role-based permissions, login throttling",
            "Reliability: request logging with request IDs and timing",
            "AI fallbacks for stable error responses",
            "Soft-delete pattern in core entities",
            "Operations: Dockerized services with environment-driven config",
        ],
        notes="Architecture is modular and deployment-friendly for production evolution.",
    )

    add_bullet_slide(
        prs,
        "Results, Limitations, and Roadmap",
        [
            "Current: full-stack workflow with 3 specialized AI modules",
            "Current: multi-role dashboards and appointment lifecycle",
            "Limitation: guardrail classifier currently fail-open on error",
            "Limitation: payment is simulated, not gateway-integrated",
            "Roadmap: RAG, real payments, reminders, multilingual support",
        ],
        notes="Current version is a strong production-style prototype with clear next steps.",
    )

    prs.save(output_path)


if __name__ == "__main__":
    build_presentation(OUTPUT_FILE)
    print(f"Created presentation: {OUTPUT_FILE.resolve()}")