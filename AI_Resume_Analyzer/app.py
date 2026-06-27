from flask import Flask, render_template, request
import os
import pdfplumber

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# ---------- PDF TEXT EXTRACTION ----------
def extract_text(file_path):
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            if page.extract_text():
                text += page.extract_text()
    return text


# ---------- AI ANALYZER ----------
def analyze_resume(text):

    skills_db = [
        "Python", "Java", "C", "C++", "HTML", "CSS",
        "JavaScript", "Flask", "Django", "SQL",
        "MySQL", "Git", "GitHub", "React"
    ]

    found_skills = []

    for skill in skills_db:
        if skill.lower() in text.lower():
            found_skills.append(skill)

    required_skills = ["Python", "HTML", "CSS", "Git"]

    missing_skills = []
    for skill in required_skills:
        if skill not in found_skills:
            missing_skills.append(skill)

    score = len(found_skills) * 15
    if score > 100:
        score = 100

    suggestions = []

    if len(found_skills) == 0:
        suggestions.append("Add technical skills section")

    if missing_skills:
        suggestions.append("Add missing important skills")

    if "project" not in text.lower():
        suggestions.append("Add project details")

    if "internship" not in text.lower():
        suggestions.append("Add internship experience")

    return {
        "score": score,
        "found_skills": found_skills,
        "missing_skills": missing_skills,
        "suggestions": suggestions
    }


# ---------- ROUTES ----------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():

    file = request.files["resume"]

    if file.filename == "":
        return "No file selected"

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(filepath)

    text = extract_text(filepath)
    analysis = analyze_resume(text)

    return render_template(
        "result.html",
        score=analysis["score"],
        skills=analysis["found_skills"],
        missing=analysis["missing_skills"],
        suggestions=analysis["suggestions"],
        resume_text=text
    )


if __name__ == "__main__":
    app.run(debug=True)