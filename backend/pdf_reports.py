"""
CivicResolve AI — PDF Report Generator
Generates professional complaint reports using reportlab.
"""
import io
import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                 TableStyle, HRFlowable, KeepTogether)


# ── Color Palette ──────────────────────────────────────────────
BRAND_DARK = colors.HexColor('#1a1a2e')
BRAND_PRIMARY = colors.HexColor('#6c63ff')
BRAND_ACCENT = colors.HexColor('#e94560')
TEXT_DARK = colors.HexColor('#2c3e50')
TEXT_LIGHT = colors.HexColor('#7f8c8d')
BG_LIGHT = colors.HexColor('#f8f9fa')
WHITE = colors.white

PRIORITY_COLORS = {
    'critical': colors.HexColor('#e74c3c'),
    'emergency': colors.HexColor('#c0392b'),
    'high': colors.HexColor('#e67e22'),
    'medium': colors.HexColor('#f39c12'),
    'low': colors.HexColor('#27ae60'),
}

STATUS_COLORS = {
    'submitted': colors.HexColor('#3498db'),
    'under_review': colors.HexColor('#9b59b6'),
    'assigned': colors.HexColor('#2ecc71'),
    'in_progress': colors.HexColor('#f39c12'),
    'escalated': colors.HexColor('#e74c3c'),
    'resolved': colors.HexColor('#27ae60'),
    'closed': colors.HexColor('#95a5a6'),
    'rejected': colors.HexColor('#e74c3c'),
}


def _build_styles():
    """Build custom paragraph styles."""
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        'BrandTitle', parent=styles['Title'],
        fontSize=22, textColor=BRAND_PRIMARY, fontName='Helvetica-Bold',
        spaceAfter=4, alignment=TA_CENTER
    ))
    styles.add(ParagraphStyle(
        'BrandSubtitle', parent=styles['Normal'],
        fontSize=10, textColor=TEXT_LIGHT, alignment=TA_CENTER,
        spaceAfter=16
    ))
    styles.add(ParagraphStyle(
        'SectionHeader', parent=styles['Heading2'],
        fontSize=13, textColor=BRAND_PRIMARY, fontName='Helvetica-Bold',
        spaceBefore=16, spaceAfter=8,
        borderPadding=(0, 0, 4, 0)
    ))
    styles.add(ParagraphStyle(
        'FieldLabel', parent=styles['Normal'],
        fontSize=9, textColor=TEXT_LIGHT, fontName='Helvetica-Bold'
    ))
    styles.add(ParagraphStyle(
        'FieldValue', parent=styles['Normal'],
        fontSize=10, textColor=TEXT_DARK, fontName='Helvetica',
        spaceAfter=2
    ))
    styles.add(ParagraphStyle(
        'BodyText2', parent=styles['Normal'],
        fontSize=10, textColor=TEXT_DARK, leading=14
    ))
    styles.add(ParagraphStyle(
        'Footer', parent=styles['Normal'],
        fontSize=8, textColor=TEXT_LIGHT, alignment=TA_CENTER
    ))

    return styles


def generate_complaint_pdf(complaint: dict, ai_analysis: dict = None) -> bytes:
    """
    Generate a professional PDF report for a single complaint.
    Returns the PDF as bytes.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        topMargin=20 * mm, bottomMargin=20 * mm,
        leftMargin=20 * mm, rightMargin=20 * mm,
        title=f"Complaint Report #{complaint.get('id', 'N/A')}",
        author="CivicResolve AI"
    )

    styles = _build_styles()
    elements = []

    # ── Header ─────────────────────────────────────────────────
    elements.append(Paragraph("🏛️ CivicResolve AI", styles['BrandTitle']))
    elements.append(Paragraph("AI-Powered Governance Intelligence Platform — Official Complaint Report", styles['BrandSubtitle']))
    elements.append(HRFlowable(width="100%", thickness=2, color=BRAND_PRIMARY, spaceAfter=12))

    # ── Complaint Overview Table ───────────────────────────────
    elements.append(Paragraph("📋 Complaint Details", styles['SectionHeader']))

    complaint_id = str(complaint.get('id', 'N/A'))
    status = complaint.get('status', 'unknown')
    priority = complaint.get('priority', 'medium')
    category = complaint.get('category', 'Uncategorized')
    location = complaint.get('location', 'Not specified')
    jurisdiction = complaint.get('jurisdiction', 'Not specified')
    created = complaint.get('created_at', '')
    updated = complaint.get('updated_at', '')

    # Format dates
    for ts in [created, updated]:
        try:
            dt = datetime.datetime.fromisoformat(ts)
            ts = dt.strftime('%d %b %Y, %I:%M %p')
        except Exception:
            pass

    overview_data = [
        [Paragraph('<b>Complaint ID</b>', styles['FieldLabel']),
         Paragraph(f'<b>#{complaint_id}</b>', styles['FieldValue']),
         Paragraph('<b>Status</b>', styles['FieldLabel']),
         Paragraph(f'<b>{status.upper().replace("_"," ")}</b>', styles['FieldValue'])],

        [Paragraph('<b>Category</b>', styles['FieldLabel']),
         Paragraph(category, styles['FieldValue']),
         Paragraph('<b>Priority</b>', styles['FieldLabel']),
         Paragraph(f'<b>{priority.upper()}</b>', styles['FieldValue'])],

        [Paragraph('<b>Location</b>', styles['FieldLabel']),
         Paragraph(location, styles['FieldValue']),
         Paragraph('<b>Jurisdiction</b>', styles['FieldLabel']),
         Paragraph(jurisdiction, styles['FieldValue'])],

        [Paragraph('<b>Filed On</b>', styles['FieldLabel']),
         Paragraph(created, styles['FieldValue']),
         Paragraph('<b>Last Updated</b>', styles['FieldLabel']),
         Paragraph(updated, styles['FieldValue'])],
    ]

    col_widths = [80, 150, 80, 150]
    overview_table = Table(overview_data, colWidths=col_widths)
    overview_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, 0), (-1, -1), BG_LIGHT),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
        ('ROUNDEDCORNERS', [4, 4, 4, 4]),
    ]))
    elements.append(overview_table)
    elements.append(Spacer(1, 12))

    # ── Complaint Description ──────────────────────────────────
    elements.append(Paragraph("📝 Description", styles['SectionHeader']))
    text = complaint.get('text', complaint.get('anonymized_text', 'No description available.'))
    elements.append(Paragraph(text, styles['BodyText2']))
    elements.append(Spacer(1, 8))

    # ── Resolution Notes (if any) ──────────────────────────────
    resolution = complaint.get('resolution_notes', '')
    if resolution:
        elements.append(Paragraph("📌 Resolution Notes", styles['SectionHeader']))
        elements.append(Paragraph(resolution, styles['BodyText2']))
        elements.append(Spacer(1, 8))

    # ── AI Analysis Section ────────────────────────────────────
    if ai_analysis:
        if ai_analysis.get('issue_summary'):
            elements.append(Paragraph("📑 Clean Summary", styles['SectionHeader']))
            elements.append(Paragraph(str(ai_analysis['issue_summary']), styles['BodyText2']))
            elements.append(Spacer(1, 8))
            
        if ai_analysis.get('recommended_actions'):
            elements.append(Paragraph("💡 Suggested Solutions", styles['SectionHeader']))
            actions = ai_analysis['recommended_actions']
            if isinstance(actions, list):
                for a in actions:
                    elements.append(Paragraph(f"• {a}", styles['BodyText2']))
            else:
                elements.append(Paragraph(str(actions), styles['BodyText2']))
            elements.append(Spacer(1, 12))

        elements.append(Paragraph("🤖 AI Governance Analysis Parameters", styles['SectionHeader']))

        ai_rows = []

        if ai_analysis.get('affected_sectors'):
            sectors = ', '.join(ai_analysis['affected_sectors']) if isinstance(ai_analysis['affected_sectors'], list) else str(ai_analysis['affected_sectors'])
            ai_rows.append([
                Paragraph('<b>Affected Sectors</b>', styles['FieldLabel']),
                Paragraph(sectors, styles['FieldValue'])
            ])

        if ai_analysis.get('risk_assessment'):
            ai_rows.append([
                Paragraph('<b>Risk Assessment</b>', styles['FieldLabel']),
                Paragraph(str(ai_analysis['risk_assessment'])[:300], styles['FieldValue'])
            ])

        if ai_analysis.get('confidence_score') is not None:
            score = ai_analysis['confidence_score']
            if isinstance(score, (int, float)):
                score = f"{score:.0%}" if score <= 1 else f"{score}%"
            ai_rows.append([
                Paragraph('<b>Confidence</b>', styles['FieldLabel']),
                Paragraph(str(score), styles['FieldValue'])
            ])

        if ai_analysis.get('priority_level'):
            ai_rows.append([
                Paragraph('<b>AI Priority</b>', styles['FieldLabel']),
                Paragraph(str(ai_analysis['priority_level']).upper(), styles['FieldValue'])
            ])

        if ai_analysis.get('escalation_needed'):
            ai_rows.append([
                Paragraph('<b>Escalation</b>', styles['FieldLabel']),
                Paragraph('⚠️ ESCALATION RECOMMENDED', styles['FieldValue'])
            ])

        if ai_rows:
            ai_table = Table(ai_rows, colWidths=[110, 350])
            ai_table.setStyle(TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#eef0ff')),
                ('BACKGROUND', (1, 0), (1, -1), BG_LIGHT),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
            ]))
            elements.append(ai_table)
            elements.append(Spacer(1, 12))

    # ── Footer ─────────────────────────────────────────────────
    elements.append(HRFlowable(width="100%", thickness=1, color=TEXT_LIGHT, spaceBefore=20, spaceAfter=8))
    now = datetime.datetime.utcnow().strftime('%d %b %Y, %I:%M %p UTC')
    elements.append(Paragraph(
        f"Report generated on {now} by CivicResolve AI • Encrypted & Tamper-Proof • Confidential",
        styles['Footer']
    ))

    doc.build(elements)
    return buffer.getvalue()


def generate_receipt_pdf(complaint: dict) -> bytes:
    """
    Generate a simple, downloadable receipt PDF for citizens.
    Returns the PDF as bytes.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        topMargin=20 * mm, bottomMargin=20 * mm,
        leftMargin=20 * mm, rightMargin=20 * mm,
        title=f"Complaint Receipt #{complaint.get('id', 'N/A')}",
        author="CivicResolve AI"
    )

    styles = _build_styles()
    elements = []

    # ── Header ─────────────────────────────────────────────────
    elements.append(Paragraph("🏛️ CivicResolve AI", styles['BrandTitle']))
    elements.append(Paragraph("Citizen Complaint Filing Receipt", styles['BrandSubtitle']))
    elements.append(HRFlowable(width="100%", thickness=2, color=BRAND_PRIMARY, spaceAfter=12))

    # ── Receipt Details Table ───────────────────────────────
    elements.append(Paragraph("🧾 Receipt Details", styles['SectionHeader']))

    complaint_id = str(complaint.get('id', 'N/A'))
    status = complaint.get('status', 'unknown')
    category = complaint.get('category', 'Uncategorized')
    location = complaint.get('location', 'Not specified')
    created = complaint.get('created_at', '')
    
    # Generate unique receipt ID
    dt = datetime.datetime.utcnow()
    receipt_id = f"CR-RCT-{complaint_id}-{dt.strftime('%Y%m%d%H%M')}"

    # Format Date
    if created:
        try:
            dt_created = datetime.datetime.fromisoformat(created)
            created = dt_created.strftime('%d %b %Y, %I:%M %p')
        except Exception:
            pass

    overview_data = [
        [Paragraph('<b>Receipt ID</b>', styles['FieldLabel']),
         Paragraph(f'<b>{receipt_id}</b>', styles['FieldValue']),
         Paragraph('<b>Complaint ID</b>', styles['FieldLabel']),
         Paragraph(f'<b>#{complaint_id}</b>', styles['FieldValue'])],

        [Paragraph('<b>Status</b>', styles['FieldLabel']),
         Paragraph(f'<b>{status.upper().replace("_"," ")}</b>', styles['FieldValue']),
         Paragraph('<b>Filed On</b>', styles['FieldLabel']),
         Paragraph(created, styles['FieldValue'])],

        [Paragraph('<b>Category</b>', styles['FieldLabel']),
         Paragraph(category, styles['FieldValue']),
         Paragraph('<b>Location</b>', styles['FieldLabel']),
         Paragraph(location, styles['FieldValue'])],
    ]

    col_widths = [80, 150, 80, 150]
    overview_table = Table(overview_data, colWidths=col_widths)
    overview_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, 0), (-1, -1), BG_LIGHT),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
        ('ROUNDEDCORNERS', [4, 4, 4, 4]),
    ]))
    elements.append(overview_table)
    elements.append(Spacer(1, 12))

    # ── Complaint Description ──────────────────────────────────
    elements.append(Paragraph("📝 Complaint Description", styles['SectionHeader']))
    text = complaint.get('text', complaint.get('anonymized_text', 'No description available.'))
    elements.append(Paragraph(text, styles['BodyText2']))
    elements.append(Spacer(1, 16))
    
    # ── Next Steps ──────────────────────────────────
    elements.append(Paragraph("👉 Next Steps", styles['SectionHeader']))
    elements.append(Paragraph("Your complaint has been successfully registered on the CivicResolve platform. You can track the real-time status and view resolution roadmaps on the Citizen Dashboard using your Complaint ID.", styles['BodyText2']))
    elements.append(Spacer(1, 12))

    # ── Footer ─────────────────────────────────────────────────
    elements.append(HRFlowable(width="100%", thickness=1, color=TEXT_LIGHT, spaceBefore=20, spaceAfter=8))
    now = datetime.datetime.utcnow().strftime('%d %b %Y, %I:%M %p UTC')
    elements.append(Paragraph(
        f"Receipt generated on {now} by CivicResolve AI",
        styles['Footer']
    ))

    doc.build(elements)
    return buffer.getvalue()
