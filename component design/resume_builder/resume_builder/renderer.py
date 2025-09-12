import os
from jinja2 import Environment, FileSystemLoader
from xhtml2pdf import pisa 

def render_to_pdf(resume_data, template_name='template.html', output_filename='resume.pdf'):
    """
    Renders the given resume data into a PDF file using an HTML template and xhtml2pdf.
    """
    print(f"\n[INFO] Rendering final resume to {output_filename} using xhtml2pdf...")
    try:
        # Set up Jinja2 environment to load templates from the current directory
        env = Environment(loader=FileSystemLoader('.'))
        template = env.get_template(template_name)
        
        # --- THIS IS THE FIX ---
        # We wrap the resume_data dictionary in another dictionary with the key 'resume_data'.
        # This makes the data structure match what the HTML template expects.
        html_content = template.render(resume_data=resume_data)
        
        # Use xhtml2pdf to convert the rendered HTML to a PDF
        with open(output_filename, "w+b") as result_file:
            pisa_status = pisa.CreatePDF(
                src=html_content,    # The HTML content
                dest=result_file     # The file handle to write to
            )

        if pisa_status.err:
            print(f"ERROR: Could not convert to PDF. Error code: {pisa_status.err}")
        else:
            print(f"[SUCCESS] Resume saved as {os.path.abspath(output_filename)}")

    except Exception as e:
        print(f"An error occurred during PDF rendering: {e}")