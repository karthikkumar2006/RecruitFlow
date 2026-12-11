
# RecruitFlow – AI-Powered Recruitment & Job Outreach Automation

RecruitFlow is a web-based recruitment and job outreach management platform designed to simplify job discovery, recruiter management, resume analysis, and professional email communication.

The platform helps job seekers organize their job search, analyze resume compatibility with job descriptions, generate customized resume drafts, and manage recruiter outreach from a centralized dashboard.

## 🚀 Features

### 1. Job Management
- Add and manage job opportunities.
- Store company names, locations, descriptions, and job URLs.
- View saved job opportunities in one dashboard.

### 2. Recruiter Management
- Add and organize recruiter information.
- Associate recruiters with relevant job opportunities.
- Maintain a centralized recruiter directory.

### 3. Resume Analysis
- Upload PDF and DOCX resumes.
- Extract resume content automatically.
- Identify technical and professional skills.
- Compare resume skills with job requirements.
- Calculate a job compatibility percentage.
- Identify missing skills and improvement suggestions.

### 4. Resume Customization
- Generate job-specific resume drafts.
- Highlight relevant skills.
- Customize resume summaries according to job descriptions.
- Export customized resumes in DOCX format.

### 5. Email Outreach Management
- Generate and manage professional email drafts.
- Edit email subjects and message content.
- Send reviewed emails through the Brevo API.
- Maintain email communication history.

### 6. Dashboard
- View total saved jobs.
- Track recruiter records.
- Monitor email drafts.
- Manage recruitment activities from one interface.

## 🛠️ Technologies Used

| Category | Technologies |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, Bootstrap |
| Database | SQLite |
| Resume Processing | PyPDF, python-docx |
| Data Analysis | Pandas |
| Email Integration | Brevo API |
| Development Tools | VS Code, Git, GitHub |

## 📁 Project Structure

```text
RecruitFlow/
│
├── app.py
├── config.py
├── database.py
├── job_manager.py
├── recruiter_manager.py
├── resume_manager.py
├── email_manager.py
├── requirements.txt
├── README.md
├── flowchart.md
│
├── templates/
│   ├── index.html
│   └── edit_email.html
│
├── static/
│   └── style.css
│
├── data/
├── uploads/
└── generated_resumes/
```

## ⚙️ Installation and Setup

### Prerequisites
- Python 3.11 or higher
- Git
- VS Code

### 1. Clone the Repository

```bash
git clone https://github.com/karthikkumar2006/RecruitFlow.git
cd RecruitFlow
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root:

```env
BREVO_API_KEY=your_brevo_api_key
BREVO_SENDER_EMAIL=your_verified_sender_email
BREVO_SENDER_NAME=Your Name
```

Keep your API key private. Never upload your `.env` file to GitHub.

### 6. Run the Application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

## 🔐 Security Considerations

- API credentials are stored in environment variables.
- Sensitive configuration files are excluded from Git.
- Resume and recruiter information should be handled securely.
- Email communication requires review before sending.

## 🔮 Future Enhancements

- Smart job matching and recommendation engine.
- AI-powered recruiter reply analysis.
- Application tracking pipeline.
- Career analytics dashboard.
- AI interview preparation.
- Skill gap analysis and learning recommendations.

## 👨‍💻 Developer

**Karthik Kumar**

B.Tech – Computer Science and Engineering  
Cloud Computing

GitHub: [karthikkumar2006](https://github.com/karthikkumar2006)

---

⭐ If you find this project interesting, consider giving the repository a star!
