<p align="center"><small>Best View in <a href="https://github.com/settings/appearance">Light Mode</a> and Desktop Site (Recommended)</small></p>

<div align="center">

# 🌴 AI RESUME ANALYZER 🌴

**A Tool for Resume Analysis, Predictions and Recommendations**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://yash-ai-resume-analyzer.streamlit.app/)
[![License](https://img.shields.io/github/license/yashjain0710/AI-Resume-Analyzer.svg?color=yellow&style=flat-square)](https://github.com/yashjain0710/AI-Resume-Analyzer/blob/main/LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=flat-square&logo=python)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Built%20with-Streamlit-red?style=flat-square&logo=streamlit)](https://streamlit.io/)

<h4>
  <a href="https://yash-ai-resume-analyzer.streamlit.app/">🚀 Live Demo</a>
  &nbsp;·&nbsp;
  <a href="#setup--installation-">📦 Installation</a>
  &nbsp;·&nbsp;
  <a href="#features-">✨ Features</a>
</h4>

<p><small>Built with 🤍 by <strong>Yash Jain</strong></small></p>

</div>

---

## 🧠 About the Project

A tool which parses information from a resume using **Natural Language Processing** and finds the keywords, clusters them onto sectors based on their keywords, and shows recommendations, predictions, and analytics to the applicant / recruiter based on keyword matching.

> **Try it live:** [https://yash-ai-resume-analyzer.streamlit.app/](https://yash-ai-resume-analyzer.streamlit.app/)

---

## 🔭 Scope

- Get all resume data into a **structured tabular format** and CSV for analytics purposes
- Provide **skill recommendations, predictions and overall score** so users can improve their resume
- Track **analytics for roles** that users are mostly looking for
- Useful for **colleges** to get insights into students' resumes before placements
- Supports continuous improvement through built-in **user feedback**

---

## 🍻 Tech Stack

<details>
  <summary>Frontend</summary>
  <ul>
    <li><a href="https://streamlit.io/">Streamlit</a></li>
    <li>HTML / CSS / JavaScript (via Streamlit components)</li>
  </ul>
</details>

<details>
  <summary>Backend</summary>
  <ul>
    <li><a href="https://streamlit.io/">Streamlit</a></li>
    <li><a href="https://www.python.org/">Python 3.9+</a></li>
  </ul>
</details>

<details>
  <summary>Database</summary>
  <ul>
    <li><a href="https://www.sqlite.org/">SQLite</a> (automatic local fallback — no setup needed)</li>
    <li><a href="https://www.mysql.com/">MySQL</a> (optional, via environment variables)</li>
  </ul>
</details>

<details>
  <summary>Key Libraries</summary>
  <ul>
    <li><a href="https://pandas.pydata.org/">pandas</a></li>
    <li><a href="https://pdfminersix.readthedocs.io/">pdfminer.six</a></li>
    <li><a href="https://plotly.com/">Plotly</a></li>
    <li><a href="https://www.nltk.org/">NLTK</a></li>
    <li><a href="https://geopy.readthedocs.io/">geopy</a> / geocoder</li>
    <li><a href="https://pymysql.readthedocs.io/">PyMySQL</a></li>
    <li><a href="https://github.com/agermanidis/streamlit-tags">streamlit-tags</a></li>
  </ul>
</details>

---

## ✨ Features

### 👤 User Side
- Upload resume in **PDF format**
- Automatic extraction of:
  - **Basic Info** — Name, Email, Phone, Degree
  - **Experience Level** — Fresher / Intermediate / Experienced
  - **Current Skills** (displayed as interactive tags)
- Smart recommendations:
  - 🔧 **Skill Recommendations** (role-based: Data Science, Web Dev, Android, iOS, UI-UX)
  - 📚 **Course & Certificate Recommendations** (Udemy, Coursera, Udacity, etc.)
  - 💡 **Resume Tips & Ideas** (what to add to boost your score)
  - 📊 **Resume Score** (out of 100, animated progress bar)
  - 🎥 **Bonus Videos** — Resume writing & interview preparation tips

### 🔑 Admin Side _(login: `admin` / `admin@resume-analyzer`)_
- View all users' resume analysis data in a table
- Download full report as **CSV**
- Interactive **Pie Charts** for:
  - User ratings
  - Predicted job field / roles
  - Experience level
  - Resume score distribution
  - Usage by City, State, Country, IP Address

### 💬 Feedback
- Star rating (1–5) + comments form
- Live **rating pie chart** and **comment history** table

---

## 😅 Requirements

| Requirement | Notes |
|---|---|
| Python 3.9+ | [Download](https://www.python.org/downloads/) — Python 3.13 is fully supported |
| MySQL | Optional — app automatically uses **SQLite** if MySQL is unavailable |
| VS Code | Recommended editor — [Download](https://code.visualstudio.com/Download) |

---

## 👀 Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/yashjain0710/AI-Resume-Analyzer.git
cd AI-Resume-Analyzer
```

### 2. Create and activate a virtual environment
```bash
python -m venv .venv
```
**Windows (PowerShell):**
```powershell
.\.venv\Scripts\Activate.ps1
```
**macOS / Linux:**
```bash
source .venv/bin/activate
```

### 3. Install dependencies
```bash
cd App
pip install -r requirements.txt
```

### 4. (Optional) Configure MySQL
If you want to use MySQL instead of the built-in SQLite fallback, create a database named `cv` and either:
- Set the credentials directly in `App/App.py` (line ~220), or
- Use environment variables:
  ```
  MYSQL_HOST=localhost
  MYSQL_USER=root
  MYSQL_PASSWORD=your_password
  MYSQL_DB=cv
  ```

### 5. Run the app
```bash
streamlit run App.py
```

Then open **http://localhost:8501** in your browser.

---

## 🤪 Known Issues

| Issue | Fix |
|---|---|
| `GeocoderUnavailable` error | App automatically falls back to `Unknown` for location fields — no action needed |
| `pyresparser` not installed | App uses a built-in PDF parser fallback automatically |
| MySQL connection refused | App silently switches to SQLite — no setup required |

---

## 🛵 Roadmap

- [x] Predict user experience level
- [x] Resume scoring with tips
- [x] Skill & course recommendations for Data Science, Web, Android, iOS, UI-UX
- [x] Admin dashboard with analytics charts
- [x] SQLite fallback (no MySQL needed)
- [x] Python 3.13 compatibility
- [ ] Add more job fields and recommendations
- [ ] View individual user resume details in Admin
- [ ] Email notification on submission

---

## 🤘 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you'd like to change.

---

## 🤗 Acknowledgement

- [OmkarPathak/pyresparser](https://github.com/OmkarPathak/pyresparser) — Resume parsing library
- [Streamlit](https://streamlit.io/) — Web app framework
- [pdfminer.six](https://pdfminersix.readthedocs.io/) — PDF text extraction

---

<div align="center">

### Built with 🤍 by [Yash Jain](https://github.com/yashjain0710)

[![GitHub](https://img.shields.io/badge/GitHub-yashjain0710-black?style=flat-square&logo=github)](https://github.com/yashjain0710)

</div>
