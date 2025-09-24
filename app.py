import os
from flask import Flask, render_template, request, session, redirect, url_for, send_file, flash
from weasyprint import HTML
from forms import ResumeForm

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "devsecretkey")

# Configure upload folder and allowed extensions
app.config['PDF_OUTPUT_PATH'] = "output/resume.pdf"
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Available HTML resume templates for PDF styles
PDF_TEMPLATES = [
    ("resume_template1.html", "Premium Grid"),
    ("resume_template2.html", "Classic"),
    ("resume_template3.html", "Modern")
]

@app.route("/", methods=["GET", "POST"])
def form():
    form = ResumeForm()
    if form.validate_on_submit():
        # Store form data in session
        session["resume_data"] = {
            field: getattr(form, field).data 
            for field in form._fields 
            if field not in ['submit', 'csrf_token']
        }
        flash("Resume data saved successfully! You can now preview and generate your PDF.", "success")
        return redirect(url_for("preview"))
    
    # Pre-fill form with session data if available
    if request.method == "GET" and session.get("resume_data"):
        for field, value in session["resume_data"].items():
            if hasattr(form, field):
                getattr(form, field).data = value
    
    return render_template("form.html", form=form)

@app.route("/preview")
def preview():
    user_data = session.get("resume_data")
    if not user_data:
        flash("No resume data found. Please fill out the resume form first.", "warning")
        return redirect(url_for("form"))
    
    return render_template("preview.html", data=user_data, templates=PDF_TEMPLATES)

@app.route("/preview_resume")
def preview_resume():
    template_name = request.args.get("template", PDF_TEMPLATES[0][0])
    user_data = session.get("resume_data")
    
    if not user_data:
        flash("No data to preview. Please fill out the form first.", "warning")
        return redirect(url_for("form"))
    
    # Validate template
    valid_templates = [tpl[0] for tpl in PDF_TEMPLATES]
    if template_name not in valid_templates:
        flash("Invalid template selected. Using default template.", "error")
        template_name = PDF_TEMPLATES[0][0]
    
    template_path = f"resumes/{template_name}"
    return render_template(template_path, data=user_data)

@app.route("/generate_pdf", methods=["POST"])
def generate_pdf():
    try:
        template_name = request.form.get("template", PDF_TEMPLATES[0][0])
        user_data = session.get("resume_data")
        
        if not user_data:
            flash("Session expired. Please submit the form again.", "error")
            return redirect(url_for("form"))
        
        # Validate template
        valid_templates = [tpl[0] for tpl in PDF_TEMPLATES]
        if template_name not in valid_templates:
            flash("Invalid template selected.", "error")
            return redirect(url_for("preview"))
        
        template_path = f"resumes/{template_name}"
        html_out = render_template(template_path, data=user_data)
        
        # Ensure output directory exists
        os.makedirs(os.path.dirname(app.config['PDF_OUTPUT_PATH']), exist_ok=True)
        
        # Generate PDF
        HTML(string=html_out).write_pdf(app.config['PDF_OUTPUT_PATH'])
        
        flash("PDF generated successfully!", "success")
        return send_file(
            app.config['PDF_OUTPUT_PATH'], 
            as_attachment=True, 
            download_name="resume.pdf",
            mimetype='application/pdf'
        )
        
    except Exception as e:
        flash(f"Error generating PDF: {str(e)}", "error")
        return redirect(url_for("preview"))

@app.route("/clear_session")
def clear_session():
    """Clear session data"""
    session.pop("resume_data", None)
    flash("Session data cleared. You can start a new resume.", "info")
    return redirect(url_for("form"))

@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

# Health check endpoint
@app.route("/health")
def health_check():
    return {"status": "healthy", "message": "Resume Builder API is running"}

if __name__ == "__main__":
    # Create output directory if it doesn't exist
    os.makedirs(os.path.dirname(app.config['PDF_OUTPUT_PATH']), exist_ok=True)
    
    # Run the application
    app.run(
        host=os.environ.get("HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", 5000)),
        debug=os.environ.get("DEBUG", "False").lower() == "true"
    )