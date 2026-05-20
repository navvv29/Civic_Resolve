"""
CivicResolve — Mock Data Seeder
Seeds the database with diverse complaint data to demonstrate:
  - Fraud detection (template language, urgency inflation, rapid-fire)
  - Duplicate/clusterable complaints (similar water & road issues)
  - Resolved cases
  - Various categories and priorities
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.database import (
    create_complaint, store_ai_decision, update_complaint_status,
    create_user, get_user_by_username, init_db, get_db
)
from backend.ai_engine import generate_governance_insight
from backend.crypto import strip_pii
from backend.auth import hash_password

def hash_pw(pw):
    """Hash password using bcrypt (matching auth.py verification)."""
    return hash_password(pw)

def ensure_users():
    """Create test users if they don't exist, or update password hash if they do."""
    users = [
        ("citizen1", "citizen", "Panchayath-Kottayam", "Arjun Menon"),
        ("citizen2", "citizen", "Panchayath-Kottayam", "Priya Sharma"),
        ("citizen3", "citizen", "Panchayath-Kottayam", "Ravi Kumar"),
        ("citizen4", "citizen", "Panchayath-Kottayam", "Meena Das"),
        ("officer1", "local_officer", "Panchayath-Kottayam", "Test Officer"),
    ]
    user_ids = {}
    for uname, role, jur, name in users:
        existing = get_user_by_username(uname)
        if existing:
            user_ids[uname] = existing['id']
            # Update password hash to bcrypt in case it was previously stored as SHA-256
            pw_hash = hash_pw("password123")
            conn = get_db()
            conn.execute("UPDATE users SET password_hash=? WHERE id=?", (pw_hash, existing['id']))
            conn.commit()
            conn.close()
        else:
            uid = create_user(uname, hash_pw("password123"), role, jur, name)
            user_ids[uname] = uid
    return user_ids


MOCK_COMPLAINTS = [
    # ─── WATER CLUSTER (3 similar → should cluster as duplicates) ───
    {
        "user": "citizen1",
        "text": "Water supply has been completely cut off in Ward 7 since last Monday. Families are suffering without drinking water. Children are getting sick from contaminated water they are forced to collect from the nearby pond.",
        "location": "Ward 7, Near Government Hospital, Panchayath-Kottayam",
        "category": "Water & Sanitation",
        "priority": "critical",
        "status": None,  # submitted
    },
    {
        "user": "citizen2",
        "text": "No water supply in Ward 7 area near Government Hospital for one week now. The water pipeline seems broken. Kids are falling sick due to drinking dirty pond water. Please fix the water supply immediately.",
        "location": "Ward 7, Government Hospital Road, Panchayath-Kottayam",
        "category": "Water & Sanitation",
        "priority": "high",
        "status": None,
    },
    {
        "user": "citizen3",
        "text": "Water supply disrupted in Ward 7, Kottayam since last week. The broken pipeline near the hospital is causing water shortage. Children are getting sick from using pond water. Urgent repair needed.",
        "location": "Ward 7, Hospital Junction, Panchayath-Kottayam",
        "category": "Water & Sanitation",
        "priority": "high",
        "status": None,
    },

    # ─── ROAD CLUSTER (2 similar → should cluster) ─────────────────
    {
        "user": "citizen1",
        "text": "The main road connecting Ward 3 to the market junction has massive potholes that are causing accidents. Three auto-rickshaws and two bikes have had accidents this week. The road is completely unsafe for travel.",
        "location": "Ward 3, Market Junction Road, Panchayath-Kottayam",
        "category": "Roads & Transport",
        "priority": "high",
        "status": None,
    },
    {
        "user": "citizen4",
        "text": "Dangerous potholes on the Ward 3 market junction road. My neighbor's auto-rickshaw overturned yesterday due to a pothole. Multiple accidents have happened this week on this stretch. Road needs immediate repair.",
        "location": "Ward 3, Near Market Junction, Panchayath-Kottayam",
        "category": "Roads & Transport",
        "priority": "critical",
        "status": None,
    },

    # ─── FRAUD-LIKE: Template/generic language ─────────────────────
    {
        "user": "citizen3",
        "text": "Dear Sir, I am writing to inform you that I want to complain about the situation. Please look into this matter and kindly resolve it. Please take action immediately. To whom it may concern, take necessary action.",
        "location": "General Area, Panchayath-Kottayam",
        "category": "General Administration",
        "priority": "medium",
        "status": None,
    },

    # ─── FRAUD-LIKE: Urgency inflation ─────────────────────────────
    {
        "user": "citizen4",
        "text": "EMERGENCY EMERGENCY URGENT SOS!!! HELP HELP!! The streetlight is not working!!! CRITICAL DANGER!! Life threatening situation!! People are DYING because of no streetlight!! IMMEDIATELY rescue needed!! URGENT URGENT!!!",
        "location": "Ward 12, Panchayath-Kottayam",
        "category": "Electricity & Lighting",
        "priority": "emergency",
        "status": None,
    },

    # ─── RESOLVED CASES ────────────────────────────────────────────
    {
        "user": "citizen1",
        "text": "The drainage system in Ward 5 is completely blocked causing sewage overflow on the main street. The stench is unbearable and it is a serious health hazard especially for the elderly and children living nearby.",
        "location": "Ward 5, Main Street, Panchayath-Kottayam",
        "category": "Water & Sanitation",
        "priority": "high",
        "status": "resolved",
        "notes": "Drainage cleared and sewage line repaired on 15th Feb. Regular maintenance scheduled monthly.",
    },
    {
        "user": "citizen2",
        "text": "Stray dogs have been attacking people in Ward 9 near the school. Two children were bitten last week. The animal control department has not responded to any of our calls. We need immediate intervention.",
        "location": "Ward 9, Near Government School, Panchayath-Kottayam",
        "category": "Public Safety",
        "priority": "critical",
        "status": "resolved",
        "notes": "Animal control team deployed. 12 stray dogs captured and vaccinated. Regular patrolling initiated near school zone.",
    },
    {
        "user": "citizen3",
        "text": "Garbage collection has not happened in our area for three weeks. The waste dump near Ward 4 park is overflowing and attracting rats and mosquitoes. Residents are worried about dengue outbreak.",
        "location": "Ward 4, Near Community Park, Panchayath-Kottayam",
        "category": "Waste Management",
        "priority": "medium",
        "status": "closed",
        "notes": "Garbage cleared. New collection schedule implemented — Tuesdays and Fridays. Additional bin installed at park entrance.",
    },

    # ─── NORMAL DIVERSE CASES ──────────────────────────────────────
    {
        "user": "citizen2",
        "text": "The public toilet facility near the bus stand in Ward 1 has been non-functional for two months. It is creating an unhygienic situation as people are forced to use open areas. Women and elderly are most affected.",
        "location": "Ward 1, Bus Stand, Panchayath-Kottayam",
        "category": "Water & Sanitation",
        "priority": "medium",
        "status": "under_review",
    },
    {
        "user": "citizen4",
        "text": "A large tree has fallen on the power lines in Ward 6 after last night's storm. The exposed wires are sparking and there is a serious electrocution risk. The tree is also blocking the entire road.",
        "location": "Ward 6, Temple Road, Panchayath-Kottayam",
        "category": "Electricity & Lighting",
        "priority": "emergency",
        "status": "in_progress",
        "notes": "KSEB team dispatched. Power isolated in the area. Tree clearing in progress.",
    },
    {
        "user": "citizen1",
        "text": "The Anganwadi centre in Ward 8 has not received food supplies for two weeks. Around 35 children depend on the mid-day meal program. Parents are unable to afford meals due to recent flooding affecting their livelihoods.",
        "location": "Ward 8, Anganwadi Centre, Panchayath-Kottayam",
        "category": "Education & Welfare",
        "priority": "critical",
        "status": "escalated",
    },
]

def generate_bulk_mock_data(count=500):
    """Generate a large volume of realistic mock complaints."""
    import random
    from datetime import datetime, timedelta

    categories = [
        "Water & Sanitation", "Roads & Infrastructure", "Electricity", 
        "Public Health", "Waste Management", "Transport", 
        "Environmental Issues", "Social Welfare Delivery", "Disaster Response",
        "General Administration", "Public Safety"
    ]
    
    priorities = ["low", "medium", "high", "critical", "emergency"]
    priority_weights = [0.2, 0.4, 0.25, 0.1, 0.05]
    
    statuses = ["submitted", "under_review", "assigned", "in_progress", "escalated", "resolved", "closed", "rejected"]
    status_weights = [0.15, 0.15, 0.1, 0.15, 0.05, 0.2, 0.15, 0.05]
    
    locations = [
        "Ward 1, Market Area", "Ward 2, Residential Block", "Ward 3, Near School",
        "Ward 4, North Junction", "Ward 5, Railway Station Road", "Ward 6, East Fort",
        "Ward 7, General Hospital Road", "Ward 8, Subhash Nagar", "Ward 9, South Avenue",
        "Ward 10, Industrial Estate", "Ward 11, Bypass Road", "Ward 12, River Bank"
    ]

    issue_templates = {
        "Water & Sanitation": ["Water pipeline broken", "Severe water shortage", "Contaminated drinking water", "Sewage line blocked and overflowing", "No water supply for 3 days"],
        "Roads & Infrastructure": ["Deep potholes causing accidents", "Road surface completely washed away", "Bridge railing damaged", "Pavement encroached by vendors", "Street heavily waterlogged"],
        "Electricity": ["Frequent power cuts", "High voltage damaging appliances", "Sparking transformer", "Streetlights not working", "Fallen power lines dangerously exposed"],
        "Public Health": ["Stray dog attacks increasing", "Mosquito breeding in stagnant water", "Unlicensed food stalls selling unhygienic food", "Primary health center lacks basic medicines", "Illegal dumping of medical waste"],
        "Waste Management": ["Garbage not collected for a week", "Public dustbins overflowing", "Illegal plastic burning", "Dead animal on the street", "Commercial waste dumped in residential area"],
        "Transport": ["Bus timing highly irregular", "Auto rickshaws refusing rides", "Traffic signals broken", "Illegal parking blocking traffic", "Bus shelter damaged"],
        "Environmental Issues": ["Factory discharging untreated water into river", "Trees being cut illegally", "Heavy air pollution from nearby plant", "Noise pollution late at night", "Sand mining near river bank"],
        "Social Welfare Delivery": ["Pension not received for 3 months", "Ration shop closed during working hours", "Disabled access missing in government building", "Aadhar linkage issues for scheme", "Scholarship funds delayed"],
        "Disaster Response": ["Landslide risk near hill", "River embankment weakened", "Flood emergency kits not distributed", "Cyclone shelter needs repair", "Relief materials inadequate"],
        "General Administration": ["Long queues at registration office", "Staff demanding bribe for certificate", "Delay in property tax assessment", "Office closed during working hours", "Online portal frequently down"],
        "Public Safety": ["Anti-social elements gathering at park", "Chain snatching incidents increasing", "No police patrol at night", "Open manhole posing severe danger", "CCTV cameras in public area broken"]
    }

    users = ["citizen1", "citizen2", "citizen3", "citizen4"]
    
    bulk_complaints = []
    
    for i in range(count):
        cat = random.choice(categories)
        issue = random.choice(issue_templates[cat])
        
        # Add some variation to the text
        prefix = random.choice(["I want to report that ", "Please fix this: ", "Urgent attention needed for ", "Complaining about ", ""])
        suffix = random.choice([". Please take action.", ". Extremely frustrating.", ". Affecting many residents.", ". Need immediate help.", ""])
        
        priority = random.choices(priorities, weights=priority_weights)[0]
        status = random.choices(statuses, weights=status_weights)[0]
        
        complaint = {
            "user": random.choice(users),
            "text": f"{prefix}{issue}{suffix}",
            "location": f"{random.choice(locations)}, Panchayath-Kottayam",
            "category": cat,
            "priority": priority,
            "status": status if status != "submitted" else None
        }
        
        if status in ["resolved", "closed"]:
            complaint["notes"] = f"Action taken and issue resolved by relevant department on {datetime.now().strftime('%Y-%m-%d')}."
            
        bulk_complaints.append(complaint)
        
    return bulk_complaints


def seed():
    print("🗃️  Initializing database...")
    init_db()

    # Clear existing complaints for a fresh seed
    conn = get_db()
    conn.execute("DELETE FROM complaint_attachments")
    conn.execute("DELETE FROM audit_log")
    conn.execute("DELETE FROM ai_decisions")
    conn.execute("DELETE FROM complaints")
    conn.commit()
    conn.close()
    print("🧹  Cleared existing complaints.")

    print("👤  Ensuring users exist...")
    user_ids = ensure_users()

    print("📊  Generating 500 bulk mock complaints...")
    MOCK_COMPLAINTS.extend(generate_bulk_mock_data(500))

    print(f"📝  Seeding {len(MOCK_COMPLAINTS)} complaints...")
    for i, mc in enumerate(MOCK_COMPLAINTS):
        uid = user_ids[mc["user"]]
        text = mc["text"]
        location = mc["location"]

        # Strip PII and get anonymized text
        anonymized = strip_pii(text)
        pii_data = "{}"

        # Create complaint
        cid = create_complaint(
            user_id=uid,
            text=text,
            location=location,
            pii_data=str(pii_data),
            anonymized_text=anonymized,
            category=mc["category"],
            priority=mc["priority"],
            jurisdiction="Panchayath-Kottayam"
        )

        # Generate and store AI insight
        insight = generate_governance_insight(anonymized, "Panchayath-Kottayam")
        store_ai_decision(
            complaint_id=cid,
            decision=insight,
            confidence=insight.get("confidence_score", 0.7),
            explanation=insight.get("explanation_trace", "")
        )

        # Update status if not default
        if mc.get("status") and mc["status"] != "submitted":
            update_complaint_status(
            complaint_id=cid,
                status=mc["status"],
                resolution_notes=mc.get("notes", ""),
                user_id=user_ids.get("officer1", 1),
                username="officer1"
            )

        status_label = mc.get("status") or "submitted"
        print(f"   ✅ #{cid}: [{mc['priority'].upper()}] [{status_label.upper()}] {mc['category']} — {text[:60]}...")

    print(f"\n🎉  Done! {len(MOCK_COMPLAINTS)} complaints seeded successfully.")
    print("   🔍 3 water complaints → should cluster as duplicates")
    print("   🔍 2 road complaints → should cluster as duplicates")
    print("   🔍 2 fraud-like complaints → template language + urgency inflation")
    print("   ✅ 3 resolved/closed cases")
    print("   📋 5 active cases in various statuses")


if __name__ == "__main__":
    seed()
