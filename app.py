"""
CivicResolve Secure — Main Flask Application
AI-Powered Governance Intelligence Platform API Server.
"""
import os
import sys
import json
import datetime
import io

from flask import Flask, request, jsonify, send_from_directory, send_file, g
from flask_cors import CORS

import config
from backend.auth import (hash_password, verify_password, generate_token,
                           require_auth, require_role, get_current_user)
from backend.database import (init_db, create_user, get_user_by_username, get_user_by_id,
                                get_all_users, delete_user, create_complaint, get_complaint,
                                get_complaints_for_user, get_complaints_by_jurisdiction,
                                get_all_complaints, update_complaint_status, assign_complaint,
                                forward_pipeline_step, get_complaint_stats, get_ai_decision,
                                get_audit_log, get_all_knowledge, add_knowledge_entry,
                                seed_knowledge_base, log_audit, store_attachment,
                                get_attachments, get_all_image_hashes)
from backend.crypto import strip_pii, CryptoEngine
from backend.nlp import classify_sector, extract_urgency, detect_language
from backend.ai_engine import generate_governance_insight, generate_weekly_insight
from backend.clustering import cluster_complaints, get_cluster_summary, find_duplicates
from backend.fraud_detection import generate_fraud_report
from backend.image_analysis import (analyze_image, compute_image_hash, compute_file_hash,
                                     find_duplicate_images, validate_image)
from backend.pdf_reports import generate_complaint_pdf, generate_receipt_pdf
from backend.spam_detection import is_spam
from backend.india_locations import get_all_locations, get_jurisdiction_for_location
from backend.resolution_roadmap import generate_resolution_roadmap
from backend.predictive_engine import predict_future_risks

# ─── Flask App Setup ───────────────────────────────────────────
app = Flask(__name__,
            static_folder='static',
            template_folder='templates')
app.config['SECRET_KEY'] = config.SECRET_KEY
CORS(app)

# ─── Initialize on startup ────────────────────────────────────
with app.app_context():
    init_db()
    seed_knowledge_base()


@app.after_request
def add_no_cache_headers(response):
    """Prevent browsers from serving stale HTML/JS from cache."""
    if response.content_type and ('text/html' in response.content_type or 'javascript' in response.content_type):
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
    return response


# ═══════════════════════════════════════════════════════════════
#  STATIC FILE SERVING & PAGE ROUTES
# ═══════════════════════════════════════════════════════════════

@app.route('/')
def index():
    return send_from_directory('templates', 'login.html')


@app.route('/citizen')
def citizen_page():
    return send_from_directory('templates/citizen', 'submit.html')


@app.route('/citizen/track')
def citizen_track_page():
    return send_from_directory('templates/citizen', 'track.html')


@app.route('/dashboard/local')
def local_officer_page():
    return send_from_directory('templates/dashboards', 'local_officer.html')


@app.route('/dashboard/district')
def district_page():
    return send_from_directory('templates/dashboards', 'district.html')


@app.route('/dashboard/state')
def state_page():
    return send_from_directory('templates/dashboards', 'state.html')


@app.route('/dashboard/central')
def central_page():
    return send_from_directory('templates/dashboards', 'central.html')


@app.route('/dashboard/admin')
def admin_page():
    return send_from_directory('templates/dashboards', 'admin.html')


@app.route('/dashboard/roadmap')
def roadmap_page():
    return send_from_directory('templates/dashboards', 'roadmap.html')


# ═══════════════════════════════════════════════════════════════
#  AUTHENTICATION API
# ═══════════════════════════════════════════════════════════════

@app.route('/api/auth/register', methods=['POST'])
def api_register():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body required"}), 400

    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    role = data.get('role', 'citizen')
    jurisdiction = data.get('jurisdiction', '')
    full_name = data.get('full_name', '')

    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    if role not in config.ROLES:
        return jsonify({"error": f"Invalid role. Must be one of: {list(config.ROLES.keys())}"}), 400

    pw_hash = hash_password(password)
    user_id = create_user(username, pw_hash, role, jurisdiction, full_name)

    if not user_id:
        return jsonify({"error": "Username already exists"}), 409

    token = generate_token(user_id, username, role, jurisdiction)
    return jsonify({
        "message": "Registration successful",
        "token": token,
        "user": {
            "id": user_id,
            "username": username,
            "role": role,
            "jurisdiction": jurisdiction,
            "role_label": config.ROLES[role]["label"]
        }
    }), 201


@app.route('/api/auth/login', methods=['POST'])
def api_login():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body required"}), 400

    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400

    user = get_user_by_username(username)
    if not user or not verify_password(password, user['password_hash']):
        return jsonify({"error": "Invalid credentials"}), 401

    token = generate_token(user['id'], user['username'], user['role'], user.get('jurisdiction', ''))
    log_audit(user['id'], username, "USER_LOGIN", "session", "", "")

    return jsonify({
        "message": "Login successful",
        "token": token,
        "user": {
            "id": user['id'],
            "username": user['username'],
            "role": user['role'],
            "jurisdiction": user.get('jurisdiction', ''),
            "full_name": user.get('full_name', ''),
            "role_label": config.ROLES.get(user['role'], {}).get("label", user['role'])
        }
    })


@app.route('/api/auth/me', methods=['GET'])
@require_auth
def api_me():
    user = get_user_by_id(g.current_user['user_id'])
    if not user:
        return jsonify({"error": "User not found"}), 404
    del user['password_hash']
    user['role_label'] = config.ROLES.get(user['role'], {}).get('label', user['role'])
    return jsonify(user)


# ═══════════════════════════════════════════════════════════════
#  COMPLAINT API
# ═══════════════════════════════════════════════════════════════

@app.route('/api/complaints', methods=['POST'])
@require_auth
def api_submit_complaint():
    """Submit a new complaint. Citizens only."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body required"}), 400

    text = data.get('text', '').strip()
    location = data.get('location', '').strip()
    pii_data = data.get('pii_data', '')

    if not text:
        return jsonify({"error": "Complaint text is required"}), 400

    # Spam / gibberish detection
    spam_result = is_spam(text)
    if spam_result['is_spam']:
        return jsonify({"error": spam_result['reason']}), 400

    user = g.current_user

    # NLP Processing
    anonymized_text = strip_pii(text)
    primary_sector, confidence, _ = classify_sector(text)
    priority, _ = extract_urgency(text)
    language = detect_language(text)

    # Determine jurisdiction — auto-map from location if possible
    auto_jurisdiction = get_jurisdiction_for_location(location) if location else ''
    jurisdiction = auto_jurisdiction or data.get('jurisdiction', user.get('jurisdiction', ''))

    # Create complaint (encrypted in DB)
    complaint_id = create_complaint(
        user_id=user['user_id'],
        text=text,
        location=location,
        pii_data=json.dumps(pii_data) if isinstance(pii_data, dict) else str(pii_data),
        anonymized_text=anonymized_text,
        category=primary_sector,
        priority=priority,
        jurisdiction=jurisdiction
    )

    # Generate AI governance insight
    insight = generate_governance_insight(text, jurisdiction, user)

    # Persist AI decision to database so dashboards and detail pages can access it
    from backend.database import store_ai_decision
    store_ai_decision(complaint_id, insight, insight['confidence_score'], insight.get('explanation_trace', ''))

    # AI insight is returned in the response; priority is updated below

    # Update complaint priority based on AI analysis
    if insight['priority_level'] != priority:
        from backend.database import get_db
        conn = get_db()
        try:
            conn.execute("UPDATE complaints SET priority=? WHERE id=?", (insight['priority_level'], complaint_id))
            conn.commit()
        finally:
            conn.close()

    return jsonify({
        "message": "Complaint submitted successfully",
        "complaint_id": complaint_id,
        "ai_analysis": {
            "category": primary_sector,
            "priority": insight['priority_level'],
            "confidence": insight['confidence_score'],
            "summary": insight['issue_summary'],
            "sectors": insight['affected_sectors'],
            "escalation_needed": insight['escalation_needed']
        }
    }), 201


@app.route('/api/complaints', methods=['GET'])
@require_auth
def api_list_complaints():
    """List complaints based on role-based access."""
    user = g.current_user
    role = user['role']

    if role == 'citizen':
        complaints = get_complaints_for_user(user['user_id'])
    elif role == 'local_officer':
        jurisdiction = user.get('jurisdiction', '')
        if jurisdiction:
            complaints = get_complaints_by_jurisdiction(jurisdiction)
            if not complaints:  # fallback if jurisdiction has no matches
                complaints = get_all_complaints()
        else:
            complaints = get_all_complaints()
    elif role in ('district_authority', 'state_department', 'central_oversight', 'system_admin'):
        complaints = get_all_complaints()
    else:
        complaints = []

    # Clean up response and attach AI analysis
    for c in complaints:
        # Remove encrypted fields from response
        for key in ['encrypted_text', 'encrypted_location', 'encrypted_pii']:
            c.pop(key, None)
        # Attach AI governance insight
        ai = get_ai_decision(c['id'])
        if ai:
            c['ai_analysis'] = ai.get('decision', {})

    return jsonify({"complaints": complaints, "count": len(complaints)})


@app.route('/api/complaints/<int:complaint_id>', methods=['GET'])
@require_auth
def api_get_complaint(complaint_id):
    """Get complaint detail with AI analysis."""
    complaint = get_complaint(complaint_id)
    if not complaint:
        return jsonify({"error": "Complaint not found"}), 404

    user = g.current_user
    # Citizens can only view their own complaints
    if user['role'] == 'citizen' and complaint['user_id'] != user['user_id']:
        return jsonify({"error": "Access denied"}), 403

    # Remove encrypted fields
    for key in ['encrypted_text', 'encrypted_location', 'encrypted_pii']:
        complaint.pop(key, None)

    # Attach AI governance insight
    ai = get_ai_decision(complaint_id)
    if ai:
        complaint['ai_analysis'] = ai.get('decision', {})

    return jsonify(complaint)


@app.route('/api/complaints/<int:complaint_id>/status', methods=['PUT'])
@require_role('local_officer', 'district_authority', 'state_department', 'system_admin')
def api_update_status(complaint_id):
    """Update complaint resolution status. Officers only."""
    data = request.get_json()
    status = data.get('status', '')
    notes = data.get('resolution_notes', '')

    if status not in config.COMPLAINT_STATUSES:
        return jsonify({"error": f"Invalid status. Must be one of: {config.COMPLAINT_STATUSES}"}), 400

    user = g.current_user
    update_complaint_status(complaint_id, status, notes, user['user_id'], user['username'])

    return jsonify({"message": "Status updated", "new_status": status})


@app.route('/api/complaints/<int:complaint_id>/assign', methods=['PUT'])
@require_role('district_authority', 'state_department', 'system_admin')
def api_assign_complaint(complaint_id):
    """Assign complaint to an officer."""
    data = request.get_json()
    officer_id = data.get('officer_id')
    if not officer_id:
        return jsonify({"error": "officer_id required"}), 400

    user = g.current_user
    assign_complaint(complaint_id, officer_id, user['user_id'], user['username'])
    return jsonify({"message": "Complaint assigned", "assigned_to": officer_id})


@app.route('/api/complaints/<int:complaint_id>/forward', methods=['PUT'])
@require_role('local_officer', 'district_authority', 'state_department', 'system_admin')
def api_forward_complaint(complaint_id):
    """Forward complaint to the next department in the roadmap."""
    user = g.current_user
    forward_pipeline_step(complaint_id, user['user_id'], user['username'])
    return jsonify({"message": "Complaint forwarded to next department"})


# ═══════════════════════════════════════════════════════════════
#  IMAGE ANALYSIS API
# ═══════════════════════════════════════════════════════════════

@app.route('/api/image/analyze', methods=['POST'])
@require_auth
def api_analyze_image():
    """Analyze an uploaded image: AI tagging + perceptual hash duplicate check."""
    if 'image' not in request.files:
        return jsonify({"error": "No image file provided"}), 400

    file = request.files['image']
    if not file.filename:
        return jsonify({"error": "Empty filename"}), 400

    image_bytes = file.read()

    # Validate
    validation = validate_image(image_bytes)
    if not validation['valid']:
        return jsonify({"error": validation['error']}), 400

    # Compute hashes
    perceptual_hash = compute_image_hash(image_bytes)
    file_hash = compute_file_hash(image_bytes)

    # Check for duplicates against existing records
    existing_hashes = get_all_image_hashes()
    duplicates = find_duplicate_images(perceptual_hash, existing_hashes)

    # Run AI analysis
    sector_hint = request.form.get('sector', '')
    analysis = analyze_image(image_bytes, sector_hint=sector_hint, filename=file.filename)

    return jsonify({
        "image_hash": perceptual_hash,
        "file_hash": file_hash,
        "analysis": analysis,
        "duplicates": duplicates,
        "has_duplicates": len(duplicates) > 0
    })


@app.route('/api/complaints/<int:complaint_id>/attachments', methods=['POST'])
@require_auth
def api_add_attachment(complaint_id):
    """Attach an analyzed image to a complaint."""
    complaint = get_complaint(complaint_id)
    if not complaint:
        return jsonify({"error": "Complaint not found"}), 404

    if 'image' not in request.files:
        return jsonify({"error": "No image file provided"}), 400

    file = request.files['image']
    image_bytes = file.read()

    validation = validate_image(image_bytes)
    if not validation['valid']:
        return jsonify({"error": validation['error']}), 400

    # Save file to uploads directory
    uploads_dir = os.path.join(config.BASE_DIR, 'data', 'uploads')
    os.makedirs(uploads_dir, exist_ok=True)
    file_hash = compute_file_hash(image_bytes)
    saved_name = f"{complaint_id}_{file_hash[:12]}_{file.filename}"
    saved_path = os.path.join(uploads_dir, saved_name)
    with open(saved_path, 'wb') as f:
        f.write(image_bytes)

    # Compute hashes and analysis
    perceptual_hash = compute_image_hash(image_bytes)
    analysis = analyze_image(image_bytes, filename=file.filename)

    store_attachment(
        complaint_id=complaint_id,
        filename=file.filename,
        saved_path=saved_path,
        image_hash=perceptual_hash,
        file_hash=file_hash,
        file_size=len(image_bytes),
        analysis=analysis
    )

    return jsonify({"message": "Attachment stored", "image_hash": perceptual_hash, "analysis": analysis}), 201


# ═══════════════════════════════════════════════════════════════
#  ANALYTICS API
# ═══════════════════════════════════════════════════════════════

@app.route('/api/analytics/overview', methods=['GET'])
@require_auth
def api_analytics_overview():
    """Aggregated analytics overview — scoped to the user's complaint set."""
    user = g.current_user
    role = user['role']
    # For local officers with a jurisdiction, scope stats to that jurisdiction
    if role == 'local_officer':
        jurisdiction = user.get('jurisdiction', '')
        if jurisdiction:
            stats = get_complaint_stats(jurisdiction=jurisdiction)
            if stats.get('total', 0) == 0:  # fallback if no matches
                stats = get_complaint_stats()
        else:
            stats = get_complaint_stats()
    else:
        stats = get_complaint_stats()
    return jsonify(stats)


@app.route('/api/analytics/clusters', methods=['GET'])
@require_role('local_officer', 'district_authority', 'state_department', 'central_oversight', 'system_admin')
def api_analytics_clusters():
    """Semantic complaint clusters."""
    complaints = get_all_complaints(limit=100)
    clusters = cluster_complaints(complaints)

    result = {}
    for cid, members in clusters.items():
        summary = get_cluster_summary(members)
        result[str(cid)] = {
            "summary": summary,
            "complaints": [{
                "id": m["id"],
                "text": m.get("text", "")[:200],
                "category": m.get("category", ""),
                "priority": m.get("priority", ""),
                "similarity": m.get("similarity", 0)
            } for m in members]
        }

    return jsonify({"clusters": result, "total_clusters": len(result)})


@app.route('/api/analytics/trends', methods=['GET'])
@require_role('district_authority', 'state_department', 'central_oversight', 'system_admin')
def api_analytics_trends():
    """Trend analytics for higher authorities."""
    complaints = get_all_complaints(limit=200)
    weekly = generate_weekly_insight(complaints, "week")
    return jsonify(weekly)


@app.route('/api/analytics/ai-preview', methods=['POST'])
@require_auth
def api_ai_preview():
    """Real-time AI analysis preview for complaint form."""
    data = request.get_json()
    text = data.get('text', '')
    if not text or len(text) < 10:
        return jsonify({"error": "Text too short for analysis"}), 400

    insight = generate_governance_insight(text, data.get('jurisdiction', ''))
    # Return only safe preview fields
    return jsonify({
        "category": insight['affected_sectors'][0] if insight['affected_sectors'] else 'Unknown',
        "priority": insight['priority_level'],
        "confidence": insight['confidence_score'],
        "summary": insight['issue_summary'],
        "sectors": insight['affected_sectors'],
        "risk": insight['risk_assessment'][:100],
        "escalation_needed": insight['escalation_needed']
    })


@app.route('/api/analytics/fraud-report', methods=['GET'])
@require_role('local_officer', 'district_authority', 'state_department', 'central_oversight', 'system_admin')
def api_fraud_report():
    """Fraud detection analysis for all complaints. Authority only."""
    complaints = get_all_complaints(limit=200)
    report = generate_fraud_report(complaints)
    return jsonify(report)


@app.route('/api/analytics/duplicates', methods=['GET'])
@require_role('local_officer', 'district_authority', 'state_department', 'central_oversight', 'system_admin')
def api_duplicates():
    """Duplicate complaint detection. Authority only."""
    complaints = get_all_complaints(limit=200)
    duplicates = find_duplicates(complaints)
    return jsonify({"duplicate_groups": duplicates, "total_groups": len(duplicates)})


# ═══════════════════════════════════════════════════════════════
#  AUDIT & ADMIN API
# ═══════════════════════════════════════════════════════════════

@app.route('/api/audit', methods=['GET'])
@require_role('system_admin')
def api_audit_log():
    """Audit log — admin only."""
    limit = request.args.get('limit', 100, type=int)
    logs = get_audit_log(limit)
    return jsonify({"audit_log": logs, "count": len(logs)})


@app.route('/api/admin/users', methods=['GET'])
@require_role('system_admin')
def api_admin_users():
    """List all users — admin only."""
    users = get_all_users()
    return jsonify({"users": users})


@app.route('/api/admin/users/<int:user_id>', methods=['DELETE'])
@require_role('system_admin')
def api_admin_delete_user(user_id):
    """Delete user — admin only."""
    user = g.current_user
    delete_user(user_id, user['user_id'], user['username'])
    return jsonify({"message": "User deleted"})


@app.route('/api/knowledge', methods=['GET'])
@require_auth
def api_knowledge():
    """Get knowledge base entries."""
    entries = get_all_knowledge()
    return jsonify({"knowledge": entries})


@app.route('/api/knowledge', methods=['POST'])
@require_role('system_admin')
def api_add_knowledge():
    """Add knowledge base entry — admin only."""
    data = request.get_json()
    add_knowledge_entry(
        data.get('sector', ''),
        data.get('title', ''),
        data.get('content', ''),
        data.get('source', ''),
        data.get('keywords', '')
    )
    return jsonify({"message": "Knowledge entry added"}), 201


@app.route('/api/config/roles', methods=['GET'])
def api_roles():
    """Public: list available roles."""
    return jsonify({"roles": config.ROLES})


@app.route('/api/config/sectors', methods=['GET'])
def api_sectors():
    """Public: list governance sectors."""
    return jsonify({"sectors": config.GOVERNANCE_SECTORS})


@app.route('/api/config/jurisdictions', methods=['GET'])
def api_jurisdictions():
    """Public: list jurisdictions."""
    return jsonify({"jurisdictions": config.JURISDICTIONS})


@app.route('/api/config/locations', methods=['GET'])
def api_locations():
    """Public: list all India locations with jurisdiction mapping."""
    locations = get_all_locations()
    mapping = {loc: get_jurisdiction_for_location(loc) for loc in locations}
    return jsonify({"locations": locations, "mapping": mapping})


# ═══════════════════════════════════════════════════════════════
#  RESOLUTION ROADMAP & PREDICTIVE RISK API
# ═══════════════════════════════════════════════════════════════

@app.route('/api/complaints/<int:complaint_id>/roadmap', methods=['GET'])
@require_auth
def api_complaint_roadmap(complaint_id):
    """Generate a resolution roadmap for a complaint."""
    complaint = get_complaint(complaint_id)
    if not complaint:
        return jsonify({"error": "Complaint not found"}), 404
    user = g.current_user
    if user['role'] == 'citizen' and complaint['user_id'] != user['user_id']:
        return jsonify({"error": "Access denied"}), 403
        
    # Attach AI analysis so roadmap engine knows about cross-sector coordination
    from backend.database import get_ai_decision
    ai = get_ai_decision(complaint_id)
    if ai:
        complaint['ai_analysis'] = ai.get('decision', {})
        
    roadmap = generate_resolution_roadmap(complaint)
    return jsonify(roadmap)


@app.route('/api/complaints/<int:complaint_id>/predictions', methods=['GET'])
@require_auth
def api_complaint_predictions(complaint_id):
    """Generate predictive risk analysis for a complaint."""
    complaint = get_complaint(complaint_id)
    if not complaint:
        return jsonify({"error": "Complaint not found"}), 404
    user = g.current_user
    if user['role'] == 'citizen' and complaint['user_id'] != user['user_id']:
        return jsonify({"error": "Access denied"}), 403
        
    # Attach AI analysis so prediction engine knows about sectors
    from backend.database import get_ai_decision
    ai = get_ai_decision(complaint_id)
    if ai:
        complaint['ai_analysis'] = ai.get('decision', {})
        
    predictions = predict_future_risks(complaint)
    return jsonify(predictions)


# ═══════════════════════════════════════════════════════════════
#  REPORT API
# ═══════════════════════════════════════════════════════════════

@app.route('/api/reports/<int:complaint_id>/pdf', methods=['GET'])
@require_auth
def api_report_pdf(complaint_id):
    """Generate and download a PDF report for a complaint."""
    complaint = get_complaint(complaint_id)
    if not complaint:
        return jsonify({"error": "Complaint not found"}), 404

    user = g.current_user
    # Citizens cannot access the full algorithmic government report
    if user['role'] == 'citizen':
        return jsonify({"error": "Access denied. Only government officials can download the full impact report."}), 403

    # AI analysis must be fetched from the database explicitly for the PDF report
    ai = get_ai_decision(complaint_id)
    ai_analysis = ai['decision'] if ai else None

    # Fetch visual evidence AI summaries
    attachments = get_attachments(complaint_id)
    
    # Generate PDF
    pdf_bytes = generate_complaint_pdf(complaint, ai_analysis, attachments)

    log_audit(user['user_id'], user['username'], "REPORT_DOWNLOADED", "complaint",
              str(complaint_id), "PDF report generated")

    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'CivicResolve_Report_{complaint_id}.pdf'
    )


@app.route('/api/reports/<int:complaint_id>/receipt', methods=['GET'])
@require_auth
def api_report_receipt(complaint_id):
    """Generate and download a receipt PDF for a complaint (Citizens)."""
    complaint = get_complaint(complaint_id)
    if not complaint:
        return jsonify({"error": "Complaint not found"}), 404

    user = g.current_user
    # Ensure citizens only download their own receipt
    if user['role'] == 'citizen' and complaint.get('user_id') != user['user_id']:
        return jsonify({"error": "Access denied"}), 403

    pdf_bytes = generate_receipt_pdf(complaint)

    log_audit(user['user_id'], user['username'], "RECEIPT_DOWNLOADED", "complaint",
              str(complaint_id), "Receipt PDF generated")

    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'CivicResolve_Receipt_{complaint_id}.pdf'
    )


# ═══════════════════════════════════════════════════════════════
#  ERROR HANDLERS
# ═══════════════════════════════════════════════════════════════

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Resource not found"}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error"}), 500


# ═══════════════════════════════════════════════════════════════
#  RUN
# ═══════════════════════════════════════════════════════════════
if __name__ == '__main__':
    print(f"\n {'='*60}")
    print(f"  {config.APP_NAME} v{config.APP_VERSION}")
    print(f"  AI-Powered Governance Intelligence Platform")
    print(f"  Server: http://localhost:{config.PORT}")
    print(f"  Security: AES-256-GCM Encryption | JWT Auth | RBAC")
    print(f" {'='*60}\n")
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
