import os
from jinja2 import Environment, FileSystemLoader
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.pdfgen import canvas
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    REPORTLAB_AVAILABLE = True
except ImportError:
    try:
        from xhtml2pdf import pisa 
        XHTML2PDF_AVAILABLE = True
    except ImportError:
        REPORTLAB_AVAILABLE = False
        XHTML2PDF_AVAILABLE = False

def render_to_pdf(resume_data, template_name='vanguard.html', output_filename='resume.pdf'):
    """
    Renders the given resume data into a PDF file using ReportLab (Windows-friendly)
    """
    print(f"\n[INFO] Rendering resume to PDF...")
    try:
        # Try ReportLab first (reliable on Windows)
        if REPORTLAB_AVAILABLE:
            try:
                pdf_path = os.path.abspath(output_filename)
                return create_pdf_with_reportlab(resume_data, pdf_path)
            except Exception as e:
                print(f"ReportLab failed: {e}, trying HTML fallback...")
        
        # Try xhtml2pdf as fallback
        if XHTML2PDF_AVAILABLE:
            try:
                # Set up Jinja2 environment to load templates from the current directory
                template_dir = os.path.dirname(os.path.abspath(__file__))
                env = Environment(loader=FileSystemLoader(template_dir))
                template = env.get_template(template_name)
                
                # Render the HTML content
                html_content = template.render(resume_data=resume_data)
                
                pdf_path = os.path.abspath(output_filename)
                with open(pdf_path, "w+b") as result_file:
                    pisa_status = pisa.CreatePDF(
                        src=html_content,
                        dest=result_file
                    )
                if not pisa_status.err:
                    print(f"[SUCCESS] PDF resume saved as {pdf_path}")
                    return html_content, pdf_path
                else:
                    print(f"xhtml2pdf error: {pisa_status.err}")
            except Exception as e:
                print(f"xhtml2pdf failed: {e}")
        
        # Final fallback to HTML
        html_content = render_to_html(resume_data, template_name)
        html_filename = output_filename.replace('.pdf', '.html')
        html_path = os.path.abspath(html_filename)
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"[WARNING] PDF generation failed, saved as HTML: {html_path}")
        return html_content, html_path

    except Exception as e:
        print(f"An error occurred during rendering: {e}")
        return None, None

def create_pdf_with_reportlab(resume_data, pdf_path):
    """
    Create a professional PDF resume using ReportLab
    """
    print("[INFO] Creating PDF with ReportLab...")
    
    # Create the PDF document
    doc = SimpleDocTemplate(pdf_path, pagesize=A4, 
                          rightMargin=72, leftMargin=72, 
                          topMargin=72, bottomMargin=18)
    
    # Container for the 'Flowable' objects
    story = []
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=1,  # Center alignment
        textColor=colors.black
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=12,
        spaceBefore=12,
        textColor=colors.black,
        borderWidth=1,
        borderColor=colors.grey,
        backColor=colors.lightgrey,
        borderPadding=5
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=6
    )
    
    # Add content
    # Header
    story.append(Paragraph(resume_data.get('name', 'Professional Resume'), title_style))
    story.append(Paragraph(resume_data.get('job_title', 'Software Engineer'), styles['Heading3']))
    
    contact_info = f"{resume_data.get('email', '')} | {resume_data.get('phone', '')}"
    story.append(Paragraph(contact_info, normal_style))
    story.append(Spacer(1, 20))
    
    # Professional Summary
    story.append(Paragraph("PROFESSIONAL SUMMARY", heading_style))
    story.append(Paragraph(resume_data.get('professional_summary', ''), normal_style))
    story.append(Spacer(1, 12))
    
    # Technical Skills
    story.append(Paragraph("TECHNICAL SKILLS", heading_style))
    skills_text = resume_data.get('key_skills_string', '')
    if not skills_text and 'key_skills' in resume_data:
        skills_text = ', '.join(resume_data['key_skills'])
    story.append(Paragraph(skills_text, normal_style))
    story.append(Spacer(1, 12))
    
    # Work Experience
    if resume_data.get('work_experience'):
        story.append(Paragraph("WORK EXPERIENCE", heading_style))
        for job in resume_data['work_experience']:
            job_title = f"<b>{job.get('title', '')}</b> - {job.get('company', '')}"
            story.append(Paragraph(job_title, normal_style))
            story.append(Paragraph(job.get('dates', ''), normal_style))
            
            for point in job.get('description_points', []):
                story.append(Paragraph(f"• {point}", normal_style))
            story.append(Spacer(1, 8))
    
    # Projects
    if resume_data.get('projects'):
        story.append(Paragraph("PROJECTS", heading_style))
        for project in resume_data['projects']:
            project_name = f"<b>{project.get('name', '')}</b>"
            if project.get('technologies'):
                project_name += f" - Technologies: {', '.join(project['technologies'])}"
            story.append(Paragraph(project_name, normal_style))
            
            for point in project.get('bullet_points', []):
                story.append(Paragraph(f"• {point}", normal_style))
            story.append(Spacer(1, 8))
    
    # Education
    if resume_data.get('education'):
        story.append(Paragraph("EDUCATION", heading_style))
        for edu in resume_data['education']:
            edu_text = f"<b>{edu.get('degree', '')}</b> - {edu.get('institution', '')} ({edu.get('graduation_year', '')})"
            story.append(Paragraph(edu_text, normal_style))
            if edu.get('gpa'):
                story.append(Paragraph(f"GPA: {edu['gpa']}", normal_style))
            story.append(Spacer(1, 8))
    
    # Achievements
    if resume_data.get('achievements'):
        story.append(Paragraph("ACHIEVEMENTS", heading_style))
        for achievement in resume_data['achievements']:
            story.append(Paragraph(f"• {achievement}", normal_style))
    
    # Build PDF
    doc.build(story)
    
    # Generate HTML content for preview
    html_content = render_to_html(resume_data)
    
    print(f"[SUCCESS] PDF resume saved as {pdf_path}")
    return html_content, pdf_path

def render_to_html(resume_data, template_name='vanguard.html'):
    """
    Renders the given resume data into HTML content only
    """
    try:
        template_dir = os.path.dirname(os.path.abspath(__file__))
        env = Environment(loader=FileSystemLoader(template_dir))
        template = env.get_template(template_name)
        
        html_content = template.render(resume_data=resume_data)
        return html_content
    except Exception as e:
        print(f"Error rendering HTML: {e}")
        return None