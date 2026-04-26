"""
Management command to seed sample doctors for development/demo.
Creates specialties, doctor user accounts, and their profiles with schedules.

Usage:
    python manage.py seed_doctors
    python manage.py seed_doctors --clear   (removes existing seeded data first)
"""

from django.core.management.base import BaseCommand
from django.utils.text import slugify
from django.utils import timezone
import datetime


SPECIALTIES = [
    {"name": "General Practice", "icon": "🏥", "description": "Primary care and general health consultations."},
    {"name": "Cardiology", "icon": "❤️", "description": "Heart and cardiovascular system disorders."},
    {"name": "Dermatology", "icon": "🩹", "description": "Skin, hair, and nail conditions."},
    {"name": "Pediatrics", "icon": "👶", "description": "Healthcare for infants, children, and adolescents."},
    {"name": "Orthopedics", "icon": "🦴", "description": "Bone, joint, and musculoskeletal conditions."},
    {"name": "Neurology", "icon": "🧠", "description": "Brain and nervous system disorders."},
    {"name": "Gynecology", "icon": "🌸", "description": "Women's reproductive health."},
    {"name": "Psychiatry", "icon": "💭", "description": "Mental health and behavioral disorders."},
]

DOCTORS = [
    # ── General Practitioners ────────────────────────────────────────────────
    {
        "first_name": "Rajiv", "last_name": "Mehta",
        "email": "dr.rajiv.mehta@chikitsa.com",
        "gender": "M", "specialty": "General Practice",
        "license_number": "MCI-GP-10021",
        "years_of_experience": 12,
        "education": "MBBS – AIIMS Delhi (2012), MD General Medicine – PGI Chandigarh (2015)",
        "bio": "Dr. Rajiv Mehta is a trusted family physician with over 12 years of experience. He focuses on preventive care, chronic disease management, and holistic patient wellbeing.",
        "clinic_name": "Mehta Family Clinic",
        "clinic_address": "45, Lajpat Nagar III",
        "clinic_city": "New Delhi",
        "clinic_state": "Delhi",
        "clinic_zip": "110024",
        "clinic_phone": "+91-11-26435678",
        "consultation_fee": "500.00",
        "video_consultation_fee": "350.00",
        "average_rating": "4.70",
        "total_reviews": 238,
        "total_patients": 1850,
        "languages": "English, Hindi",
        "is_verified": True,
    },
    {
        "first_name": "Priya", "last_name": "Sharma",
        "email": "dr.priya.sharma@chikitsa.com",
        "gender": "F", "specialty": "General Practice",
        "license_number": "MCI-GP-10045",
        "years_of_experience": 8,
        "education": "MBBS – Grant Medical College Mumbai (2016), DNB Family Medicine (2019)",
        "bio": "Dr. Priya Sharma specialises in family medicine and preventive health. She is known for her patient-first approach and clear communication.",
        "clinic_name": "Sharma Health Centre",
        "clinic_address": "12, Bandra West, Turner Road",
        "clinic_city": "Mumbai",
        "clinic_state": "Maharashtra",
        "clinic_zip": "400050",
        "clinic_phone": "+91-22-26401234",
        "consultation_fee": "600.00",
        "video_consultation_fee": "400.00",
        "average_rating": "4.85",
        "total_reviews": 174,
        "total_patients": 1100,
        "languages": "English, Hindi, Marathi",
        "is_verified": True,
    },
    # ── Cardiologists ────────────────────────────────────────────────────────
    {
        "first_name": "Arjun", "last_name": "Kapoor",
        "email": "dr.arjun.kapoor@chikitsa.com",
        "gender": "M", "specialty": "Cardiology",
        "license_number": "MCI-CAR-20031",
        "years_of_experience": 18,
        "education": "MBBS – CMC Vellore (2006), MD Cardiology – AIIMS (2010), DM – Bombay Hospital (2012)",
        "bio": "Dr. Arjun Kapoor is an interventional cardiologist with expertise in angioplasty, heart failure management, and preventive cardiology. He has performed over 3 000 cardiac procedures.",
        "clinic_name": "Kapoor Heart Institute",
        "clinic_address": "7, Connaught Place, Block E",
        "clinic_city": "New Delhi",
        "clinic_state": "Delhi",
        "clinic_zip": "110001",
        "clinic_phone": "+91-11-23415678",
        "consultation_fee": "1500.00",
        "video_consultation_fee": "1000.00",
        "average_rating": "4.92",
        "total_reviews": 312,
        "total_patients": 2400,
        "languages": "English, Hindi",
        "is_verified": True,
    },
    {
        "first_name": "Sunita", "last_name": "Reddy",
        "email": "dr.sunita.reddy@chikitsa.com",
        "gender": "F", "specialty": "Cardiology",
        "license_number": "MCI-CAR-20057",
        "years_of_experience": 14,
        "education": "MBBS – Osmania Medical College (2010), MD – Nizam's Institute (2014), FACC",
        "bio": "Dr. Sunita Reddy is a non-invasive cardiologist specialising in echocardiography and cardiac rehabilitation. She is passionate about women's heart health.",
        "clinic_name": "Reddy Cardiac Care",
        "clinic_address": "34, Jubilee Hills Road No. 36",
        "clinic_city": "Hyderabad",
        "clinic_state": "Telangana",
        "clinic_zip": "500033",
        "clinic_phone": "+91-40-23556789",
        "consultation_fee": "1200.00",
        "video_consultation_fee": "800.00",
        "average_rating": "4.78",
        "total_reviews": 196,
        "total_patients": 1650,
        "languages": "English, Hindi, Telugu",
        "is_verified": True,
    },
    # ── Dermatologists ───────────────────────────────────────────────────────
    {
        "first_name": "Neha", "last_name": "Gupta",
        "email": "dr.neha.gupta@chikitsa.com",
        "gender": "F", "specialty": "Dermatology",
        "license_number": "MCI-DER-30012",
        "years_of_experience": 10,
        "education": "MBBS – Lady Hardinge Medical College (2014), MD Dermatology – PGIMER (2018)",
        "bio": "Dr. Neha Gupta is a cosmetic and clinical dermatologist with expertise in acne, psoriasis, hair loss, and laser treatments. She combines evidence-based medicine with aesthetic excellence.",
        "clinic_name": "Glow Dermatology Clinic",
        "clinic_address": "22, Green Park Extension",
        "clinic_city": "New Delhi",
        "clinic_state": "Delhi",
        "clinic_zip": "110016",
        "clinic_phone": "+91-11-46123456",
        "consultation_fee": "900.00",
        "video_consultation_fee": "600.00",
        "average_rating": "4.88",
        "total_reviews": 278,
        "total_patients": 2100,
        "languages": "English, Hindi",
        "is_verified": True,
    },
    # ── Pediatricians ─────────────────────────────────────────────────────────
    {
        "first_name": "Kavya", "last_name": "Nair",
        "email": "dr.kavya.nair@chikitsa.com",
        "gender": "F", "specialty": "Pediatrics",
        "license_number": "MCI-PED-40023",
        "years_of_experience": 9,
        "education": "MBBS – Government Medical College Kozhikode (2015), MD Pediatrics – SAT Hospital (2019)",
        "bio": "Dr. Kavya Nair is a compassionate paediatrician who specialises in newborn care, developmental paediatrics, and childhood vaccinations. She makes children feel at ease.",
        "clinic_name": "Little Stars Paediatric Clinic",
        "clinic_address": "8, MG Road, Ernakulam",
        "clinic_city": "Kochi",
        "clinic_state": "Kerala",
        "clinic_zip": "682035",
        "clinic_phone": "+91-484-2381234",
        "consultation_fee": "700.00",
        "video_consultation_fee": "500.00",
        "average_rating": "4.95",
        "total_reviews": 441,
        "total_patients": 3200,
        "languages": "English, Hindi, Malayalam",
        "is_verified": True,
    },
    # ── Orthopedic Surgeons ───────────────────────────────────────────────────
    {
        "first_name": "Vikram", "last_name": "Singh",
        "email": "dr.vikram.singh@chikitsa.com",
        "gender": "M", "specialty": "Orthopedics",
        "license_number": "MCI-ORT-50018",
        "years_of_experience": 20,
        "education": "MBBS – MAMC Delhi (2004), MS Orthopaedics – AIIMS (2008), Fellowship in Joint Replacement – Germany (2010)",
        "bio": "Dr. Vikram Singh is a senior orthopaedic surgeon with two decades of experience in joint replacement, spine surgery, and sports medicine. He has performed over 5 000 surgeries.",
        "clinic_name": "Singh Orthopaedic Centre",
        "clinic_address": "15, Civil Lines",
        "clinic_city": "Jaipur",
        "clinic_state": "Rajasthan",
        "clinic_zip": "302006",
        "clinic_phone": "+91-141-2223456",
        "consultation_fee": "1300.00",
        "video_consultation_fee": "900.00",
        "average_rating": "4.82",
        "total_reviews": 284,
        "total_patients": 2800,
        "languages": "English, Hindi",
        "is_verified": True,
    },
    # ── Neurologists ──────────────────────────────────────────────────────────
    {
        "first_name": "Aditya", "last_name": "Joshi",
        "email": "dr.aditya.joshi@chikitsa.com",
        "gender": "M", "specialty": "Neurology",
        "license_number": "MCI-NEU-60009",
        "years_of_experience": 15,
        "education": "MBBS – BJ Medical College Pune (2009), MD Neurology – NIMHANS (2013), DM Neurology – AIIMS (2015)",
        "bio": "Dr. Aditya Joshi specialises in epilepsy, stroke, migraine, and movement disorders. He is a member of the Indian Academy of Neurology and has published 30+ research papers.",
        "clinic_name": "Joshi Neurology & Brain Clinic",
        "clinic_address": "5, FC Road, Deccan",
        "clinic_city": "Pune",
        "clinic_state": "Maharashtra",
        "clinic_zip": "411004",
        "clinic_phone": "+91-20-25661234",
        "consultation_fee": "1400.00",
        "video_consultation_fee": "950.00",
        "average_rating": "4.76",
        "total_reviews": 163,
        "total_patients": 1400,
        "languages": "English, Hindi, Marathi",
        "is_verified": True,
    },
    # ── Gynaecologists ────────────────────────────────────────────────────────
    {
        "first_name": "Meera", "last_name": "Bose",
        "email": "dr.meera.bose@chikitsa.com",
        "gender": "F", "specialty": "Gynecology",
        "license_number": "MCI-GYN-70034",
        "years_of_experience": 16,
        "education": "MBBS – IPGMER Kolkata (2008), MD Obstetrics & Gynaecology – NRS Medical College (2012)",
        "bio": "Dr. Meera Bose is an experienced obstetrician and gynaecologist who provides compassionate care for pregnancy, fertility, PCOS, and menopause management.",
        "clinic_name": "Bose Women's Health Centre",
        "clinic_address": "88, Park Street",
        "clinic_city": "Kolkata",
        "clinic_state": "West Bengal",
        "clinic_zip": "700016",
        "clinic_phone": "+91-33-22296789",
        "consultation_fee": "1000.00",
        "video_consultation_fee": "700.00",
        "average_rating": "4.90",
        "total_reviews": 352,
        "total_patients": 2900,
        "languages": "English, Hindi, Bengali",
        "is_verified": True,
    },
    # ── Psychiatrists ─────────────────────────────────────────────────────────
    {
        "first_name": "Rahul", "last_name": "Verma",
        "email": "dr.rahul.verma@chikitsa.com",
        "gender": "M", "specialty": "Psychiatry",
        "license_number": "MCI-PSY-80011",
        "years_of_experience": 11,
        "education": "MBBS – KGMU Lucknow (2013), MD Psychiatry – NIMHANS Bangalore (2017)",
        "bio": "Dr. Rahul Verma is a psychiatrist who specialises in depression, anxiety disorders, OCD, and addiction psychiatry. He believes in a non-judgmental, evidence-based therapeutic approach.",
        "clinic_name": "MindCare Psychiatry Clinic",
        "clinic_address": "12, Hazratganj",
        "clinic_city": "Lucknow",
        "clinic_state": "Uttar Pradesh",
        "clinic_zip": "226001",
        "clinic_phone": "+91-522-2236789",
        "consultation_fee": "1100.00",
        "video_consultation_fee": "800.00",
        "average_rating": "4.83",
        "total_reviews": 209,
        "total_patients": 1750,
        "languages": "English, Hindi",
        "is_verified": True,
    },
]

# Mon–Fri 9 AM – 5 PM with a 1–2 PM lunch break
WEEKDAY_SCHEDULE = [
    {"day": 0, "start": "09:00", "end": "17:00", "break_start": "13:00", "break_end": "14:00"},
    {"day": 1, "start": "09:00", "end": "17:00", "break_start": "13:00", "break_end": "14:00"},
    {"day": 2, "start": "09:00", "end": "17:00", "break_start": "13:00", "break_end": "14:00"},
    {"day": 3, "start": "09:00", "end": "17:00", "break_start": "13:00", "break_end": "14:00"},
    {"day": 4, "start": "09:00", "end": "17:00", "break_start": "13:00", "break_end": "14:00"},
    # Saturday morning only
    {"day": 5, "start": "09:00", "end": "13:00", "break_start": None, "break_end": None},
]


class Command(BaseCommand):
    help = "Seed the database with sample doctors (specialties + profiles + schedules)"

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Remove previously seeded doctors before re-seeding",
        )

    def handle(self, *args, **options):
        from apps.users.models import User
        from apps.doctors.models import Specialty, DoctorProfile, DoctorSchedule

        if options["clear"]:
            self.stdout.write("[*] Clearing existing seeded doctors...")
            seeded_emails = [d["email"] for d in DOCTORS]
            User.objects.filter(email__in=seeded_emails).delete()
            self.stdout.write(self.style.WARNING("  Cleared."))

        # ── 1. Create / update specialties ───────────────────────────────────
        self.stdout.write("\n[*] Creating specialties...")
        specialty_map = {}
        for sp in SPECIALTIES:
            obj, created = Specialty.objects.get_or_create(
                slug=slugify(sp["name"]),
                defaults={
                    "name": sp["name"],
                    "icon": sp["icon"],
                    "description": sp["description"],
                    "is_active": True,
                },
            )
            specialty_map[sp["name"]] = obj
            status = "[+] Created" if created else "[=] Exists "
            self.stdout.write(f"  {status}: {sp['name']}")

        # ── 2. Create doctor users + profiles ────────────────────────────────
        self.stdout.write("\n[*] Creating doctor profiles...")
        created_count = 0
        skipped_count = 0

        for doc in DOCTORS:
            if User.objects.filter(email=doc["email"]).exists():
                self.stdout.write(f"  [=] Skipping (already exists): {doc['email']}")
                skipped_count += 1
                continue

            # Create user
            user = User.objects.create_user(
                email=doc["email"],
                password="Doctor@123",          # demo password
                first_name=doc["first_name"],
                last_name=doc["last_name"],
                role=User.Role.DOCTOR,
                gender=doc["gender"],
                is_active=True,
                is_verified=True,
            )

            # Create doctor profile
            specialty_obj = specialty_map[doc["specialty"]]
            profile = DoctorProfile.objects.create(
                user=user,
                specialty=specialty_obj,
                license_number=doc["license_number"],
                years_of_experience=doc["years_of_experience"],
                education=doc["education"],
                bio=doc["bio"],
                clinic_name=doc["clinic_name"],
                clinic_address=doc["clinic_address"],
                clinic_city=doc["clinic_city"],
                clinic_state=doc["clinic_state"],
                clinic_zip=doc["clinic_zip"],
                clinic_phone=doc["clinic_phone"],
                consultation_fee=doc["consultation_fee"],
                video_consultation_fee=doc["video_consultation_fee"],
                consultation_duration=30,
                is_accepting_patients=True,
                is_verified=doc["is_verified"],
                verified_at=timezone.now() if doc["is_verified"] else None,
                average_rating=doc["average_rating"],
                total_reviews=doc["total_reviews"],
                total_patients=doc["total_patients"],
                languages=doc["languages"],
                max_patients_per_day=20,
            )

            # Create weekly schedule
            for slot in WEEKDAY_SCHEDULE:
                DoctorSchedule.objects.get_or_create(
                    doctor=profile,
                    day_of_week=slot["day"],
                    defaults={
                        "start_time": datetime.time.fromisoformat(slot["start"]),
                        "end_time": datetime.time.fromisoformat(slot["end"]),
                        "break_start": datetime.time.fromisoformat(slot["break_start"]) if slot["break_start"] else None,
                        "break_end": datetime.time.fromisoformat(slot["break_end"]) if slot["break_end"] else None,
                        "slot_duration": 30,
                        "is_available": True,
                    },
                )

            self.stdout.write(
                self.style.SUCCESS(
                    f"  [+] Dr. {user.full_name} - {doc['specialty']}"
                )
            )
            created_count += 1

        # -- 3. Summary ------------------------------------------------------
        self.stdout.write(
            self.style.SUCCESS(
                f"\n[DONE] Created {created_count} doctor(s), skipped {skipped_count}."
            )
        )
        self.stdout.write(
            "   Default password for all seeded doctors: Doctor@123\n"
        )
