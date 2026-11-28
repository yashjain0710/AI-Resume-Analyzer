<p><small>Best View in <a href="https://github.com/settings/appearance">Light Mode</a> and Desktop Site (Recommended)</small></p><br/>

<div align="center">
  <h1>🌴 AI RESUME ANALYZER 🌴</h1>
  <p>A Tool for Resume Analysis, Predictions and Recommendations</p>
  <p>
    <a href="https://github.com/yashjain0710/AI-Resume-Analyzer/blob/main/LICENSE">
      <img src="https://img.shields.io/github/license/yashjain0710/AI-Resume-Analyzer.svg?color=yellow" alt="license" />
    </a>
  </p>

  <!--links-->
  <h4>
    <a href="#preview-">View Demo</a>
    <span> · </span>
    <a href="#setup--installation-">Installation</a>
  </h4>
  <p>
    <small align="justify">
      Built with 🤍 by <strong>Yash</strong>
    </small>
  </p>
</div><br/><br/>

## About the Project 🥱
<div align="center">
    <br/><img src="screenshots/RESUME.png" alt="screenshot" /><br/><br/>
    <p align="justify"> 
      A tool which parses information from a resume using natural language processing and finds the keywords, clusters them onto sectors based on their keywords, and shows recommendations, predictions, and analytics to the applicant / recruiter based on keyword matching.
    </p>
</div>

## Scope 😲
i. It can be used for getting all the resume data into a structured tabular format and CSV as well, so that the organization can use that data for analytics purposes.

ii. By providing recommendations, predictions and overall score, users can improve their resume and keep testing it on this tool.

iii. It can increase engagement and insights through the user analysis section.

iv. It can be used by colleges to get insights into students and their resumes before placements.

v. It provides analytics for roles which users are mostly looking for.

vi. It supports continuous improvement through built-in user feedback.

<!-- TechStack -->
## Tech Stack 🍻
<details>
  <summary>Frontend</summary>
  <ul>
    <li><a href="https://streamlit.io/">Streamlit</a></li>
    <li><a href="https://developer.mozilla.org/en-US/docs/Learn/HTML">HTML</a></li>
    <li><a href="https://developer.mozilla.org/en-US/docs/Web/CSS">CSS</a></li>
    <li><a href="https://developer.mozilla.org/en-US/docs/Learn/JavaScript">JavaScript</a></li>
  </ul>
</details>

<details>
  <summary>Backend</summary>
  <ul>
    <li><a href="https://streamlit.io/">Streamlit</a></li>
    <li><a href="https://www.python.org/">Python</a></li>
  </ul>
</details>

<details>
<summary>Database</summary>
  <ul>
    <li><a href="https://www.mysql.com/">MySQL</a> (optional) / <a href="https://www.sqlite.org/">SQLite</a> (built-in local fallback)</li>
  </ul>
</details>

<details>
<summary>Modules</summary>
  <ul>
    <li><a href="https://pandas.pydata.org/">pandas</a></li>
    <li><a href="https://github.com/OmkarPathak/pyresparser">pyresparser</a> / <a href="https://pdfminersix.readthedocs.io/">pdfminer.six</a></li>
    <li><a href="https://plotly.com/">Plotly</a></li>
    <li><a href="https://www.nltk.org/">NLTK</a></li>
  </ul>
</details>

<!-- Features -->
## Features 🤦‍♂️
### Client: -
- Fetching Location and Miscellaneous Data

  Using Parsing Techniques to fetch:
- Basic Info
- Skills
- Keywords

Using logical rules, it recommends:
- Skills that can be added
- Predicted job role
- Courses and certificates
- Resume tips and ideas
- Overall Score
- Interview & Resume tip videos

### Admin: -
- Get all applicants' data in tabular format
- Download users' data as a CSV file
- View saved uploaded PDFs in the `Uploaded_Resumes` folder
- Get user feedback and ratings
  
  Pie Charts for: -
- Ratings
- Predicted field / roles
- Experience level
- Resume score
- User count
- City
- State
- Country

### Feedback: -
- Form filling
- Rating from 1 – 5
- Show overall ratings pie chart
- Past user comments history 

## Requirements 😅
1) Python (3.9+ / 3.13 supported) https://www.python.org/downloads/
2) MySQL (optional; SQLite works automatically out of the box if MySQL is not configured)
3) Visual Studio Code **(Preferred Code Editor)** https://code.visualstudio.com/Download

## Setup & Installation 👀

1. Clone the repository and navigate to the project folder:
```bash
git clone https://github.com/yashjain0710/AI-Resume-Analyzer.git
cd AI-Resume-Analyzer
```

2. Create and activate a virtual environment:
```bash
python -m venv .venv
```
On Windows PowerShell:
```powershell
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies inside `App`:
```bash
cd App
pip install -r requirements.txt
```

3. *(Optional)* If using MySQL instead of the built-in SQLite fallback, create a database named `cv` and configure credentials in `App/App.py` (or via `MYSQL_HOST`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DB` environment variables).

4. Run `App.py` from inside the `App` folder:
```bash
streamlit run App.py
```

## Known Error 🤪
If `GeocoderUnavailable` comes up (e.g., offline or rate-limited), the app automatically falls back to `Unknown` location values so analysis continues smoothly.

## Usage
- After setup, open the Streamlit URL in your browser.
- Upload a PDF resume (you can test with the sample PDF in `App/Uploaded_Resumes`).
- Admin username is `admin` and password is `admin@resume-analyzer`.

<!-- Roadmap -->
## Roadmap 🛵
* [x] Predict user experience level.
* [x] Add resume scoring criteria for skills and projects.
* [x] Added fields and recommendations for web, android, ios, data science, UI/UX.
* [ ] Add more fields for other roles, and their recommendations respectively. 
* [x] Fetch more details from user's resume.
* [ ] View individual user details.

## Contributing 🤘
Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

## Acknowledgement 🤗
- <a href="https://github.com/OmkarPathak/pyresparser">pyresparser</a>
- <a href="https://streamlit.io/">Streamlit</a>

## Preview 👽

### Client Side

**Main Screen**

![Screenshot](screenshots/user/1-main-screen.png)

**Resume Analysis**

![Screenshot](screenshots/user/2-analysis.jpg)

**Skill Recommendation**

![Screenshot](screenshots/user/3-recom.png)

**Course Recommendation**

![Screenshot](screenshots/user/4-recom.png)

**Tips and Overall Score**

![Screenshot](screenshots/user/5-tipsscore.png)

**Video Recommendation**

![Screenshot](screenshots/user/6-recom.png)

### Feedback

**Feedback Form**

![Screenshot](screenshots/feedback/1-form.png)

**Overall Rating Analysis and Comment History**

![Screenshot](screenshots/feedback/2-analytics.png)

### Admin

**Login**

![Screenshot](screenshots/admin/1-main-screen.png)

**User Count and its data**

![Screenshot](screenshots/admin/2-user-data.png)

**Exported csv file**

![Screenshot](screenshots/admin/3-user-datacsv.png)

**Feedback Data**

![Screenshot](screenshots/admin/4-feed-data.png)

**Pie Chart Analytical Representation of clusters**

![Screenshot](screenshots/admin/5-pieexp.png)

![Screenshot](screenshots/admin/6-piescre.jpg)

![Screenshot](screenshots/admin/7-pielocation.png)

### Built with 🤍 AI RESUME ANALYZER by Yash
