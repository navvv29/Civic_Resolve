"""
CivicResolve Secure — Configuration
Government-grade security settings, RBAC roles, and application constants.
"""
import os
import secrets

# ─── Application ───────────────────────────────────────────────
APP_NAME = "CivicResolve Secure"
APP_VERSION = "1.0.0"
DEBUG = os.environ.get("CIVICRESOLVE_DEBUG", "true").lower() == "true"
HOST = "0.0.0.0"
PORT = int(os.environ.get("CIVICRESOLVE_PORT", 5000))

# ─── Security ──────────────────────────────────────────────────
SECRET_KEY = os.environ.get("CIVICRESOLVE_SECRET", secrets.token_hex(32))
JWT_SECRET = os.environ.get("CIVICRESOLVE_JWT_SECRET", secrets.token_hex(32))
JWT_EXPIRY_HOURS = 24
AES_PASSPHRASE = os.environ.get("CIVICRESOLVE_AES_KEY", "CivicResolve-GOV-AES256-SecureKey-2026")
AES_SALT = b"civicresolve_salt_v1"
BCRYPT_ROUNDS = 12

# ─── Database ──────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "data", "civicresolve.db")

# ─── RBAC Role Definitions ────────────────────────────────────
ROLES = {
    "citizen": {
        "level": 1,
        "label": "Citizen",
        "permissions": ["submit_complaint", "track_own_complaints"]
    },
    "local_officer": {
        "level": 2,
        "label": "Local Officer (Panchayath/Municipality)",
        "permissions": ["view_local_complaints", "update_status", "view_local_analytics"]
    },
    "district_authority": {
        "level": 3,
        "label": "District Authority",
        "permissions": ["view_district_complaints", "manage_escalations", "allocate_resources", "view_district_analytics"]
    },
    "state_department": {
        "level": 4,
        "label": "State Department",
        "permissions": ["view_state_analytics", "strategic_planning", "infrastructure_stress"]
    },
    "central_oversight": {
        "level": 5,
        "label": "Central Oversight",
        "permissions": ["view_national_analytics", "policy_intelligence", "cross_state_comparison"]
    },
    "system_admin": {
        "level": 6,
        "label": "System Administrator",
        "permissions": ["manage_users", "manage_knowledge_base", "view_audit_log", "ai_governance", "full_access"]
    }
}

# ─── Governance Sectors ────────────────────────────────────────
GOVERNANCE_SECTORS = [
    "Water & Sanitation",
    "Roads & Infrastructure",
    "Electricity",
    "Public Health",
    "Waste Management",
    "Transport",
    "Environmental Issues",
    "Social Welfare Delivery",
    "Disaster Response"
]

# ─── Priority Levels ──────────────────────────────────────────
PRIORITY_LEVELS = ["low", "medium", "high", "critical", "emergency"]

# ─── Complaint Statuses ───────────────────────────────────────
COMPLAINT_STATUSES = [
    "submitted",
    "under_review",
    "assigned",
    "in_progress",
    "escalated",
    "resolved",
    "closed",
    "rejected"
]

# ─── Jurisdictions ─────────────────────────────────────────────
JURISDICTIONS = [
    # ── Central ──
    "Central-India",
    # ── States ──
    "State-AndhraPradesh",
    "State-ArunachalPradesh",
    "State-Assam",
    "State-Bihar",
    "State-Chhattisgarh",
    "State-Goa",
    "State-Gujarat",
    "State-Haryana",
    "State-HimachalPradesh",
    "State-Jharkhand",
    "State-Karnataka",
    "State-Kerala",
    "State-MadhyaPradesh",
    "State-Maharashtra",
    "State-Manipur",
    "State-Meghalaya",
    "State-Mizoram",
    "State-Nagaland",
    "State-Odisha",
    "State-Punjab",
    "State-Rajasthan",
    "State-Sikkim",
    "State-TamilNadu",
    "State-Telangana",
    "State-Tripura",
    "State-UttarPradesh",
    "State-Uttarakhand",
    "State-WestBengal",
    # ── Union Territories ──
    "UT-AndamanNicobar",
    "UT-Chandigarh",
    "UT-DadraHaveli",
    "UT-Delhi",
    "UT-JammuKashmir",
    "UT-Ladakh",
    "UT-Lakshadweep",
    "UT-Puducherry",
    # ── Districts (Major) ──
    "District-Thiruvananthapuram",
    "District-Ernakulam",
    "District-Kozhikode",
    "District-Thrissur",
    "District-Palakkad",
    "District-Kollam",
    "District-Kottayam",
    "District-Alappuzha",
    "District-Idukki",
    "District-Malappuram",
    "District-Kannur",
    "District-Wayanad",
    "District-Kasaragod",
    "District-Pathanamthitta",
    "District-Mumbai",
    "District-Pune",
    "District-Bengaluru",
    "District-Chennai",
    "District-Hyderabad",
    "District-Lucknow",
    "District-Jaipur",
    "District-Kolkata",
    "District-Ahmedabad",
    "District-Bhopal",
    "District-Patna",
    "District-Chandigarh",
    "District-Dehradun",
    "District-Ranchi",
    "District-Raipur",
    "District-Guwahati",
    "District-Bhubaneswar",
    "District-Shimla",
    "District-Panaji",
    "District-Imphal",
    "District-Shillong",
    "District-Aizawl",
    "District-Kohima",
    "District-Gangtok",
    "District-Agartala",
    "District-Itanagar",
    # ── Corporations ──
    "Corporation-Kochi",
    "Corporation-Thiruvananthapuram",
    "Corporation-Kozhikode",
    "Corporation-Thrissur",
    "Corporation-Kollam",
    "Corporation-Mumbai",
    "Corporation-Delhi",
    "Corporation-Bengaluru",
    "Corporation-Chennai",
    "Corporation-Hyderabad",
    "Corporation-Kolkata",
    "Corporation-Ahmedabad",
    "Corporation-Pune",
    "Corporation-Jaipur",
    "Corporation-Lucknow",
    "Corporation-Surat",
    "Corporation-Nagpur",
    "Corporation-Indore",
    "Corporation-Coimbatore",
    "Corporation-Visakhapatnam",
    "Corporation-Bhopal",
    "Corporation-Patna",
    # ── Municipalities ──
    "Municipality-Thrissur",
    "Municipality-Palakkad",
    "Municipality-Alappuzha",
    "Municipality-Kottayam",
    "Municipality-Thalassery",
    "Municipality-Malappuram",
    "Municipality-Kannur",
    "Municipality-Kasaragod",
    # ── Panchayaths ──
    "Panchayath-Kottayam",
    "Panchayath-Wayanad",
    "Panchayath-Idukki",
    "Panchayath-Pathanamthitta",
    "Panchayath-Alappuzha",
    "Panchayath-Kollam",
    "Panchayath-Palakkad",
    "Panchayath-Malappuram",
]
