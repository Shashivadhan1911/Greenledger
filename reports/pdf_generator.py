"""
PDF Report Generator
Generates professional compliance certificates and reports using ReportLab
"""
import os
from datetime import datetime
from decimal import Decimal
from django.conf import settings
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from vendors.models import Vendor
from emissions.models import EmissionLog
from .models import ComplianceReport


class PDFCertificateGenerator:
    """
    Generates professional Green Tier certificates
    """
    
    @staticmethod
    def generate_certificate(vendor, reporting_month, reporting_year, user=None):
        """
        Generate a Green Tier compliance certificate
        
        Args:
            vendor: Vendor instance
            reporting_month: int (1-12)
            reporting_year: int
            user: User who requested the certificate
        
        Returns:
            ComplianceReport instance with file path
        """
        # Create media directory if not exists
        media_root = settings.MEDIA_ROOT
        report_dir = os.path.join(media_root, 'reports', str(reporting_year), f"{reporting_month:02d}")
        os.makedirs(report_dir, exist_ok=True)
        
        # Generate filename
        filename = f"certificate_{vendor.registration_number}_{reporting_year}_{reporting_month:02d}.pdf"
        filepath = os.path.join(report_dir, filename)
        
        # Get emission data for the period
        try:
            emission_log = EmissionLog.objects.get(
                vendor=vendor,
                reporting_month=reporting_month,
                reporting_year=reporting_year
            )
            total_emissions = emission_log.total_emissions
        except EmissionLog.DoesNotExist:
            total_emissions = Decimal('0.000')
        
        # Create PDF
        pdf = canvas.Canvas(filepath, pagesize=A4)
        width, height = A4
        
        # Title
        pdf.setFont("Helvetica-Bold", 28)
        pdf.setFillColor(colors.HexColor('#1a5f7a'))
        pdf.drawCentredString(width/2, height - 100, "GREEN TIER CERTIFICATE")
        
        # Subtitle
        pdf.setFont("Helvetica", 14)
        pdf.setFillColor(colors.black)
        pdf.drawCentredString(width/2, height - 130, "ESG Compliance & Carbon Emission Reporting")
        
        # Border
        pdf.setStrokeColor(colors.HexColor('#1a5f7a'))
        pdf.setLineWidth(3)
        pdf.rect(50, 50, width-100, height-100, stroke=1, fill=0)
        
        # Certificate Body
        pdf.setFont("Helvetica", 12)
        y_position = height - 200
        
        pdf.drawString(100, y_position, "This is to certify that")
        
        # Company Name
        pdf.setFont("Helvetica-Bold", 18)
        pdf.setFillColor(colors.HexColor('#2d8f4d'))
        y_position -= 40
        pdf.drawCentredString(width/2, y_position, vendor.company_name.upper())
        
        # Registration Number
        pdf.setFont("Helvetica", 11)
        pdf.setFillColor(colors.black)
        y_position -= 25
        pdf.drawCentredString(width/2, y_position, f"Registration No: {vendor.registration_number}")
        
        # Compliance Statement
        y_position -= 40
        pdf.setFont("Helvetica", 12)
        pdf.drawString(100, y_position, "has successfully submitted Scope-3 emission data for the reporting period:")
        
        # Reporting Period
        pdf.setFont("Helvetica-Bold", 14)
        y_position -= 35
        month_name = datetime(reporting_year, reporting_month, 1).strftime('%B %Y')
        pdf.drawCentredString(width/2, y_position, month_name)
        
        # Emission Data
        y_position -= 50
        pdf.setFont("Helvetica", 11)
        pdf.drawString(100, y_position, f"Total CO₂e Emissions: {total_emissions:,.3f} kg")
        
        # Green Tier
        y_position -= 30
        tier_colors = {
            'GOLD': colors.HexColor('#FFD700'),
            'SILVER': colors.HexColor('#C0C0C0'),
            'BRONZE': colors.HexColor('#CD7F32'),
            'UNRATED': colors.gray,
        }
        
        pdf.setFont("Helvetica-Bold", 16)
        pdf.setFillColor(tier_colors.get(vendor.tier, colors.black))
        pdf.drawString(100, y_position, f"Green Tier Status: {vendor.get_tier_display()}")
        
        # Score
        pdf.setFont("Helvetica", 11)
        pdf.setFillColor(colors.black)
        y_position -= 25
        pdf.drawString(100, y_position, f"Compliance Score: {vendor.tier_score}/100")
        
        # Footer
        y_position = 150
        pdf.setFont("Helvetica-Oblique", 10)
        pdf.drawString(100, y_position, "This certificate is generated electronically and is valid without signature.")
        
        y_position -= 20
        pdf.drawString(100, y_position, f"Generated on: {datetime.now().strftime('%d %B %Y, %H:%M:%S')}")
        
        y_position -= 20
        pdf.setFont("Helvetica-Bold", 10)
        pdf.drawString(100, y_position, "GreenLedger ESG Compliance Platform")
        
        # Logo placeholder (you can add actual logo here)
        pdf.setFont("Helvetica-Bold", 24)
        pdf.setFillColor(colors.HexColor('#1a5f7a'))
        pdf.drawCentredString(width/2, 80, "🌱 GreenLedger")
        
        pdf.save()
        
        # Create database record
        relative_path = os.path.join('reports', str(reporting_year), f"{reporting_month:02d}", filename)
        
        report = ComplianceReport.objects.create(
            vendor=vendor,
            report_type='CERTIFICATE',
            reporting_period=month_name,
            file_path=relative_path,
            file_name=filename,
            total_emissions=total_emissions,
            tier_at_generation=vendor.tier,
            generated_by=user
        )
        
        return report


class PDFReportGenerator:
    """
    Generates detailed emission reports with tables and charts
    """
    
    @staticmethod
    def generate_monthly_report(vendor, reporting_month, reporting_year, user=None):
        """
        Generate detailed monthly emission report
        
        Args:
            vendor: Vendor instance
            reporting_month: int (1-12)
            reporting_year: int
            user: User who requested the report
        
        Returns:
            ComplianceReport instance
        """
        # Create media directory
        media_root = settings.MEDIA_ROOT
        report_dir = os.path.join(media_root, 'reports', str(reporting_year), f"{reporting_month:02d}")
        os.makedirs(report_dir, exist_ok=True)
        
        # Generate filename
        filename = f"report_{vendor.registration_number}_{reporting_year}_{reporting_month:02d}.pdf"
        filepath = os.path.join(report_dir, filename)
        
        # Get emission logs
        emission_logs = EmissionLog.objects.filter(
            vendor=vendor,
            reporting_month=reporting_month,
            reporting_year=reporting_year
        )
        
        # Create PDF document
        doc = SimpleDocTemplate(filepath, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a5f7a'),
            alignment=TA_CENTER,
            spaceAfter=30
        )
        
        # Title
        month_name = datetime(reporting_year, reporting_month, 1).strftime('%B %Y')
        title = Paragraph(f"Emission Report - {month_name}", title_style)
        story.append(title)
        
        # Vendor Info
        vendor_info = [
            ['Company:', vendor.company_name],
            ['Registration No:', vendor.registration_number],
            ['Industry:', vendor.industry],
            ['Green Tier:', f"{vendor.get_tier_display()} ({vendor.tier_score}/100)"],
        ]
        
        vendor_table = Table(vendor_info, colWidths=[2*inch, 4*inch])
        vendor_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8f4f8')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ]))
        
        story.append(vendor_table)
        story.append(Spacer(1, 20))
        
        # Emission Data Table
        if emission_logs.exists():
            story.append(Paragraph("Emission Data", styles['Heading2']))
            story.append(Spacer(1, 10))
            
            emission_data = [['Category', 'Usage', 'Emissions (kg CO₂e)']]
            
            for log in emission_logs:
                emission_data.append(['Electricity', f"{log.electricity_usage} kWh", f"{log.electricity_emissions:,.3f}"])
                emission_data.append(['Fuel', f"{log.fuel_usage} liters", f"{log.fuel_emissions:,.3f}"])
                emission_data.append(['Transport', f"{log.transport_distance} km", f"{log.transport_emissions:,.3f}"])
                emission_data.append(['TOTAL', '', f"{log.total_emissions:,.3f}"])
            
            emission_table = Table(emission_data, colWidths=[2*inch, 2*inch, 2*inch])
            emission_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5f7a')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#e8f4f8')),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            
            story.append(emission_table)
        else:
            story.append(Paragraph("No emission data available for this period.", styles['Normal']))
        
        story.append(Spacer(1, 30))
        
        # Footer
        footer_text = f"Generated on {datetime.now().strftime('%d %B %Y, %H:%M:%S')} | GreenLedger ESG Platform"
        footer = Paragraph(footer_text, styles['Normal'])
        story.append(footer)
        
        # Build PDF
        doc.build(story)
        
        # Create database record
        relative_path = os.path.join('reports', str(reporting_year), f"{reporting_month:02d}", filename)
        total_emissions = sum(log.total_emissions for log in emission_logs)
        
        report = ComplianceReport.objects.create(
            vendor=vendor,
            report_type='MONTHLY',
            reporting_period=month_name,
            file_path=relative_path,
            file_name=filename,
            total_emissions=total_emissions,
            tier_at_generation=vendor.tier,
            generated_by=user
        )
        
        return report
