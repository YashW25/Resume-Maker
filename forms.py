from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Optional

class ResumeForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired(), Email()])
    phone = StringField("Phone", validators=[DataRequired()])
    linkedin = StringField("LinkedIn", validators=[Optional()])
    github = StringField("GitHub", validators=[Optional()])
    profile = TextAreaField("Profile Summary", validators=[Optional()])
    education = TextAreaField("Education", validators=[Optional()])
    skills = TextAreaField("Skills", validators=[Optional()])
    projects = TextAreaField("Projects", validators=[Optional()])
    experience = TextAreaField("Experience", validators=[Optional()])
    achievements = TextAreaField("Achievements", validators=[Optional()])
    languages = TextAreaField("Languages", validators=[Optional()])
    submit = SubmitField("Preview Resume")