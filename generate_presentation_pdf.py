"""
Generate PDF presentation script for GreenLedger team of 5
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from datetime import datetime

def create_presentation_pdf():
    """Generate professional PDF presentation script"""
    
    filename = "GreenLedger_Presentation_Script_5_Members.pdf"
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        rightMargin=0.75*inch,
        leftMargin=0.75*inch,
        topMargin=0.75*inch,
        bottomMargin=0.75*inch
    )
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2E7D32'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#424242'),
        spaceAfter=20,
        alignment=TA_CENTER
    )
    
    member_title_style = ParagraphStyle(
        'MemberTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1976D2'),
        spaceAfter=15,
        spaceBefore=20,
        fontName='Helvetica-Bold'
    )
    
    section_heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#424242'),
        spaceAfter=10,
        spaceBefore=15,
        fontName='Helvetica-Bold'
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['BodyText'],
        fontSize=11,
        textColor=colors.black,
        spaceAfter=12,
        alignment=TA_JUSTIFY,
        leading=16
    )
    
    bullet_style = ParagraphStyle(
        'CustomBullet',
        parent=styles['BodyText'],
        fontSize=10,
        textColor=colors.black,
        spaceAfter=8,
        leftIndent=20,
        bulletIndent=10
    )
    
    code_style = ParagraphStyle(
        'CodeBlock',
        parent=styles['Code'],
        fontSize=9,
        textColor=colors.HexColor('#D32F2F'),
        spaceAfter=10,
        leftIndent=20,
        fontName='Courier'
    )
    
    # Title Page
    elements.append(Spacer(1, 1.5*inch))
    elements.append(Paragraph("🌱 GREENLEDGER", title_style))
    elements.append(Paragraph("ESG Compliance Platform", subtitle_style))
    elements.append(Spacer(1, 0.3*inch))
    elements.append(Paragraph("TEAM PRESENTATION SCRIPT", member_title_style))
    elements.append(Paragraph("For 5-Member Team", body_style))
    elements.append(Spacer(1, 0.5*inch))
    
    # Project info table
    project_data = [
        ['Project Type:', 'ESG Compliance Platform'],
        ['Technology:', 'Django + MySQL + Python'],
        ['Team Size:', '5 Members'],
        ['Duration:', '15-20 Minutes'],
        ['Generated:', datetime.now().strftime('%B %d, %Y')]
    ]
    
    project_table = Table(project_data, colWidths=[2*inch, 3.5*inch])
    project_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8F5E9')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
    ]))
    
    elements.append(project_table)
    elements.append(PageBreak())
    
    # ==================== MEMBER 1 ====================
    elements.append(Paragraph("👤 MEMBER 1: Introduction & Project Overview", member_title_style))
    elements.append(Paragraph("Time: 3-4 minutes", body_style))
    elements.append(Spacer(1, 0.2*inch))
    
    elements.append(Paragraph("Opening Statement:", section_heading_style))
    elements.append(Paragraph(
        '"Good morning/afternoon, everyone. Today, our team is going to present <b>GreenLedger</b>, '
        'a production-quality ESG compliance platform designed to solve a critical real-world problem '
        'in carbon emission tracking and reporting."',
        body_style
    ))
    
    elements.append(Paragraph("1.1 The Problem Statement", section_heading_style))
    elements.append(Paragraph('"Let me start by explaining the problem we\'re addressing:"', body_style))
    
    elements.append(Paragraph("• <b>Context:</b> Large enterprises are legally required to report carbon emissions under ESG regulations", bullet_style))
    elements.append(Paragraph("• <b>Scope-3 Challenge:</b> Vendor emissions account for 70-90% of total emissions", bullet_style))
    elements.append(Paragraph("• <b>Current Pain Points:</b>", bullet_style))
    elements.append(Paragraph("&nbsp;&nbsp;&nbsp;- Small vendors lack standardized reporting tools", bullet_style))
    elements.append(Paragraph("&nbsp;&nbsp;&nbsp;- Data collection is manual and error-prone", bullet_style))
    elements.append(Paragraph("&nbsp;&nbsp;&nbsp;- No automated anomaly detection", bullet_style))
    elements.append(Paragraph("&nbsp;&nbsp;&nbsp;- Difficult to maintain audit trails", bullet_style))
    
    elements.append(Paragraph("1.2 Our Solution: GreenLedger", section_heading_style))
    elements.append(Paragraph('"GreenLedger addresses these challenges through:"', body_style))
    
    elements.append(Paragraph("1. <b>Standardized Data Collection:</b> Centralized platform for vendors", bullet_style))
    elements.append(Paragraph("2. <b>Automated Calculations:</b> Using validated emission factors", bullet_style))
    elements.append(Paragraph("3. <b>Intelligent Audit System:</b> Automated variance detection", bullet_style))
    elements.append(Paragraph("4. <b>Green Tier Incentives:</b> Scoring system for improvement", bullet_style))
    elements.append(Paragraph("5. <b>Professional Reports:</b> PDF certificates for compliance", bullet_style))
    
    elements.append(Paragraph("1.3 Key Characteristics", section_heading_style))
    elements.append(Paragraph("✅ <b>Deterministic:</b> All calculations use predefined, traceable factors", bullet_style))
    elements.append(Paragraph("✅ <b>Auditable:</b> Complete transparency in business logic", bullet_style))
    elements.append(Paragraph("✅ <b>Offline-capable:</b> No external API dependencies", bullet_style))
    elements.append(Paragraph("✅ <b>Compliance-focused:</b> Built for ESG reporting", bullet_style))
    
    elements.append(Paragraph("1.4 Project Statistics", section_heading_style))
    
    stats_data = [
        ['Metric', 'Value'],
        ['Total Files', '50+'],
        ['Lines of Code', '3,500+'],
        ['Django Apps', '5 (accounts, vendors, emissions, compliance, reports)'],
        ['Database Models', '9'],
        ['Business Logic Engines', '3 core engines']
    ]
    
    stats_table = Table(stats_data, colWidths=[2.5*inch, 4*inch])
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E7D32')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')])
    ]))
    
    elements.append(stats_table)
    
    elements.append(Spacer(1, 0.2*inch))
    elements.append(Paragraph("Transition to Next Speaker:", section_heading_style))
    elements.append(Paragraph(
        '"Now that you understand the problem and our solution, I\'ll hand it over to [Member 2] '
        'who will walk you through our system architecture and technology stack."',
        body_style
    ))
    
    elements.append(PageBreak())
    
    # ==================== MEMBER 2 ====================
    elements.append(Paragraph("👤 MEMBER 2: System Architecture & Technology Stack", member_title_style))
    elements.append(Paragraph("Time: 3-4 minutes", body_style))
    elements.append(Spacer(1, 0.2*inch))
    
    elements.append(Paragraph("Opening:", section_heading_style))
    elements.append(Paragraph(
        '"Thank you, [Member 1]. Now let me explain how we architected GreenLedger for '
        'scalability, maintainability, and production readiness."',
        body_style
    ))
    
    elements.append(Paragraph("2.1 High-Level Architecture", section_heading_style))
    elements.append(Paragraph('"Our system follows a clean, layered architecture:"', body_style))
    
    elements.append(Paragraph("User Layer (3 roles) → Django Web App → Business Logic Layer → MySQL Database", code_style))
    
    elements.append(Paragraph("<b>Three User Roles:</b>", body_style))
    elements.append(Paragraph("1. <b>Vendors:</b> Submit data, view dashboards, generate certificates", bullet_style))
    elements.append(Paragraph("2. <b>Enterprises:</b> Monitor vendor data, analyze Scope-3 totals", bullet_style))
    elements.append(Paragraph("3. <b>Admins:</b> Manage system configuration and emission factors", bullet_style))
    
    elements.append(Paragraph("2.2 Application Structure", section_heading_style))
    elements.append(Paragraph('"We organized into 5 specialized Django apps:"', body_style))
    
    elements.append(Paragraph("1. <b>accounts/</b> - Authentication & user management", bullet_style))
    elements.append(Paragraph("2. <b>vendors/</b> - Vendor profiles, facilities, dashboards", bullet_style))
    elements.append(Paragraph("3. <b>emissions/</b> - Core tracking, calculation, variance detection", bullet_style))
    elements.append(Paragraph("4. <b>compliance/</b> - Green Tier scoring algorithm", bullet_style))
    elements.append(Paragraph("5. <b>reports/</b> - PDF certificate generation", bullet_style))
    
    elements.append(Paragraph("2.3 Technology Stack", section_heading_style))
    
    tech_data = [
        ['Component', 'Technology', 'Why?'],
        ['Backend', 'Django 6.0', 'Mature, secure, built-in admin'],
        ['Database', 'MySQL 8.0+', 'ACID compliance for ESG data'],
        ['Language', 'Python 3.12+', 'Clean, readable business logic'],
        ['PDF Generation', 'ReportLab', 'Professional certificates'],
        ['Frontend', 'HTML5, CSS3, JS', 'Clean, responsive, no bloat']
    ]
    
    tech_table = Table(tech_data, colWidths=[1.5*inch, 2*inch, 3*inch])
    tech_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976D2')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#E3F2FD')])
    ]))
    
    elements.append(tech_table)
    
    elements.append(Paragraph("2.4 Why NO AI?", section_heading_style))
    elements.append(Paragraph('"This is a critical design decision. ESG compliance requires:"', body_style))
    
    elements.append(Paragraph("✅ Deterministic calculations (same result every time)", bullet_style))
    elements.append(Paragraph("✅ Explainable logic (auditors can verify)", bullet_style))
    elements.append(Paragraph("✅ Complete audit trails", bullet_style))
    elements.append(Paragraph("✅ Regulatory compliance", bullet_style))
    
    elements.append(Paragraph("<b>AI/ML would introduce:</b>", body_style))
    elements.append(Paragraph("❌ Black-box decisions", bullet_style))
    elements.append(Paragraph("❌ Non-deterministic outputs", bullet_style))
    elements.append(Paragraph("❌ Difficult audit processes", bullet_style))
    
    elements.append(Paragraph(
        '"We use <b>rule-based logic</b> with stored emission factors — every calculation is traceable."',
        body_style
    ))
    
    elements.append(Paragraph("2.5 Database Schema Overview", section_heading_style))
    elements.append(Paragraph("Users (1:1) → Vendors (1:N) → Facilities (1:N) → EmissionLogs", code_style))
    elements.append(Paragraph("• <b>EmissionReferences:</b> Validated emission factors", bullet_style))
    elements.append(Paragraph("• <b>ComplianceScores:</b> Historical tier calculations", bullet_style))
    elements.append(Paragraph("• <b>ComplianceReports:</b> Generated PDF metadata", bullet_style))
    elements.append(Paragraph("• <b>AuditRules:</b> Configurable variance thresholds", bullet_style))
    
    elements.append(Spacer(1, 0.2*inch))
    elements.append(Paragraph("Transition:", section_heading_style))
    elements.append(Paragraph(
        '"Now that you understand our architecture, [Member 3] will demonstrate the core business logic."',
        body_style
    ))
    
    elements.append(PageBreak())
    
    # ==================== MEMBER 3 ====================
    elements.append(Paragraph("👤 MEMBER 3: Core Business Logic & Calculation Engines", member_title_style))
    elements.append(Paragraph("Time: 4-5 minutes", body_style))
    elements.append(Spacer(1, 0.2*inch))
    
    elements.append(Paragraph("Opening:", section_heading_style))
    elements.append(Paragraph(
        '"Thank you, [Member 2]. The heart of GreenLedger is its three intelligent engines."',
        body_style
    ))
    
    elements.append(Paragraph("3.1 Emission Calculation Engine", section_heading_style))
    elements.append(Paragraph('"Located in emissions/services.py:"', body_style))
    
    elements.append(Paragraph("<b>Input Data:</b>", body_style))
    elements.append(Paragraph("• Electricity usage (kWh)", bullet_style))
    elements.append(Paragraph("• Fuel consumption (liters)", bullet_style))
    elements.append(Paragraph("• Transport distance (km)", bullet_style))
    
    elements.append(Paragraph("<b>Formula:</b> CO₂e = usage × emission_factor", body_style))
    
    elements.append(Paragraph("<b>Example Calculation:</b>", body_style))
    elements.append(Paragraph("Electricity: 1000 kWh × 0.82 = 820 kg CO₂e", code_style))
    elements.append(Paragraph("Fuel: 500 liters × 2.68 = 1,340 kg CO₂e", code_style))
    elements.append(Paragraph("Transport: 2000 km × 0.12 = 240 kg CO₂e", code_style))
    elements.append(Paragraph("─────────────────────────────────", code_style))
    elements.append(Paragraph("Total Emissions: 2,400 kg CO₂e", code_style))
    
    elements.append(Paragraph("3.2 Variance Detection Engine", section_heading_style))
    elements.append(Paragraph('"This is our intelligent fraud and error detection system:"', body_style))
    
    elements.append(Paragraph("<b>Logic Flow:</b>", body_style))
    elements.append(Paragraph("1. Fetch last N submissions (default: 3)", bullet_style))
    elements.append(Paragraph("2. Calculate historical average", bullet_style))
    elements.append(Paragraph("3. Compare current submission", bullet_style))
    elements.append(Paragraph("4. If deviation > 25% → Flag for audit", bullet_style))
    
    elements.append(Paragraph("<b>Example:</b>", body_style))
    elements.append(Paragraph("Historical Average: 2,000 kg CO₂e", code_style))
    elements.append(Paragraph("Current Submission: 3,000 kg CO₂e", code_style))
    elements.append(Paragraph("Variance: |3000-2000| / 2000 × 100 = 50%", code_style))
    elements.append(Paragraph("Result: FLAGGED (exceeds 25%)", code_style))
    
    elements.append(Paragraph("<b>Benefits:</b> Prevents errors, detects fraud, improves data quality", body_style))
    
    elements.append(Paragraph("3.3 Green Tier Scoring Engine", section_heading_style))
    elements.append(Paragraph('"Motivates vendors to improve sustainability:"', body_style))
    
    elements.append(Paragraph("<b>Scoring Formula:</b>", body_style))
    elements.append(Paragraph("Total = (Completeness×30%) + (Reduction×50%) + (Timeliness×20%)", code_style))
    
    elements.append(Paragraph("<b>Components:</b>", body_style))
    elements.append(Paragraph("1. <b>Completeness (30%):</b> Submission count / Expected count", bullet_style))
    elements.append(Paragraph("2. <b>Reduction (50%):</b> Recent vs previous average trend", bullet_style))
    elements.append(Paragraph("3. <b>Timeliness (20%):</b> On-time submission rate", bullet_style))
    
    elements.append(Paragraph("<b>Tier Assignment:</b>", body_style))
    elements.append(Paragraph("🥇 <b>Gold:</b> Score ≥ 80 (Top performers)", bullet_style))
    elements.append(Paragraph("🥈 <b>Silver:</b> Score ≥ 60 (Good performers)", bullet_style))
    elements.append(Paragraph("🥉 <b>Bronze:</b> Score ≥ 40 (Needs improvement)", bullet_style))
    elements.append(Paragraph("⚪ <b>Unrated:</b> Score < 40 (Significant issues)", bullet_style))
    
    elements.append(Paragraph("3.4 Scenario Simulation", section_heading_style))
    elements.append(Paragraph('Example: "What if I reduce electricity by 15%?"', body_style))
    elements.append(Paragraph("→ System calculates new projected emissions and shows savings", bullet_style))
    elements.append(Paragraph("→ <b>Important:</b> Simulations are NOT stored (read-only)", bullet_style))
    
    elements.append(Spacer(1, 0.2*inch))
    elements.append(Paragraph("Transition:", section_heading_style))
    elements.append(Paragraph(
        '"These engines work seamlessly together. Now [Member 4] will show how users interact with the system."',
        body_style
    ))
    
    elements.append(PageBreak())
    
    # ==================== MEMBER 4 ====================
    elements.append(Paragraph("👤 MEMBER 4: User Workflows & System Demonstration", member_title_style))
    elements.append(Paragraph("Time: 4-5 minutes", body_style))
    elements.append(Spacer(1, 0.2*inch))
    
    elements.append(Paragraph("Opening:", section_heading_style))
    elements.append(Paragraph(
        '"Thank you, [Member 3]. Let me walk you through the actual user experience."',
        body_style
    ))
    
    elements.append(Paragraph("4.1 Vendor Journey: Registration to Certificate", section_heading_style))
    
    elements.append(Paragraph("<b>Step 1: User Registration</b>", body_style))
    elements.append(Paragraph("• Register with email, username, password", bullet_style))
    elements.append(Paragraph("• Select role: 'Vendor'", bullet_style))
    
    elements.append(Paragraph("<b>Step 2: Vendor Profile Creation</b>", body_style))
    elements.append(Paragraph("• Enter company details (name, registration, industry, address)", bullet_style))
    elements.append(Paragraph("• Initial tier: 'Unrated'", bullet_style))
    
    elements.append(Paragraph("<b>Step 3: Facility Setup (Optional)</b>", body_style))
    elements.append(Paragraph("• Add multiple facilities for different locations", bullet_style))
    
    elements.append(Paragraph("<b>Step 4: Emission Data Submission</b>", body_style))
    elements.append(Paragraph("• Navigate to 'Submit Emission Data'", bullet_style))
    elements.append(Paragraph("• Select reporting period (month/year)", bullet_style))
    elements.append(Paragraph("• Input: Electricity (1500 kWh), Fuel (300 L), Transport (1200 km)", bullet_style))
    elements.append(Paragraph("• Click 'Submit'", bullet_style))
    
    elements.append(Paragraph("<b>What Happens Behind the Scenes:</b>", body_style))
    elements.append(Paragraph("1. Fetch emission factors", bullet_style))
    elements.append(Paragraph("2. Calculate emissions (EmissionCalculator)", bullet_style))
    elements.append(Paragraph("3. Store in EmissionLog", bullet_style))
    elements.append(Paragraph("4. Run variance check (VarianceEngine)", bullet_style))
    elements.append(Paragraph("5. Update Green Tier (GreenTierScoring)", bullet_style))
    elements.append(Paragraph("6. Display results", bullet_style))
    
    elements.append(Paragraph("<b>Step 5: View Dashboard</b>", body_style))
    elements.append(Paragraph("• Emission history, tier status, audit flags, trends", bullet_style))
    
    elements.append(Paragraph("<b>Step 6: Generate Certificate</b>", body_style))
    elements.append(Paragraph("• Click on emission log → Generate PDF certificate", bullet_style))
    
    elements.append(Paragraph("4.2 Vendor Dashboard Features", section_heading_style))
    elements.append(Paragraph("• Total emissions to date", bullet_style))
    elements.append(Paragraph("• Average monthly emissions", bullet_style))
    elements.append(Paragraph("• Number of flagged submissions", bullet_style))
    elements.append(Paragraph("• Current tier status and score", bullet_style))
    elements.append(Paragraph("• Recent 12 months emission logs", bullet_style))
    
    elements.append(Paragraph("4.3 Scenario Simulation Workflow", section_heading_style))
    elements.append(Paragraph("1. Navigate to 'Simulate Reduction'", bullet_style))
    elements.append(Paragraph("2. System loads latest log as baseline", bullet_style))
    elements.append(Paragraph("3. Enter reduction %: Electricity (10%), Fuel (15%), Transport (5%)", bullet_style))
    elements.append(Paragraph("4. System shows projected emissions and savings", bullet_style))
    elements.append(Paragraph("5. <b>Note:</b> Simulations are NOT saved", bullet_style))
    
    elements.append(Paragraph("4.4 Enterprise Dashboard", section_heading_style))
    elements.append(Paragraph("• List of all vendors with tier distribution", bullet_style))
    elements.append(Paragraph("• Total Scope-3 emissions (aggregated)", bullet_style))
    elements.append(Paragraph("• Recent submissions from all vendors", bullet_style))
    elements.append(Paragraph("• Vendors requiring audit (flagged)", bullet_style))
    
    elements.append(Paragraph("4.5 Admin Panel (Django Admin)", section_heading_style))
    elements.append(Paragraph("• Manage emission reference factors", bullet_style))
    elements.append(Paragraph("• Configure audit rules (thresholds, lookback)", bullet_style))
    elements.append(Paragraph("• User management", bullet_style))
    elements.append(Paragraph("• System-wide reporting", bullet_style))
    
    elements.append(Paragraph("4.6 Certificate Generation", section_heading_style))
    elements.append(Paragraph("<b>PDF includes:</b> Vendor details, period, emissions breakdown, tier, timestamp", body_style))
    
    elements.append(Spacer(1, 0.2*inch))
    elements.append(Paragraph("Transition:", section_heading_style))
    elements.append(Paragraph(
        '"You\'ve seen how users interact with the system. Finally, [Member 5] will discuss '
        'deployment, benefits, and future enhancements."',
        body_style
    ))
    
    elements.append(PageBreak())
    
    # ==================== MEMBER 5 ====================
    elements.append(Paragraph("👤 MEMBER 5: Deployment, Benefits & Future Roadmap", member_title_style))
    elements.append(Paragraph("Time: 3-4 minutes", body_style))
    elements.append(Spacer(1, 0.2*inch))
    
    elements.append(Paragraph("Opening:", section_heading_style))
    elements.append(Paragraph(
        '"Thank you, [Member 4]. To wrap up, I\'ll cover deployment, real-world benefits, and our vision."',
        body_style
    ))
    
    elements.append(Paragraph("5.1 Deployment Architecture", section_heading_style))
    
    elements.append(Paragraph("<b>Development:</b>", body_style))
    elements.append(Paragraph("python manage.py runserver → http://localhost:8000", code_style))
    
    elements.append(Paragraph("<b>Production Stack:</b>", body_style))
    elements.append(Paragraph("Internet → Nginx (SSL, static files) → Gunicorn → Django → MySQL", code_style))
    
    elements.append(Paragraph("<b>Key Considerations:</b>", body_style))
    elements.append(Paragraph("• Environment variables for secrets", bullet_style))
    elements.append(Paragraph("• DEBUG = False in production", bullet_style))
    elements.append(Paragraph("• Static file collection", bullet_style))
    elements.append(Paragraph("• Automated migrations", bullet_style))
    elements.append(Paragraph("• Security: CSRF, XSS, SQL injection protection", bullet_style))
    
    elements.append(Paragraph("5.2 Installation Process", section_heading_style))
    elements.append(Paragraph("<b>5-Minute Setup:</b>", body_style))
    elements.append(Paragraph("1. pip install django mysqlclient reportlab", code_style))
    elements.append(Paragraph("2. Configure database in settings.py", code_style))
    elements.append(Paragraph("3. python manage.py migrate", code_style))
    elements.append(Paragraph("4. python manage.py seed_emission_data", code_style))
    elements.append(Paragraph("5. python manage.py createsuperuser", code_style))
    elements.append(Paragraph("6. python manage.py runserver", code_style))
    
    elements.append(Paragraph("5.3 Real-World Benefits", section_heading_style))
    
    benefits_data = [
        ['Stakeholder', 'Benefits'],
        ['Enterprises', '• Centralized Scope-3 tracking\n• Automated validation\n• ESG compliance\n• Identify high-emitters'],
        ['Vendors', '• Simple submission process\n• Professional certificates\n• Green Tier recognition\n• Competitive advantage'],
        ['Auditors', '• Complete audit trail\n• Transparent logic\n• Variance detection\n• Traceable calculations']
    ]
    
    benefits_table = Table(benefits_data, colWidths=[1.5*inch, 5*inch])
    benefits_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E7D32')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#E8F5E9')])
    ]))
    
    elements.append(benefits_table)
    
    elements.append(Paragraph("5.4 Key Differentiators", section_heading_style))
    
    diff_data = [
        ['Feature', 'GreenLedger', 'Typical App'],
        ['Business Logic', 'Service layers', 'Mixed in views'],
        ['Calculations', 'Deterministic, auditable', 'Often hardcoded'],
        ['Audit Trail', 'Variance detection, scoring', 'None'],
        ['Compliance', 'ESG-ready, professional', 'Basic'],
        ['Intelligence', 'Rule-based, explainable', 'None or black-box AI']
    ]
    
    diff_table = Table(diff_data, colWidths=[2*inch, 2.25*inch, 2.25*inch])
    diff_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976D2')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#E3F2FD')])
    ]))
    
    elements.append(diff_table)
    
    elements.append(Paragraph("5.5 Future Enhancements (Phase 2)", section_heading_style))
    
    elements.append(Paragraph("<b>Short-Term (3-6 months):</b>", body_style))
    elements.append(Paragraph("• Email notifications for due submissions", bullet_style))
    elements.append(Paragraph("• Chart.js data visualization", bullet_style))
    elements.append(Paragraph("• CSV bulk upload for historical data", bullet_style))
    elements.append(Paragraph("• RESTful API for integrations", bullet_style))
    
    elements.append(Paragraph("<b>Medium-Term (6-12 months):</b>", body_style))
    elements.append(Paragraph("• Multi-region emission factors", bullet_style))
    elements.append(Paragraph("• Audit approval/rejection workflow", bullet_style))
    elements.append(Paragraph("• Industry benchmarking", bullet_style))
    elements.append(Paragraph("• Mobile apps (iOS/Android)", bullet_style))
    
    elements.append(Paragraph("<b>Technical Improvements:</b>", body_style))
    elements.append(Paragraph("• Redis caching for performance", bullet_style))
    elements.append(Paragraph("• Celery for background tasks", bullet_style))
    elements.append(Paragraph("• Comprehensive testing (unit, integration)", bullet_style))
    elements.append(Paragraph("• CI/CD pipeline", bullet_style))
    
    elements.append(Paragraph("5.6 Closing Statement", section_heading_style))
    elements.append(Paragraph(
        '"In conclusion, <b>GreenLedger</b> is a production-quality ESG compliance platform solving real problems:"',
        body_style
    ))
    
    elements.append(Paragraph("✅ Strong technical architecture with clean separation", bullet_style))
    elements.append(Paragraph("✅ Sophisticated business logic (3 intelligent engines)", bullet_style))
    elements.append(Paragraph("✅ Production-ready with deployment documentation", bullet_style))
    elements.append(Paragraph("✅ Real-world applicability for ESG compliance", bullet_style))
    elements.append(Paragraph("✅ Comprehensive documentation for maintenance", bullet_style))
    
    elements.append(Spacer(1, 0.3*inch))
    elements.append(Paragraph(
        '<b>"We\'re ready to answer any questions you may have. Thank you!"</b>',
        body_style
    ))
    
    elements.append(PageBreak())
    
    # ==================== Q&A SECTION ====================
    elements.append(Paragraph("📝 Q&A PREPARATION", member_title_style))
    elements.append(Spacer(1, 0.2*inch))
    
    qa_pairs = [
        ("Why MySQL over PostgreSQL?", 
         "Industry-standard for relational data, excellent performance, ACID compliance critical for ESG data. Django ORM makes switching trivial if needed."),
        
        ("How handle concurrent submissions?",
         "Django's ORM handles transactions atomically. MySQL row-level locking prevents race conditions. Can add Celery for scale."),
        
        ("What if emission factors change?",
         "Each EmissionLog stores the factor used at submission time, ensuring historical accuracy. New factors can be added without affecting past calculations."),
        
        ("Multiple emission factor sources?",
         "Yes, EmissionReference includes 'source' field documenting scientific sources. Can store multiple factors per category."),
        
        ("Variance threshold per vendor?",
         "Currently system-wide via AuditRule. Can easily extend to vendor-specific thresholds in Phase 2."),
        
        ("Data security measures?",
         "Django built-in protections (CSRF, XSS), role-based access control, database constraints, production uses HTTPS/SSL."),
        
        ("Can it scale to thousands?",
         "Yes — Django scales horizontally, MySQL handles millions of rows. Can add Redis caching and load balancing."),
        
        ("What testing done?",
         "Manual testing of all workflows. Future work includes automated unit and integration tests.")
    ]
    
    for i, (question, answer) in enumerate(qa_pairs, 1):
        elements.append(Paragraph(f"<b>Q{i}: {question}</b>", section_heading_style))
        elements.append(Paragraph(f"<b>A:</b> {answer}", body_style))
        elements.append(Spacer(1, 0.1*inch))
    
    elements.append(PageBreak())
    
    # ==================== PRESENTATION TIPS ====================
    elements.append(Paragraph("🎯 PRESENTATION TIPS", member_title_style))
    elements.append(Spacer(1, 0.2*inch))
    
    elements.append(Paragraph("General Guidelines:", section_heading_style))
    elements.append(Paragraph("1. Speak clearly and maintain eye contact", bullet_style))
    elements.append(Paragraph("2. Use slides/demos to illustrate points", bullet_style))
    elements.append(Paragraph("3. Stay within time limit (3-5 min per person)", bullet_style))
    elements.append(Paragraph("4. Practice transitions between speakers", bullet_style))
    elements.append(Paragraph("5. Be prepared for questions after your section", bullet_style))
    
    elements.append(Paragraph("Visual Aids to Prepare:", section_heading_style))
    elements.append(Paragraph("• Architecture diagram (from ARCHITECTURE.md)", bullet_style))
    elements.append(Paragraph("• Database schema diagram", bullet_style))
    elements.append(Paragraph("• Screenshot of vendor dashboard", bullet_style))
    elements.append(Paragraph("• Sample PDF certificate", bullet_style))
    elements.append(Paragraph("• Live demo (optional but impressive)", bullet_style))
    
    elements.append(Paragraph("Demo Checklist:", section_heading_style))
    elements.append(Paragraph("☐ Server running on localhost:8000", bullet_style))
    elements.append(Paragraph("☐ Sample vendor user logged in", bullet_style))
    elements.append(Paragraph("☐ Pre-loaded emission data visible", bullet_style))
    elements.append(Paragraph("☐ Certificate generation ready", bullet_style))
    elements.append(Paragraph("☐ Enterprise dashboard prepared", bullet_style))
    
    elements.append(Spacer(1, 0.3*inch))
    
    # ==================== TIMING ====================
    elements.append(Paragraph("⏱️ TOTAL PRESENTATION TIME: 15-20 MINUTES", member_title_style))
    elements.append(Spacer(1, 0.2*inch))
    
    timing_data = [
        ['Speaker', 'Time', 'Topic'],
        ['Member 1', '3-4 min', 'Introduction & Project Overview'],
        ['Member 2', '3-4 min', 'System Architecture & Technology'],
        ['Member 3', '4-5 min', 'Core Business Logic & Engines'],
        ['Member 4', '4-5 min', 'User Workflows & Demonstration'],
        ['Member 5', '3-4 min', 'Deployment, Benefits & Future'],
        ['Q&A', '5-10 min', 'Questions & Answers']
    ]
    
    timing_table = Table(timing_data, colWidths=[1.5*inch, 1.5*inch, 3.5*inch])
    timing_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E7D32')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#E8F5E9')])
    ]))
    
    elements.append(timing_table)
    
    elements.append(Spacer(1, 0.5*inch))
    elements.append(Paragraph("🌱 <b>Good luck with your presentation!</b>", title_style))
    
    # Build PDF
    doc.build(elements)
    print(f"PDF generated successfully: {filename}")
    print(f"Total pages: Professional presentation script for 5 team members")
    return filename

if __name__ == "__main__":
    create_presentation_pdf()
