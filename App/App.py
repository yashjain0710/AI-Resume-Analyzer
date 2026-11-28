# Developed by Yash    Made with Streamlit


###### Packages Used ######
import base64
import datetime
import io
import os
import platform
import random
import re
import secrets
import socket
import sqlite3
import time

import geocoder
import nltk
import pandas as pd
import plotly.express as px
import pymysql
import streamlit as st
from geopy.geocoders import Nominatim
from PIL import Image

try:
    from pdfminer3.converter import TextConverter
    from pdfminer3.layout import LAParams
    from pdfminer3.pdfinterp import PDFPageInterpreter, PDFResourceManager
    from pdfminer3.pdfpage import PDFPage
except ImportError:
    from pdfminer.converter import TextConverter
    from pdfminer.layout import LAParams
    from pdfminer.pdfinterp import PDFPageInterpreter, PDFResourceManager
    from pdfminer.pdfpage import PDFPage

try:
    from pyresparser import ResumeParser
except Exception:
    ResumeParser = None

try:
    from streamlit_tags import st_tags
except Exception:
    st_tags = None

# pre stored data for prediction purposes
from Courses import (
    android_course,
    ds_course,
    interview_videos,
    ios_course,
    resume_videos,
    uiux_course,
    web_course,
)

@st.cache_resource(show_spinner=False)
def _ensure_nltk_stopwords():
    try:
        nltk.data.find("corpora/stopwords")
    except LookupError:
        try:
            nltk.download("stopwords", quiet=True)
        except Exception:
            pass


_ensure_nltk_stopwords()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "Logo", "RESUM.png")
ICON_PATH = os.path.join(BASE_DIR, "Logo", "recommend.png")
UPLOAD_DIR = os.path.join(BASE_DIR, "Uploaded_Resumes")
SQLITE_DB_PATH = os.path.join(BASE_DIR, "resume_analyzer.db")

os.makedirs(UPLOAD_DIR, exist_ok=True)


###### Preprocessing functions ######


def get_csv_download_link(df, filename, text):
    """Generate an HTML download link for a DataFrame exported as CSV."""
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    return f'<a href="data:file/csv;base64,{b64}" download="{filename}">{text}</a>'


def pdf_reader(file):
    """Extract plain text from a PDF file using pdfminer."""
    resource_manager = PDFResourceManager()
    fake_file_handle = io.StringIO()
    converter = TextConverter(resource_manager, fake_file_handle, laparams=LAParams())
    page_interpreter = PDFPageInterpreter(resource_manager, converter)
    with open(file, "rb") as fh:
        for page in PDFPage.get_pages(fh, caching=True, check_extractable=True):
            page_interpreter.process_page(page)
        text = fake_file_handle.getvalue()

    converter.close()
    fake_file_handle.close()
    return text


def get_pdf_page_count(file_path):
    """Return the number of pages in a PDF file."""
    with open(file_path, "rb") as fh:
        return sum(1 for _ in PDFPage.get_pages(fh, caching=True, check_extractable=True))


COMMON_SKILLS = [
    "python", "java", "c", "c++", "c#", "javascript", "typescript", "html", "css",
    "sql", "mysql", "postgresql", "mongodb", "sqlite", "git", "github", "docker",
    "kubernetes", "aws", "azure", "gcp", "linux", "pandas", "numpy", "scikit-learn",
    "tensorflow", "keras", "pytorch", "machine learning", "deep learning", "nlp",
    "data analysis", "data analytics", "data visualization", "tableau", "power bi",
    "flask", "django", "fastapi", "streamlit", "react", "react js", "angular",
    "angular js", "node js", "express", "php", "laravel", "magento", "wordpress",
    "asp.net", "android", "android development", "flutter", "kotlin", "xml", "kivy",
    "ios", "ios development", "swift", "cocoa", "cocoa touch", "xcode", "objective-c",
    "ux", "ui", "adobe xd", "figma", "zeplin", "balsamiq", "prototyping",
    "wireframes", "wireframe", "storyframes", "adobe photoshop", "photoshop",
    "editing", "adobe illustrator", "illustrator", "adobe after effects",
    "after effects", "adobe premier pro", "premier pro", "adobe indesign",
    "indesign", "user research", "user experience", "english", "communication",
    "writing", "microsoft office", "leadership", "customer management",
    "social media", "excel", "r", "selenium", "rest api",
]

DEGREE_PATTERNS = [
    r"\bB\.?\s?Tech\b",
    r"\bM\.?\s?Tech\b",
    r"\bB\.?\s?E\.?\b",
    r"\bM\.?\s?E\.?\b",
    r"\bB\.?\s?Sc\.?\b",
    r"\bM\.?\s?Sc\.?\b",
    r"\bB\.?\s?C\.?\s?A\.?\b",
    r"\bM\.?\s?C\.?\s?A\.?\b",
    r"\bM\.?\s?B\.?\s?A\.?\b",
    r"\bPh\.?\s?D\.?\b",
    r"\bBachelor(?:'s)?(?:\s+of\s+[A-Za-z &]+)?",
    r"\bMaster(?:'s)?(?:\s+of\s+[A-Za-z &]+)?",
]


def parse_resume_fallback(file_path, resume_text):
    """Extract basic resume details when pyresparser is unavailable."""
    lines = [line.strip() for line in resume_text.splitlines() if line.strip()]
    email_match = re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", resume_text)
    phone_match = re.search(r"(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{3,5}\)?[\s-]?)?\d{3,5}[\s-]?\d{4,5}", resume_text)

    name = "Candidate"
    for line in lines[:5]:
        if "@" in line or any(ch.isdigit() for ch in line) or len(line.split()) > 5:
            continue
        if re.match(r"^[A-Za-z][A-Za-z .'-]{1,45}$", line):
            name = line
            break

    lowered = resume_text.lower()
    extracted_skills = []
    for skill in COMMON_SKILLS:
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, lowered):
            extracted_skills.append(skill.title() if len(skill) > 3 else skill.upper())

    degrees = []
    for pat in DEGREE_PATTERNS:
        for match in re.findall(pat, resume_text, flags=re.IGNORECASE):
            cleaned = " ".join(match.split())
            if cleaned not in degrees:
                degrees.append(cleaned)

    try:
        no_of_pages = get_pdf_page_count(file_path)
    except Exception:
        no_of_pages = 1

    return {
        "name": name,
        "email": email_match.group(0) if email_match else "Not Found",
        "mobile_number": phone_match.group(0).strip() if phone_match else "Not Found",
        "skills": extracted_skills,
        "degree": degrees if degrees else None,
        "no_of_pages": no_of_pages,
    }


def extract_resume_data(file_path, fallback_name=""):
    """Parse resume with pyresparser if available, else use built-in PDF parser."""
    resume_text = pdf_reader(file_path)
    resume_data = None
    if ResumeParser is not None:
        try:
            resume_data = ResumeParser(file_path).get_extracted_data()
        except Exception:
            resume_data = None

    if not resume_data:
        resume_data = parse_resume_fallback(file_path, resume_text)

    if not resume_data.get("name") and fallback_name:
        resume_data["name"] = fallback_name
    resume_data.setdefault("email", "Not Found")
    resume_data.setdefault("mobile_number", "Not Found")
    resume_data.setdefault("skills", [])
    resume_data.setdefault("no_of_pages", 1)
    return resume_data, resume_text


def show_tags(label, text, value, key):
    """Display interactive skill tags with a native fallback if st_tags fails."""
    if st_tags is not None:
        try:
            return st_tags(label=label, text=text, value=value, key=key)
        except Exception:
            pass
    st.markdown(label)
    return st.multiselect(text, options=list(dict.fromkeys(value)), default=value, key=f"fallback_{key}")


def show_pdf(file_path):
    """Embed uploaded PDF preview in the page."""
    with open(file_path, "rb") as f:
        raw_bytes = f.read()
    base64_pdf = base64.b64encode(raw_bytes).decode("utf-8")
    pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="700" height="1000" type="application/pdf"></iframe>'
    st.markdown(pdf_display, unsafe_allow_html=True)


def course_recommender(course_list):
    """Display randomized course and certification recommendations."""
    st.subheader("**Courses & Certificates Recommendations 👨‍🎓**")
    rec_course = []
    no_of_reco = st.slider("Choose Number of Course Recommendations:", 1, 10, 5)
    shuffled = list(course_list)
    random.shuffle(shuffled)
    for idx, (c_name, c_link) in enumerate(shuffled[:no_of_reco], start=1):
        st.markdown(f"({idx}) [{c_name}]({c_link})")
        rec_course.append(c_name)
    return rec_course


###### Database Stuffs ######


def init_db_connection():
    """Connect to MySQL if configured/running, otherwise fall back to local SQLite."""
    mysql_host = os.getenv("MYSQL_HOST", "localhost")
    mysql_user = os.getenv("MYSQL_USER", "root")
    mysql_password = os.getenv("MYSQL_PASSWORD", "root@MySQL4admin")
    mysql_db = os.getenv("MYSQL_DB", "cv")

    try:
        conn = pymysql.connect(
            host=mysql_host,
            user=mysql_user,
            password=mysql_password,
            connect_timeout=2,
        )
        cur = conn.cursor()
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{mysql_db}`;")
        conn.select_db(mysql_db)
        return conn, "mysql"
    except Exception:
        conn = sqlite3.connect(SQLITE_DB_PATH, check_same_thread=False)
        return conn, "sqlite"


connection, DB_BACKEND = init_db_connection()
cursor = connection.cursor()


def ensure_tables():
    """Create user_data and user_feedback tables if they do not exist."""
    if DB_BACKEND == "mysql":
        table_sql = """CREATE TABLE IF NOT EXISTS user_data
                        (ID INT NOT NULL AUTO_INCREMENT,
                        sec_token varchar(20) NOT NULL,
                        ip_add varchar(50) NULL,
                        host_name varchar(50) NULL,
                        dev_user varchar(50) NULL,
                        os_name_ver varchar(50) NULL,
                        latlong varchar(50) NULL,
                        city varchar(50) NULL,
                        state varchar(50) NULL,
                        country varchar(50) NULL,
                        act_name varchar(50) NOT NULL,
                        act_mail varchar(50) NOT NULL,
                        act_mob varchar(20) NOT NULL,
                        Name varchar(500) NOT NULL,
                        Email_ID VARCHAR(500) NOT NULL,
                        resume_score VARCHAR(8) NOT NULL,
                        Timestamp VARCHAR(50) NOT NULL,
                        Page_no VARCHAR(5) NOT NULL,
                        Predicted_Field BLOB NOT NULL,
                        User_level BLOB NOT NULL,
                        Actual_skills BLOB NOT NULL,
                        Recommended_skills BLOB NOT NULL,
                        Recommended_courses BLOB NOT NULL,
                        pdf_name varchar(50) NOT NULL,
                        PRIMARY KEY (ID)
                        );"""
        tablef_sql = """CREATE TABLE IF NOT EXISTS user_feedback
                        (ID INT NOT NULL AUTO_INCREMENT,
                            feed_name varchar(50) NOT NULL,
                            feed_email VARCHAR(50) NOT NULL,
                            feed_score VARCHAR(5) NOT NULL,
                            comments VARCHAR(100) NULL,
                            Timestamp VARCHAR(50) NOT NULL,
                            PRIMARY KEY (ID)
                        );"""
    else:
        table_sql = """CREATE TABLE IF NOT EXISTS user_data (
                        ID INTEGER PRIMARY KEY AUTOINCREMENT,
                        sec_token TEXT NOT NULL,
                        ip_add TEXT,
                        host_name TEXT,
                        dev_user TEXT,
                        os_name_ver TEXT,
                        latlong TEXT,
                        city TEXT,
                        state TEXT,
                        country TEXT,
                        act_name TEXT NOT NULL,
                        act_mail TEXT NOT NULL,
                        act_mob TEXT NOT NULL,
                        Name TEXT NOT NULL,
                        Email_ID TEXT NOT NULL,
                        resume_score TEXT NOT NULL,
                        Timestamp TEXT NOT NULL,
                        Page_no TEXT NOT NULL,
                        Predicted_Field TEXT NOT NULL,
                        User_level TEXT NOT NULL,
                        Actual_skills TEXT NOT NULL,
                        Recommended_skills TEXT NOT NULL,
                        Recommended_courses TEXT NOT NULL,
                        pdf_name TEXT NOT NULL
                    );"""
        tablef_sql = """CREATE TABLE IF NOT EXISTS user_feedback (
                        ID INTEGER PRIMARY KEY AUTOINCREMENT,
                        feed_name TEXT NOT NULL,
                        feed_email TEXT NOT NULL,
                        feed_score TEXT NOT NULL,
                        comments TEXT,
                        Timestamp TEXT NOT NULL
                    );"""
    cursor.execute(table_sql)
    cursor.execute(tablef_sql)
    connection.commit()


def insert_data(
    sec_token, ip_add, host_name, dev_user, os_name_ver, latlong, city, state, country,
    act_name, act_mail, act_mob, name, email, res_score, timestamp, no_of_pages,
    reco_field, cand_level, skills, recommended_skills, courses, pdf_name,
):
    """Insert parsed resume analysis record into user_data table."""
    placeholder = "%s" if DB_BACKEND == "mysql" else "?"
    placeholders = ",".join([placeholder] * 23)
    insert_sql = (
        "INSERT INTO user_data "
        "(sec_token, ip_add, host_name, dev_user, os_name_ver, latlong, city, state, country, "
        "act_name, act_mail, act_mob, Name, Email_ID, resume_score, Timestamp, Page_no, "
        "Predicted_Field, User_level, Actual_skills, Recommended_skills, Recommended_courses, pdf_name) "
        f"VALUES ({placeholders})"
    )
    rec_values = (
        str(sec_token), str(ip_add), str(host_name), str(dev_user), str(os_name_ver),
        str(latlong), str(city), str(state), str(country), str(act_name), str(act_mail),
        str(act_mob), str(name), str(email), str(res_score), str(timestamp), str(no_of_pages),
        str(reco_field), str(cand_level), str(skills), str(recommended_skills), str(courses),
        str(pdf_name),
    )
    cursor.execute(insert_sql, rec_values)
    connection.commit()


def insertf_data(feed_name, feed_email, feed_score, comments, Timestamp):
    """Insert user feedback record into user_feedback table."""
    placeholder = "%s" if DB_BACKEND == "mysql" else "?"
    placeholders = ",".join([placeholder] * 5)
    insertfeed_sql = (
        "INSERT INTO user_feedback (feed_name, feed_email, feed_score, comments, Timestamp) "
        f"VALUES ({placeholders})"
    )
    rec_values = (str(feed_name), str(feed_email), str(feed_score), str(comments), str(Timestamp))
    cursor.execute(insertfeed_sql, rec_values)
    connection.commit()


@st.cache_data(show_spinner=False)
def get_client_location():
    """Best-effort geolocation lookup with safe offline fallback."""
    try:
        g = geocoder.ip("me", timeout=3)
        latlong = g.latlng
        if latlong:
            geolocator = Nominatim(user_agent="ai_resume_analyzer_yash", timeout=3)
            location = geolocator.reverse(latlong, language="en")
            if location and "address" in location.raw:
                address = location.raw["address"]
                return (
                    latlong,
                    address.get("city", "") or address.get("town", "") or "Unknown",
                    address.get("state", "") or "Unknown",
                    address.get("country", "") or "Unknown",
                )
    except Exception:
        pass
    return "Unknown", "Unknown", "Unknown", "Unknown"


###### Setting Page Configuration (favicon, Logo, Title) ######

page_icon = ICON_PATH if os.path.exists(ICON_PATH) else "📄"
st.set_page_config(
    page_title="AI Resume Analyzer - Yash",
    page_icon=page_icon,
)


###### Main function run() ######


def run():
    ensure_tables()

    # Logo, Heading, Sidebar
    if os.path.exists(LOGO_PATH):
        img = Image.open(LOGO_PATH)
        st.image(img)
    st.sidebar.markdown("# Choose Something...")
    activities = ["User", "Feedback", "About", "Admin"]
    choice = st.sidebar.selectbox("Choose among the given options:", activities)
    st.sidebar.markdown("<b>Built with 🤍 by Yash</b>", unsafe_allow_html=True)

    ###### CODE FOR CLIENT SIDE (USER) ######

    if choice == "User":
        act_name = st.text_input("Name*")
        act_mail = st.text_input("Mail*")
        act_mob = st.text_input("Mobile Number*")

        sec_token = secrets.token_urlsafe(12)
        try:
            host_name = socket.gethostname()
            ip_add = socket.gethostbyname(host_name)
        except Exception:
            host_name = "localhost"
            ip_add = "127.0.0.1"
        try:
            dev_user = os.getlogin()
        except Exception:
            dev_user = os.getenv("USERNAME") or os.getenv("USER") or "user"
        os_name_ver = platform.system() + " " + platform.release()
        latlong, city, state, country = get_client_location()

        st.markdown(
            """<h5 style='text-align: left; color: #021659;'> Upload Your Resume, And Get Smart Recommendations</h5>""",
            unsafe_allow_html=True,
        )

        pdf_file = st.file_uploader("Choose your Resume", type=["pdf"])
        if pdf_file is not None:
            with st.spinner("Hang On While We Cook Magic For You..."):
                time.sleep(1)

            save_image_path = os.path.join(UPLOAD_DIR, pdf_file.name)
            pdf_name = pdf_file.name
            with open(save_image_path, "wb") as f:
                f.write(pdf_file.getbuffer())
            show_pdf(save_image_path)

            resume_data, resume_text = extract_resume_data(save_image_path, fallback_name=act_name or "Candidate")
            if resume_data:
                st.header("**Resume Analysis 🤘**")
                st.success("Hello " + str(resume_data.get("name") or "Candidate"))
                st.subheader("**Your Basic info 👀**")
                try:
                    st.text("Name: " + str(resume_data.get("name", "Not Found")))
                    st.text("Email: " + str(resume_data.get("email", "Not Found")))
                    st.text("Contact: " + str(resume_data.get("mobile_number", "Not Found")))
                    st.text("Degree: " + str(resume_data.get("degree", "Not Found")))
                    st.text("Resume pages: " + str(resume_data.get("no_of_pages", 1)))
                except Exception:
                    pass

                ## Predicting Candidate Experience Level
                cand_level = ""
                if resume_data["no_of_pages"] < 1:
                    cand_level = "NA"
                    st.markdown(
                        """<h4 style='text-align: left; color: #d73b5c;'>You are at Fresher level!</h4>""",
                        unsafe_allow_html=True,
                    )
                elif any(k in resume_text for k in ("INTERNSHIP", "INTERNSHIPS", "Internship", "Internships")):
                    cand_level = "Intermediate"
                    st.markdown(
                        """<h4 style='text-align: left; color: #1ed760;'>You are at intermediate level!</h4>""",
                        unsafe_allow_html=True,
                    )
                elif any(k in resume_text for k in ("EXPERIENCE", "WORK EXPERIENCE", "Experience", "Work Experience")):
                    cand_level = "Experienced"
                    st.markdown(
                        """<h4 style='text-align: left; color: #fba171;'>You are at experience level!</h4>""",
                        unsafe_allow_html=True,
                    )
                else:
                    cand_level = "Fresher"
                    st.markdown(
                        """<h4 style='text-align: left; color: #fba171;'>You are at Fresher level!!</h4>""",
                        unsafe_allow_html=True,
                    )

                ## Skills Analyzing and Recommendation
                st.subheader("**Skills Recommendation 💡**")

                current_skills = resume_data.get("skills") or []
                show_tags(
                    label="### Your Current Skills",
                    text="See our skills recommendation below",
                    value=current_skills,
                    key="1  ",
                )

                ds_keyword = ["tensorflow", "keras", "pytorch", "machine learning", "deep learning", "flask", "streamlit"]
                web_keyword = ["react", "django", "node js", "react js", "php", "laravel", "magento", "wordpress", "javascript", "angular js", "c#", "asp.net", "flask"]
                android_keyword = ["android", "android development", "flutter", "kotlin", "xml", "kivy"]
                ios_keyword = ["ios", "ios development", "swift", "cocoa", "cocoa touch", "xcode"]
                uiux_keyword = [
                    "ux", "adobe xd", "figma", "zeplin", "balsamiq", "ui", "prototyping",
                    "wireframes", "storyframes", "adobe photoshop", "photoshop", "editing",
                    "adobe illustrator", "illustrator", "adobe after effects", "after effects",
                    "adobe premier pro", "premier pro", "adobe indesign", "indesign",
                    "wireframe", "solid", "grasp", "user research", "user experience",
                ]
                n_any = ["english", "communication", "writing", "microsoft office", "leadership", "customer management", "social media"]

                recommended_skills = []
                reco_field = "NA"
                rec_course = ""

                for i in current_skills:
                    skill_l = i.lower()
                    if skill_l in ds_keyword:
                        reco_field = "Data Science"
                        st.success("** Our analysis says you are looking for Data Science Jobs.**")
                        recommended_skills = [
                            "Data Visualization", "Predictive Analysis", "Statistical Modeling", "Data Mining",
                            "Clustering & Classification", "Data Analytics", "Quantitative Analysis", "Web Scraping",
                            "ML Algorithms", "Keras", "Pytorch", "Probability", "Scikit-learn", "Tensorflow",
                            "Flask", "Streamlit",
                        ]
                        show_tags(
                            label="### Recommended skills for you.",
                            text="Recommended skills generated from System",
                            value=recommended_skills,
                            key="2",
                        )
                        st.markdown(
                            """<h5 style='text-align: left; color: #1ed760;'>Adding this skills to resume will boost🚀 the chances of getting a Job</h5>""",
                            unsafe_allow_html=True,
                        )
                        rec_course = course_recommender(ds_course)
                        break

                    elif skill_l in web_keyword:
                        reco_field = "Web Development"
                        st.success("** Our analysis says you are looking for Web Development Jobs **")
                        recommended_skills = ["React", "Django", "Node JS", "React JS", "php", "laravel", "Magento", "wordpress", "Javascript", "Angular JS", "c#", "Flask", "SDK"]
                        show_tags(
                            label="### Recommended skills for you.",
                            text="Recommended skills generated from System",
                            value=recommended_skills,
                            key="3",
                        )
                        st.markdown(
                            """<h5 style='text-align: left; color: #1ed760;'>Adding this skills to resume will boost🚀 the chances of getting a Job💼</h5>""",
                            unsafe_allow_html=True,
                        )
                        rec_course = course_recommender(web_course)
                        break

                    elif skill_l in android_keyword:
                        reco_field = "Android Development"
                        st.success("** Our analysis says you are looking for Android App Development Jobs **")
                        recommended_skills = ["Android", "Android development", "Flutter", "Kotlin", "XML", "Java", "Kivy", "GIT", "SDK", "SQLite"]
                        show_tags(
                            label="### Recommended skills for you.",
                            text="Recommended skills generated from System",
                            value=recommended_skills,
                            key="4",
                        )
                        st.markdown(
                            """<h5 style='text-align: left; color: #1ed760;'>Adding this skills to resume will boost🚀 the chances of getting a Job💼</h5>""",
                            unsafe_allow_html=True,
                        )
                        rec_course = course_recommender(android_course)
                        break

                    elif skill_l in ios_keyword:
                        reco_field = "IOS Development"
                        st.success("** Our analysis says you are looking for IOS App Development Jobs **")
                        recommended_skills = ["IOS", "IOS Development", "Swift", "Cocoa", "Cocoa Touch", "Xcode", "Objective-C", "SQLite", "Plist", "StoreKit", "UI-Kit", "AV Foundation", "Auto-Layout"]
                        show_tags(
                            label="### Recommended skills for you.",
                            text="Recommended skills generated from System",
                            value=recommended_skills,
                            key="5",
                        )
                        st.markdown(
                            """<h5 style='text-align: left; color: #1ed760;'>Adding this skills to resume will boost🚀 the chances of getting a Job💼</h5>""",
                            unsafe_allow_html=True,
                        )
                        rec_course = course_recommender(ios_course)
                        break

                    elif skill_l in uiux_keyword:
                        reco_field = "UI-UX Development"
                        st.success("** Our analysis says you are looking for UI-UX Development Jobs **")
                        recommended_skills = ["UI", "User Experience", "Adobe XD", "Figma", "Zeplin", "Balsamiq", "Prototyping", "Wireframes", "Storyframes", "Adobe Photoshop", "Editing", "Illustrator", "After Effects", "Premier Pro", "Indesign", "Wireframe", "Solid", "Grasp", "User Research"]
                        show_tags(
                            label="### Recommended skills for you.",
                            text="Recommended skills generated from System",
                            value=recommended_skills,
                            key="6",
                        )
                        st.markdown(
                            """<h5 style='text-align: left; color: #1ed760;'>Adding this skills to resume will boost🚀 the chances of getting a Job💼</h5>""",
                            unsafe_allow_html=True,
                        )
                        rec_course = course_recommender(uiux_course)
                        break

                    elif skill_l in n_any:
                        reco_field = "NA"
                        st.warning("** Currently our tool only predicts and recommends for Data Science, Web, Android, IOS and UI/UX Development**")
                        recommended_skills = ["No Recommendations"]
                        show_tags(
                            label="### Recommended skills for you.",
                            text="Currently No Recommendations",
                            value=recommended_skills,
                            key="6_na",
                        )
                        st.markdown(
                            """<h5 style='text-align: left; color: #092851;'>Maybe Available in Future Updates</h5>""",
                            unsafe_allow_html=True,
                        )
                        rec_course = "Sorry! Not Available for this Field"
                        break

                ## Resume Scorer & Resume Writing Tips
                st.subheader("**Resume Tips & Ideas 🥂**")
                resume_score = 0

                if any(k in resume_text for k in ("Objective", "Summary", "OBJECTIVE", "SUMMARY")):
                    resume_score += 6
                    st.markdown("""<h5 style='text-align: left; color: #1ed760;'>[+] Awesome! You have added Objective/Summary</h5>""", unsafe_allow_html=True)
                else:
                    st.markdown("""<h5 style='text-align: left; color: #000000;'>[-] Please add your career objective, it will give your career intention to the Recruiters.</h5>""", unsafe_allow_html=True)

                if any(k in resume_text for k in ("Education", "School", "College", "EDUCATION")):
                    resume_score += 12
                    st.markdown("""<h5 style='text-align: left; color: #1ed760;'>[+] Awesome! You have added Education Details</h5>""", unsafe_allow_html=True)
                else:
                    st.markdown("""<h5 style='text-align: left; color: #000000;'>[-] Please add Education. It will give Your Qualification level to the recruiter</h5>""", unsafe_allow_html=True)

                if any(k in resume_text for k in ("EXPERIENCE", "Experience")):
                    resume_score += 16
                    st.markdown("""<h5 style='text-align: left; color: #1ed760;'>[+] Awesome! You have added Experience</h5>""", unsafe_allow_html=True)
                else:
                    st.markdown("""<h5 style='text-align: left; color: #000000;'>[-] Please add Experience. It will help you to stand out from crowd</h5>""", unsafe_allow_html=True)

                if any(k in resume_text for k in ("INTERNSHIPS", "INTERNSHIP", "Internships", "Internship")):
                    resume_score += 6
                    st.markdown("""<h5 style='text-align: left; color: #1ed760;'>[+] Awesome! You have added Internships</h5>""", unsafe_allow_html=True)
                else:
                    st.markdown("""<h5 style='text-align: left; color: #000000;'>[-] Please add Internships. It will help you to stand out from crowd</h5>""", unsafe_allow_html=True)

                if any(k in resume_text for k in ("SKILLS", "SKILL", "Skills", "Skill")):
                    resume_score += 7
                    st.markdown("""<h5 style='text-align: left; color: #1ed760;'>[+] Awesome! You have added Skills</h5>""", unsafe_allow_html=True)
                else:
                    st.markdown("""<h5 style='text-align: left; color: #000000;'>[-] Please add Skills. It will help you a lot</h5>""", unsafe_allow_html=True)

                if any(k in resume_text for k in ("HOBBIES", "Hobbies")):
                    resume_score += 4
                    st.markdown("""<h5 style='text-align: left; color: #1ed760;'>[+] Awesome! You have added your Hobbies</h5>""", unsafe_allow_html=True)
                else:
                    st.markdown("""<h5 style='text-align: left; color: #000000;'>[-] Please add Hobbies. It will show your personality to the Recruiters and give the assurance that you are fit for this role or not.</h5>""", unsafe_allow_html=True)

                if any(k in resume_text for k in ("INTERESTS", "Interests")):
                    resume_score += 5
                    st.markdown("""<h5 style='text-align: left; color: #1ed760;'>[+] Awesome! You have added your Interest</h5>""", unsafe_allow_html=True)
                else:
                    st.markdown("""<h5 style='text-align: left; color: #000000;'>[-] Please add Interest. It will show your interest other than job.</h5>""", unsafe_allow_html=True)

                if any(k in resume_text for k in ("ACHIEVEMENTS", "Achievements")):
                    resume_score += 13
                    st.markdown("""<h5 style='text-align: left; color: #1ed760;'>[+] Awesome! You have added your Achievements </h5>""", unsafe_allow_html=True)
                else:
                    st.markdown("""<h5 style='text-align: left; color: #000000;'>[-] Please add Achievements. It will show that you are capable for the required position.</h5>""", unsafe_allow_html=True)

                if any(k in resume_text for k in ("CERTIFICATIONS", "Certifications", "Certification")):
                    resume_score += 12
                    st.markdown("""<h5 style='text-align: left; color: #1ed760;'>[+] Awesome! You have added your Certifications </h5>""", unsafe_allow_html=True)
                else:
                    st.markdown("""<h5 style='text-align: left; color: #000000;'>[-] Please add Certifications. It will show that you have done some specialization for the required position.</h5>""", unsafe_allow_html=True)

                if any(k in resume_text for k in ("PROJECTS", "PROJECT", "Projects", "Project")):
                    resume_score += 19
                    st.markdown("""<h5 style='text-align: left; color: #1ed760;'>[+] Awesome! You have added your Projects</h5>""", unsafe_allow_html=True)
                else:
                    st.markdown("""<h5 style='text-align: left; color: #000000;'>[-] Please add Projects. It will show that you have done work related to the required position or not.</h5>""", unsafe_allow_html=True)

                st.subheader("**Resume Score 📝**")
                st.markdown(
                    """
                    <style>
                        .stProgress > div > div > div > div {
                            background-color: #d73b5c;
                        }
                    </style>""",
                    unsafe_allow_html=True,
                )

                my_bar = st.progress(0)
                score = 0
                for percent_complete in range(resume_score):
                    score += 1
                    time.sleep(0.015)
                    my_bar.progress(percent_complete + 1)

                st.success("** Your Resume Writing Score: " + str(score) + "**")
                st.warning("** Note: This score is calculated based on the content that you have in your Resume. **")

                ts = time.time()
                cur_date = datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")
                cur_time = datetime.datetime.fromtimestamp(ts).strftime("%H:%M:%S")
                timestamp = str(cur_date + "_" + cur_time)

                insert_data(
                    str(sec_token), str(ip_add), host_name, dev_user, os_name_ver,
                    str(latlong), city, state, country, act_name or "Anonymous",
                    act_mail or "Not Provided", act_mob or "Not Provided",
                    resume_data["name"], resume_data["email"], str(resume_score),
                    timestamp, str(resume_data["no_of_pages"]), reco_field, cand_level,
                    str(resume_data["skills"]), str(recommended_skills), str(rec_course), pdf_name,
                )

                st.header("**Bonus Video for Resume Writing Tips💡**")
                resume_vid = random.choice(resume_videos)
                st.video(resume_vid)

                st.header("**Bonus Video for Interview Tips💡**")
                interview_vid = random.choice(interview_videos)
                st.video(interview_vid)

                st.balloons()

            else:
                st.error("Something went wrong..")

    ###### CODE FOR FEEDBACK SIDE ######
    elif choice == "Feedback":
        ts = time.time()
        cur_date = datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")
        cur_time = datetime.datetime.fromtimestamp(ts).strftime("%H:%M:%S")
        timestamp = str(cur_date + "_" + cur_time)

        with st.form("my_form"):
            st.write("Feedback form")
            feed_name = st.text_input("Name")
            feed_email = st.text_input("Email")
            feed_score = st.slider("Rate Us From 1 - 5", 1, 5)
            comments = st.text_input("Comments")
            submitted = st.form_submit_button("Submit")
            if submitted:
                insertf_data(feed_name, feed_email, feed_score, comments, timestamp)
                st.success("Thanks! Your Feedback was recorded.")
                st.balloons()

        plotfeed_data = pd.read_sql("select * from user_feedback", connection)

        st.subheader("**Past User Rating's**")
        if not plotfeed_data.empty:
            rating_counts = plotfeed_data["feed_score"].value_counts()
            fig = px.pie(
                values=rating_counts.values,
                names=rating_counts.index,
                title="Chart of User Rating Score From 1 - 5",
                color_discrete_sequence=px.colors.sequential.Aggrnyl,
            )
            st.plotly_chart(fig)
        else:
            st.info("No feedback ratings recorded yet. Be the first to leave feedback!")

        cursor.execute("select feed_name, comments from user_feedback")
        plfeed_cmt_data = cursor.fetchall()

        st.subheader("**User Comment's**")
        dff = pd.DataFrame(plfeed_cmt_data, columns=["User", "Comment"])
        st.dataframe(dff, width="stretch")

    ###### CODE FOR ABOUT PAGE ######
    elif choice == "About":
        st.subheader("**About The Tool - AI RESUME ANALYZER**")

        st.markdown(
            """
        <p align='justify'>
            A tool which parses information from a resume using natural language processing and finds the keywords, clusters them onto sectors based on their keywords, and shows recommendations, predictions, and analytics to the applicant based on keyword matching.
        </p>

        <p align="justify">
            <b>How to use it: -</b> <br/><br/>
            <b>User -</b> <br/>
            In the Side Bar choose yourself as User, fill the required fields, and upload your resume in PDF format.<br/>
            Just sit back and relax — our tool will do the analysis on its own.<br/><br/>
            <b>Feedback -</b> <br/>
            A place where users can submit feedback and ratings about the tool.<br/><br/>
            <b>Admin -</b> <br/>
            For login use <b>admin</b> as username and <b>admin@resume-analyzer</b> as password.<br/>
            It will load all the stored records and display analytics charts.
        </p><br/><br/>

        <p align="justify">
            Built with 🤍 by <b>Yash</b>
        </p>
        """,
            unsafe_allow_html=True,
        )

    ###### CODE FOR ADMIN SIDE (ADMIN) ######
    else:
        st.success("Welcome to Admin Side")

        if "admin_logged_in" not in st.session_state:
            st.session_state["admin_logged_in"] = False

        ad_user = st.text_input("Username")
        ad_password = st.text_input("Password", type="password")

        if st.button("Login"):
            if ad_user == "admin" and ad_password == "admin@resume-analyzer":
                st.session_state["admin_logged_in"] = True
            else:
                st.session_state["admin_logged_in"] = False
                st.error("Wrong ID & Password Provided")

        if st.session_state["admin_logged_in"]:
            if DB_BACKEND == "mysql":
                summary_sql = "SELECT ID, ip_add, resume_score, convert(Predicted_Field using utf8), convert(User_level using utf8), city, state, country from user_data"
                full_sql = (
                    "SELECT ID, sec_token, ip_add, act_name, act_mail, act_mob, "
                    "convert(Predicted_Field using utf8), Timestamp, Name, Email_ID, resume_score, Page_no, pdf_name, "
                    "convert(User_level using utf8), convert(Actual_skills using utf8), "
                    "convert(Recommended_skills using utf8), convert(Recommended_courses using utf8), "
                    "city, state, country, latlong, os_name_ver, host_name, dev_user from user_data"
                )
            else:
                summary_sql = "SELECT ID, ip_add, resume_score, Predicted_Field, User_level, city, state, country from user_data"
                full_sql = (
                    "SELECT ID, sec_token, ip_add, act_name, act_mail, act_mob, "
                    "Predicted_Field, Timestamp, Name, Email_ID, resume_score, Page_no, pdf_name, "
                    "User_level, Actual_skills, Recommended_skills, Recommended_courses, "
                    "city, state, country, latlong, os_name_ver, host_name, dev_user from user_data"
                )

            cursor.execute(summary_sql)
            datanalys = cursor.fetchall()
            plot_data = pd.DataFrame(
                datanalys,
                columns=["Idt", "IP_add", "resume_score", "Predicted_Field", "User_Level", "City", "State", "Country"],
            )

            values = plot_data.Idt.count()
            st.success("Welcome Yash ! Total %d " % values + " User's Have Used Our Tool : )")

            cursor.execute(full_sql)
            data = cursor.fetchall()

            st.header("**User's Data**")
            df = pd.DataFrame(
                data,
                columns=[
                    "ID", "Token", "IP Address", "Name", "Mail", "Mobile Number", "Predicted Field", "Timestamp",
                    "Predicted Name", "Predicted Mail", "Resume Score", "Total Page", "File Name",
                    "User Level", "Actual Skills", "Recommended Skills", "Recommended Course",
                    "City", "State", "Country", "Lat Long", "Server OS", "Server Name", "Server User",
                ],
            )
            st.dataframe(df)
            st.markdown(get_csv_download_link(df, "User_Data.csv", "Download Report"), unsafe_allow_html=True)

            cursor.execute("SELECT * from user_feedback")
            fb_data = cursor.fetchall()
            st.header("**User's Feedback Data**")
            fb_df = pd.DataFrame(fb_data, columns=["ID", "Name", "Email", "Feedback Score", "Comments", "Timestamp"])
            st.dataframe(fb_df)

            plotfeed_data = pd.read_sql("select * from user_feedback", connection)

            if not plotfeed_data.empty:
                fb_counts = plotfeed_data["feed_score"].value_counts()
                st.subheader("**User Rating's**")
                fig = px.pie(
                    values=fb_counts.values,
                    names=fb_counts.index,
                    title="Chart of User Rating Score From 1 - 5 🤗",
                    color_discrete_sequence=px.colors.sequential.Aggrnyl,
                )
                st.plotly_chart(fig)

            if not plot_data.empty:
                field_counts = plot_data["Predicted_Field"].value_counts()
                st.subheader("**Pie-Chart for Predicted Field Recommendation**")
                fig = px.pie(
                    values=field_counts.values,
                    names=field_counts.index,
                    title="Predicted Field according to the Skills 👽",
                    color_discrete_sequence=px.colors.sequential.Aggrnyl_r,
                )
                st.plotly_chart(fig)

                level_counts = plot_data["User_Level"].value_counts()
                st.subheader("**Pie-Chart for User's Experienced Level**")
                fig = px.pie(
                    values=level_counts.values,
                    names=level_counts.index,
                    title="Pie-Chart 📈 for User's 👨‍💻 Experienced Level",
                    color_discrete_sequence=px.colors.sequential.RdBu,
                )
                st.plotly_chart(fig)

                score_counts = plot_data["resume_score"].value_counts()
                st.subheader("**Pie-Chart for Resume Score**")
                fig = px.pie(
                    values=score_counts.values,
                    names=score_counts.index,
                    title="From 1 to 100 💯",
                    color_discrete_sequence=px.colors.sequential.Agsunset,
                )
                st.plotly_chart(fig)

                ip_counts = plot_data["IP_add"].value_counts()
                st.subheader("**Pie-Chart for Users App Used Count**")
                fig = px.pie(
                    values=ip_counts.values,
                    names=ip_counts.index,
                    title="Usage Based On IP Address 👥",
                    color_discrete_sequence=px.colors.sequential.matter_r,
                )
                st.plotly_chart(fig)

                city_counts = plot_data["City"].value_counts()
                st.subheader("**Pie-Chart for City**")
                fig = px.pie(
                    values=city_counts.values,
                    names=city_counts.index,
                    title="Usage Based On City 🌆",
                    color_discrete_sequence=px.colors.sequential.Jet,
                )
                st.plotly_chart(fig)

                state_counts = plot_data["State"].value_counts()
                st.subheader("**Pie-Chart for State**")
                fig = px.pie(
                    values=state_counts.values,
                    names=state_counts.index,
                    title="Usage Based on State 🚉",
                    color_discrete_sequence=px.colors.sequential.PuBu_r,
                )
                st.plotly_chart(fig)

                country_counts = plot_data["Country"].value_counts()
                st.subheader("**Pie-Chart for Country**")
                fig = px.pie(
                    values=country_counts.values,
                    names=country_counts.index,
                    title="Usage Based on Country 🌏",
                    color_discrete_sequence=px.colors.sequential.Purpor_r,
                )
                st.plotly_chart(fig)
            else:
                st.info("No resume analyses recorded yet. Upload a resume in the User tab to populate charts.")


# Calling the main (run()) function to make the whole process run
run()
