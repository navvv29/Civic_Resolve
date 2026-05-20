"""
CivicResolve AI — Database Layer
Encrypted SQLite storage with audit logging and role-based data access.
"""
import sqlite3
import os
import json
import datetime
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from backend.crypto import CryptoEngine

# Global crypto engine
crypto = CryptoEngine(config.AES_PASSPHRASE, config.AES_SALT)


def get_db():
    """Get database connection."""
    os.makedirs(os.path.dirname(config.DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """Initialize database schema with encrypted columns and audit ledger."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'citizen',
            jurisdiction TEXT DEFAULT '',
            full_name TEXT DEFAULT '',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            encrypted_text TEXT NOT NULL,
            encrypted_location TEXT DEFAULT '',
            encrypted_pii TEXT DEFAULT '',
            anonymized_text TEXT DEFAULT '',
            category TEXT DEFAULT '',
            sub_category TEXT DEFAULT '',
            status TEXT DEFAULT 'submitted',
            priority TEXT DEFAULT 'medium',
            jurisdiction TEXT DEFAULT '',
            assigned_to INTEGER,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            resolution_notes TEXT DEFAULT '',
            pipeline_step INTEGER DEFAULT 1,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (assigned_to) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS ai_decisions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id INTEGER NOT NULL,
            encrypted_decision TEXT NOT NULL,
            confidence REAL DEFAULT 0.0,
            explanation_trace TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            FOREIGN KEY (complaint_id) REFERENCES complaints(id)
        );

        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT DEFAULT '',
            action TEXT NOT NULL,
            target_type TEXT DEFAULT '',
            target_id TEXT DEFAULT '',
            details TEXT DEFAULT '',
            timestamp TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS knowledge_base (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sector TEXT NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            source TEXT DEFAULT '',
            keywords TEXT DEFAULT '',
            last_updated TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_complaints_user ON complaints(user_id);
        CREATE INDEX IF NOT EXISTS idx_complaints_status ON complaints(status);
        CREATE INDEX IF NOT EXISTS idx_complaints_category ON complaints(category);
        CREATE INDEX IF NOT EXISTS idx_complaints_jurisdiction ON complaints(jurisdiction);
        CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON audit_log(timestamp);
        CREATE INDEX IF NOT EXISTS idx_knowledge_sector ON knowledge_base(sector);

        CREATE TABLE IF NOT EXISTS complaint_attachments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            encrypted_path TEXT NOT NULL,
            image_hash TEXT DEFAULT '',
            file_hash TEXT DEFAULT '',
            file_size INTEGER DEFAULT 0,
            analysis_json TEXT DEFAULT '{}',
            created_at TEXT NOT NULL,
            FOREIGN KEY (complaint_id) REFERENCES complaints(id)
        );

        CREATE INDEX IF NOT EXISTS idx_attachments_complaint ON complaint_attachments(complaint_id);
        CREATE INDEX IF NOT EXISTS idx_attachments_hash ON complaint_attachments(image_hash);
    """)

    try:
        cursor.execute("ALTER TABLE complaints ADD COLUMN pipeline_step INTEGER DEFAULT 1")
    except sqlite3.OperationalError:
        pass

    conn.commit()
    conn.close()


# ─── Audit Logging (Immutable) ─────────────────────────────────
def log_audit(user_id: int, username: str, action: str, target_type: str = "",
              target_id: str = "", details: str = ""):
    """Insert immutable audit log entry."""
    conn = get_db()
    conn.execute(
        "INSERT INTO audit_log (user_id, username, action, target_type, target_id, details, timestamp) VALUES (?,?,?,?,?,?,?)",
        (user_id, username, action, target_type, target_id, details,
         datetime.datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()


# ─── User Operations ──────────────────────────────────────────
def create_user(username: str, password_hash: str, role: str, jurisdiction: str = "", full_name: str = ""):
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO users (username, password_hash, role, jurisdiction, full_name, created_at) VALUES (?,?,?,?,?,?)",
            (username, password_hash, role, jurisdiction, full_name,
             datetime.datetime.utcnow().isoformat())
        )
        conn.commit()
        user_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        log_audit(user_id, username, "USER_CREATED", "user", str(user_id), f"Role: {role}")
        return user_id
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()


def get_user_by_username(username: str):
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    conn.close()
    return dict(user) if user else None


def get_user_by_id(user_id: int):
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    conn.close()
    return dict(user) if user else None


def get_all_users():
    conn = get_db()
    users = conn.execute("SELECT id, username, role, jurisdiction, full_name, created_at FROM users ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(u) for u in users]


def delete_user(user_id: int, admin_user_id: int, admin_username: str):
    conn = get_db()
    conn.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()
    log_audit(admin_user_id, admin_username, "USER_DELETED", "user", str(user_id), "")


# ─── Complaint Operations (Encrypted) ─────────────────────────
def create_complaint(user_id: int, text: str, location: str, pii_data: str,
                     anonymized_text: str, category: str, priority: str, jurisdiction: str):
    """Store complaint with AES-256 encrypted sensitive fields."""
    now = datetime.datetime.utcnow().isoformat()
    conn = get_db()
    conn.execute(
        """INSERT INTO complaints (user_id, encrypted_text, encrypted_location, encrypted_pii,
           anonymized_text, category, status, priority, jurisdiction, created_at, updated_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
        (user_id, crypto.encrypt(text), crypto.encrypt(location), crypto.encrypt(pii_data),
         anonymized_text, category, "submitted", priority, jurisdiction, now, now)
    )
    conn.commit()
    complaint_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    conn.close()
    log_audit(user_id, "", "COMPLAINT_SUBMITTED", "complaint", str(complaint_id), f"Category: {category}")
    return complaint_id


def get_complaint(complaint_id: int, decrypt: bool = True):
    """Get a single complaint, optionally decrypted."""
    conn = get_db()
    row = conn.execute("SELECT * FROM complaints WHERE id=?", (complaint_id,)).fetchone()
    conn.close()
    if not row:
        return None
    c = dict(row)
    if decrypt:
        c['text'] = crypto.decrypt(c['encrypted_text'])
        c['location'] = crypto.decrypt(c['encrypted_location'])
        c['pii_data'] = crypto.decrypt(c['encrypted_pii']) if c['encrypted_pii'] else ''
    return c


def get_complaints_for_user(user_id: int):
    """Citizens see only their own complaints."""
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM complaints WHERE user_id=? ORDER BY created_at DESC", (user_id,)
    ).fetchall()
    conn.close()
    result = []
    for row in rows:
        c = dict(row)
        c['text'] = crypto.decrypt(c['encrypted_text'])
        c['location'] = crypto.decrypt(c['encrypted_location'])
        result.append(c)
    return result


def get_complaints_by_jurisdiction(jurisdiction: str):
    """Officers see jurisdiction-filtered complaints."""
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM complaints WHERE jurisdiction=? ORDER BY created_at DESC", (jurisdiction,)
    ).fetchall()
    conn.close()
    result = []
    for row in rows:
        c = dict(row)
        c['text'] = crypto.decrypt(c['encrypted_text'])
        c['location'] = crypto.decrypt(c['encrypted_location'])
        result.append(c)
    return result


def get_all_complaints(limit: int = 200):
    """Higher authorities see all complaints."""
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM complaints ORDER BY created_at DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    result = []
    for row in rows:
        c = dict(row)
        c['text'] = crypto.decrypt(c['encrypted_text'])
        c['location'] = crypto.decrypt(c['encrypted_location'])
        result.append(c)
    return result


def update_complaint_status(complaint_id: int, status: str, resolution_notes: str,
                            user_id: int, username: str):
    now = datetime.datetime.utcnow().isoformat()
    conn = get_db()
    conn.execute(
        "UPDATE complaints SET status=?, resolution_notes=?, updated_at=? WHERE id=?",
        (status, resolution_notes, now, complaint_id)
    )
    conn.commit()
    conn.close()
    log_audit(user_id, username, "STATUS_UPDATED", "complaint", str(complaint_id),
              f"New status: {status}")


def assign_complaint(complaint_id: int, officer_id: int, admin_id: int, admin_username: str):
    now = datetime.datetime.utcnow().isoformat()
    conn = get_db()
    conn.execute(
        "UPDATE complaints SET assigned_to=?, status='assigned', updated_at=? WHERE id=?",
        (officer_id, now, complaint_id)
    )
    conn.commit()
    conn.close()
    log_audit(admin_id, admin_username, "COMPLAINT_ASSIGNED", "complaint", str(complaint_id),
              f"Assigned to user {officer_id}")


def forward_pipeline_step(complaint_id: int, user_id: int, username: str):
    now = datetime.datetime.utcnow().isoformat()
    conn = get_db()
    conn.execute(
        "UPDATE complaints SET pipeline_step = pipeline_step + 1, updated_at=? WHERE id=?",
        (now, complaint_id)
    )
    conn.commit()
    conn.close()
    log_audit(user_id, username, "PIPELINE_FORWARDED", "complaint", str(complaint_id),
              "Advanced roadmap pipeline step by 1")


# ─── Attachment Operations ─────────────────────────────────────
def store_attachment(complaint_id: int, filename: str, saved_path: str,
                     image_hash: str = "", file_hash: str = "", file_size: int = 0,
                     analysis: dict = None):
    """Store an image attachment record for a complaint."""
    conn = get_db()
    conn.execute(
        """INSERT INTO complaint_attachments
           (complaint_id, filename, encrypted_path, image_hash, file_hash, file_size, analysis_json, created_at)
           VALUES (?,?,?,?,?,?,?,?)""",
        (complaint_id, filename, crypto.encrypt(saved_path), image_hash, file_hash,
         file_size, json.dumps(analysis or {}), datetime.datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()


def get_attachments(complaint_id: int):
    """Get all attachments for a complaint."""
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM complaint_attachments WHERE complaint_id=? ORDER BY created_at", (complaint_id,)
    ).fetchall()
    conn.close()
    result = []
    for r in rows:
        d = dict(r)
        d['analysis'] = json.loads(d.get('analysis_json', '{}'))
        result.append(d)
    return result


def get_all_image_hashes():
    """Get all existing perceptual image hashes for duplicate scanning."""
    conn = get_db()
    rows = conn.execute(
        "SELECT complaint_id, image_hash FROM complaint_attachments WHERE image_hash != '' AND image_hash IS NOT NULL"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── AI Decision Storage ──────────────────────────────────────
def store_ai_decision(complaint_id: int, decision: dict, confidence: float, explanation: str):
    """Store AI governance insight (encrypted)."""
    conn = get_db()
    conn.execute(
        "INSERT INTO ai_decisions (complaint_id, encrypted_decision, confidence, explanation_trace, created_at) VALUES (?,?,?,?,?)",
        (complaint_id, crypto.encrypt_json(decision), confidence, explanation,
         datetime.datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()
    log_audit(0, "AI_ENGINE", "AI_DECISION_GENERATED", "complaint", str(complaint_id),
              f"Confidence: {confidence:.2f}")


def get_ai_decision(complaint_id: int):
    """Retrieve and decrypt AI decision for a complaint."""
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM ai_decisions WHERE complaint_id=? ORDER BY created_at DESC LIMIT 1",
        (complaint_id,)
    ).fetchone()
    conn.close()
    if not row:
        return None
    d = dict(row)
    d['decision'] = crypto.decrypt_json(d['encrypted_decision'])
    return d


# ─── Analytics Queries ─────────────────────────────────────────
def get_complaint_stats(jurisdiction: str = ""):
    """Get complaint statistics, optionally filtered by jurisdiction."""
    conn = get_db()
    where = " WHERE jurisdiction=?" if jurisdiction else ""
    params = (jurisdiction,) if jurisdiction else ()
    stats = {
        "total": conn.execute(f"SELECT COUNT(*) FROM complaints{where}", params).fetchone()[0],
        "by_status": {},
        "by_category": {},
        "by_priority": {},
        "by_jurisdiction": {},
        "recent_count": conn.execute(
            f"SELECT COUNT(*) FROM complaints{where}{' AND' if jurisdiction else ' WHERE'} created_at > ?",
            params + ((datetime.datetime.utcnow() - datetime.timedelta(days=7)).isoformat(),)
        ).fetchone()[0]
    }
    for row in conn.execute(f"SELECT status, COUNT(*) as cnt FROM complaints{where} GROUP BY status", params):
        stats["by_status"][row["status"]] = row["cnt"]
    for row in conn.execute(f"SELECT category, COUNT(*) as cnt FROM complaints{where} GROUP BY category", params):
        stats["by_category"][row["category"]] = row["cnt"]
    for row in conn.execute(f"SELECT priority, COUNT(*) as cnt FROM complaints{where} GROUP BY priority", params):
        stats["by_priority"][row["priority"]] = row["cnt"]
    for row in conn.execute(f"SELECT jurisdiction, COUNT(*) as cnt FROM complaints{where} GROUP BY jurisdiction", params):
        stats["by_jurisdiction"][row["jurisdiction"]] = row["cnt"]
    conn.close()
    return stats


def get_audit_log(limit: int = 100):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── Knowledge Base Operations ─────────────────────────────────
def add_knowledge_entry(sector: str, title: str, content: str, source: str, keywords: str):
    conn = get_db()
    conn.execute(
        "INSERT INTO knowledge_base (sector, title, content, source, keywords, last_updated) VALUES (?,?,?,?,?,?)",
        (sector, title, content, source, keywords, datetime.datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()


def get_knowledge_by_sector(sector: str):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM knowledge_base WHERE sector=? ORDER BY last_updated DESC", (sector,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_knowledge():
    conn = get_db()
    rows = conn.execute("SELECT * FROM knowledge_base ORDER BY sector, last_updated DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def seed_knowledge_base():
    """Seed governance knowledge base with default policy data."""
    conn = get_db()
    existing = conn.execute("SELECT COUNT(*) FROM knowledge_base").fetchone()[0]
    conn.close()
    if existing > 0:
        return

    knowledge_data = [
        ("Water & Sanitation", "Jal Jeevan Mission Guidelines",
         "Functional Household Tap Connection (FHTC) must be provided to every rural household by 2024. Water quality testing to be done at source and delivery. Minimum 55 LPCD supply mandated.",
         "Ministry of Jal Shakti", "water,tap,supply,jal jeevan,drinking,pipeline"),
        ("Water & Sanitation", "Swachh Bharat Mission 2.0",
         "Focus on ODF Plus sustainability. Solid and liquid waste management in all villages. Greywater management and fecal sludge management mandatory.",
         "Ministry of Jal Shakti", "sanitation,toilet,waste,sewage,swachh bharat"),
        ("Roads & Infrastructure", "Pradhan Mantri Gram Sadak Yojana",
         "All-weather road connectivity to eligible unconnected habitations. Road maintenance fund allocation mandatory. Quality monitoring through OMMAS portal.",
         "Ministry of Rural Development", "road,highway,bridge,pothole,connectivity"),
        ("Roads & Infrastructure", "Smart Cities Mission",
         "Retrofitting and redevelopment of existing areas. Citizen engagement mandatory. ICT-based solutions for infrastructure management.",
         "Ministry of Housing", "smart city,infrastructure,urban,development"),
        ("Electricity", "Saubhagya Scheme",
         "Free electricity connections to all willing households. Solar standalone systems for remote areas. Last mile connectivity with quality supply.",
         "Ministry of Power", "electricity,power,connection,solar,energy,outage"),
        ("Electricity", "UDAY Scheme",
         "Operational and financial turnaround of DISCOMs. AT&C loss reduction targets. Smart metering deployment at feeder level.",
         "Ministry of Power", "discom,transformer,meter,billing,tariff"),
        ("Public Health", "Ayushman Bharat",
         "Health and wellness centres at grassroots. Rs 5 lakh health cover per family annually. Cashless treatment at empanelled hospitals.",
         "Ministry of Health", "hospital,health,doctor,medicine,treatment,ayushman"),
        ("Public Health", "National Health Mission",
         "Strengthening health systems from sub-centre to district hospital. Maternal and child health focus. Disease surveillance and outbreak response.",
         "Ministry of Health", "health centre,nurse,vaccination,epidemic,ambulance"),
        ("Waste Management", "Solid Waste Management Rules 2016",
         "Source segregation mandatory. Wet and dry waste separate collection. Processing of waste within jurisdiction. Ban on open burning.",
         "Ministry of Environment", "garbage,waste,dump,recycling,segregation"),
        ("Transport", "National Urban Transport Policy",
         "Priority to public transport. Integrated land use and transport planning. Non-motorized transport infrastructure mandatory.",
         "Ministry of Housing", "bus,transport,traffic,road,vehicle,parking"),
        ("Environmental Issues", "Environment Protection Act",
         "Environmental clearance required for projects. Pollution control norms enforcement. Green belt development mandatory near industries.",
         "Ministry of Environment", "pollution,environment,forest,river,air quality"),
        ("Social Welfare Delivery", "MGNREGA",
         "100 days guaranteed employment. Wages within 15 days. Work demand registration mandatory response.",
         "Ministry of Rural Development", "employment,wages,mgnrega,job,worker"),
        ("Social Welfare Delivery", "PM-KISAN",
         "Rs 6000 annual income support to farmer families. Direct benefit transfer. Land records verification.",
         "Ministry of Agriculture", "farmer,subsidy,kisan,agriculture,land"),
        ("Disaster Response", "NDMA Guidelines",
         "State and district disaster management plans mandatory. Early warning systems deployment. Evacuation plans and relief distribution protocols.",
         "NDMA", "flood,earthquake,cyclone,disaster,emergency,relief"),
    ]

    for sector, title, content, source, keywords in knowledge_data:
        add_knowledge_entry(sector, title, content, source, keywords)
