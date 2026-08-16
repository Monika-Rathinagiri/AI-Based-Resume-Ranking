from flask import Flask, render_template, request, redirect, session, jsonify
from database import get_connection
from ats import analyze_resume
from datetime import date
import os
import re
import fitz
from docx import Document
from flask import send_file

app = Flask(__name__)
app.secret_key = "secret"

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# 🔹 Extract text from resume
def extract_text(file_path):
    text = ""

    if file_path.endswith(".pdf"):
        doc = fitz.open(file_path)
        for page in doc:
            text += page.get_text()

    elif file_path.endswith(".docx"):
        doc = Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"

    return text


# 🔹 Make the logged-in username available to EVERY template
# (used to render the profile circle in the top right corner)
@app.context_processor
def inject_user():
    return dict(current_username=session.get("username"))


@app.route("/", methods=["GET", "POST"])
def login():

    error = ""

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if not username or not password:
            error = "Username and Password are required"

        elif not username.isalpha():
            error = "Username must contain only letters"

        elif not re.match(r'^(?=.*[A-Z])(?=.*\d)(?=.*[@#$%^&+=]).{8,}$', password):
            error = "Password must contain 1 capital letter, 1 number, 1 special character and be 8 characters long"

        else:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("SELECT * FROM users WHERE username=%s AND password=%s",
                        (username, password))
            user = cur.fetchone()

            if user:
                session["user_id"] = user[0]
                session["username"] = user[1]
                session["role"] = user[3]

                if user[3] == "recruiter":
                    return redirect("/recruiter")
                else:
                    return redirect("/jobseeker")
            else:
                error = "Invalid username or password"

    return render_template("login.html", error=error)


@app.route("/register", methods=["GET", "POST"])
def register():

    error = ""

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]
        role = request.form["role"]

        if not username or not password:
            error = "All fields are required"

        elif not username.isalpha():
            error = "Username must contain only letters"

        elif not re.match(r'^(?=.*[A-Z])(?=.*\d)(?=.*[@#$%^&+=]).{8,}$', password):
            error = "Password must contain 1 capital letter, 1 number, 1 special character and be 8 characters long"

        else:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("INSERT INTO users(username,password,role) VALUES(%s,%s,%s)",
                        (username, password, role))

            conn.commit()

            return redirect("/")

    return render_template("register.html", error=error)


# 🔹 NEW: Change password (called via fetch/AJAX from the profile dropdown)
@app.route("/change_password", methods=["POST"])
def change_password():

    if "user_id" not in session:
        return jsonify({"success": False, "message": "Please login again."})

    data = request.get_json(silent=True) or {}

    current_password = data.get("current_password", "").strip()
    new_password = data.get("new_password", "").strip()

    if not current_password or not new_password:
        return jsonify({"success": False, "message": "Both fields are required."})

    if not re.match(r'^(?=.*[A-Z])(?=.*\d)(?=.*[@#$%^&+=]).{8,}$', new_password):
        return jsonify({
            "success": False,
            "message": "New password must contain 1 capital letter, 1 number, "
                       "1 special character and be at least 8 characters long."
        })

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT password FROM users WHERE id=%s", (session["user_id"],))
    row = cur.fetchone()

    if not row or row[0] != current_password:
        return jsonify({"success": False, "message": "Current password is incorrect."})

    if current_password == new_password:
        return jsonify({"success": False, "message": "New password must be different from the current password."})

    cur.execute("UPDATE users SET password=%s WHERE id=%s",
                (new_password, session["user_id"]))
    conn.commit()

    return jsonify({"success": True, "message": "Password changed successfully."})


@app.route("/recruiter")
def recruiter():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT jobs.id,
           jobs.title,
           jobs.company,
           COUNT(applications.id) AS total_applications,
           jobs.deadline
    FROM jobs
    LEFT JOIN applications
    ON jobs.id = applications.job_id
    WHERE jobs.recruiter_id = %s
    GROUP BY jobs.id, jobs.title, jobs.company, jobs.deadline
    """, (session["user_id"],))

    jobs = cur.fetchall()

    return render_template(
        "recruiter_dashboard.html",
        jobs=jobs
    )

@app.route("/post_job", methods=["GET", "POST"])
def post_job():

    if request.method == "POST":
        company = request.form['company']
        title = request.form['title']
        description = request.form['description']
        deadline = request.form['deadline']   # comes from <input type="date">

        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
    """
    INSERT INTO jobs(title,description,recruiter_id,company,deadline)
    VALUES(%s,%s,%s,%s,%s)
    """,
    (
        title,
        description,
        session["user_id"],
        company,
        deadline
    )
)

        conn.commit()

        return redirect("/recruiter")

    return render_template("post_job.html")


@app.route("/jobseeker")
def jobseeker():

    conn = get_connection()
    cur = conn.cursor()

    # 🔹 Get all jobs (jobs.deadline is now the last column -> job[5])
    cur.execute("SELECT * FROM jobs")
    jobs = cur.fetchall()

    # 🔹 Get applied jobs with application id
    cur.execute("""
    SELECT id, job_id FROM applications 
    WHERE user_id = %s
    """, (session["user_id"],))

    applied_data = cur.fetchall()

    # Convert to dictionary → {job_id: application_id}
    applied_dict = {row[1]: row[0] for row in applied_data}

    return render_template("jobseeker_dashboard.html",
                           jobs=jobs,
                           applied_dict=applied_dict,
                           today=date.today())
@app.route("/my_applications")
def my_applications():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT applications.id, jobs.title, applications.score
    FROM applications
    JOIN jobs ON applications.job_id = jobs.id
    WHERE applications.user_id = %s
    """, (session["user_id"],))

    apps = cur.fetchall()

    return render_template("my_applications.html", apps=apps)


@app.route("/view_score/<app_id>")
def view_score(app_id):

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT applications.resume_path, jobs.description
    FROM applications
    JOIN jobs ON applications.job_id = jobs.id
    WHERE applications.id=%s
    """,(app_id,))

    data = cur.fetchone()

    resume_text = extract_text(data[0])
    job_desc = data[1]

    result = analyze_resume(resume_text, job_desc)

    return render_template("my_score.html", result=result)
@app.route("/apply/<job_id>", methods=["GET","POST"])
def apply(job_id):

    if request.method == "POST":

        file = request.files["resume"]
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(filepath)

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT description FROM jobs WHERE id=%s",(job_id,))
        job_desc = cur.fetchone()[0]

        resume_text = extract_text(filepath)

        result = analyze_resume(resume_text, job_desc)

        cur.execute("""
        INSERT INTO applications(
        job_id,user_id,resume_path,score,
        skills,experience,education,projects
        )
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s)
        """,(
            job_id,session["user_id"],filepath,
            result["overall"],
            result["skills"],
            result["experience"],
            result["education"],
            result["projects"]
        ))

        conn.commit()

        return render_template("my_score.html", result=result)

    return render_template("apply_job.html")


# 🔹 NEW: Update resume for a job the user already applied to,
# only allowed while the job's deadline has not passed yet.
@app.route("/update_resume/<job_id>", methods=["GET", "POST"])
def update_resume(job_id):

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT deadline, description, title FROM jobs WHERE id=%s", (job_id,))
    job_row = cur.fetchone()

    if not job_row:
        return redirect("/jobseeker")

    deadline = job_row[0]
    job_desc = job_row[1]
    job_title = job_row[2]

    deadline_passed = bool(deadline) and date.today() > deadline

    # 🔒 Deadline already over -> block update and show message
    if deadline_passed:
        return render_template(
            "update_resume.html",
            deadline_passed=True,
            job_title=job_title,
            deadline=deadline
        )

    cur.execute("""
    SELECT id FROM applications
    WHERE job_id=%s AND user_id=%s
    """, (job_id, session["user_id"]))

    app_row = cur.fetchone()

    if not app_row:
        # User never applied to this job -> nothing to update
        return redirect("/jobseeker")

    app_id = app_row[0]

    if request.method == "POST":

        file = request.files["resume"]
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(filepath)

        resume_text = extract_text(filepath)
        result = analyze_resume(resume_text, job_desc)

        cur.execute("""
        UPDATE applications
        SET resume_path=%s, score=%s, skills=%s, experience=%s, education=%s, projects=%s
        WHERE id=%s
        """, (
            filepath,
            result["overall"],
            result["skills"],
            result["experience"],
            result["education"],
            result["projects"],
            app_id
        ))

        conn.commit()

        return render_template("my_score.html", result=result)

    return render_template(
        "update_resume.html",
        deadline_passed=False,
        job_title=job_title,
        deadline=deadline
    )


@app.route("/job_details/<int:job_id>")
def job_details(job_id):

    conn = get_connection()
    c = conn.cursor()

    c.execute(
        "SELECT title, description, company, deadline FROM jobs WHERE id=%s",
        (job_id,)
    )

    job = c.fetchone()

    conn.close()

    return render_template(
        "job_details.html",
        job=job
    )
@app.route("/view_resume/<int:app_id>")
def view_resume(app_id):

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT resume_path FROM applications WHERE id=%s",
        (app_id,)
    )

    path = cur.fetchone()[0]

    return send_file(path)
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")
@app.route("/results/<job_id>")
def results(job_id):

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT users.username,
           applications.score,
           applications.skills,
           applications.experience,
           applications.education,
           applications.projects,
           applications.id
    FROM applications
    JOIN users ON applications.user_id = users.id
    WHERE job_id=%s
    ORDER BY score DESC
    """,(job_id,))

    results = cur.fetchall()

    return render_template("results.html", results=results)


if __name__ == "__main__":
    app.run(debug=True)
