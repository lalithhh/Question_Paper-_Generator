QP Generator: Automated Question Paper Generator

A full-stack web application that generates multiple, non-repeating question paper sets (PDF) from an Excel question bank, following a template that defines how many questions of each Bloom's Taxonomy level go into each section. Bloom's levels are verified by Google Gemini, and the app returns analytics alongside the papers.

What is QP Generator?

QP Generator removes the manual effort of setting question papers. Faculty upload a question bank and a paper template, choose the number of sets, and download ready-to-print PDFs. It provides:

📄 Automatic multi-set question paper generation (PDF)
🧠 LLM-based Bloom's Taxonomy verification (Gemini)
🎯 Template-driven selection (section-wise, BL-wise question counts)
🔁 No question repeated across sets
📊 Analytics: confusion matrix, accuracy/precision/recall/F1, BL distribution chart
🔐 Faculty authentication restricted to official MLRIT accounts
Project Ecosystem
Part	Purpose	Tech
Backend/	REST API, auth, generation engine	Python, Flask
Frontend/	Web UI for faculty	JavaScript, React, MUI
Gemini API	Bloom's level classification	Google google-genai
System Architecture
┌──────────────────────────────────────────────────────┐
│          Frontend (React + MUI)  :3000               │
│  Login | Dashboard | Upload QB | Upload Template     │
│  Generate Page | Download ZIP                        │
└──────────────────────────────────────────────────────┘
           ↕ HTTP / JSON / multipart (JWT login)
┌──────────────────────────────────────────────────────┐
│          Backend (Flask)  :5000                      │
├──────────────────────────────────────────────────────┤
│  /auth      /qb       /template      /paper          │
│                                                      │
│  ┌────────────┐ ┌─────────────┐ ┌─────────────────┐ │
│  │ Question   │ │  Template   │ │ Bloom's Level   │ │
│  │ Bank Loader│ │  Parser     │ │ Classifier (LLM)│ │
│  └────────────┘ └─────────────┘ └─────────────────┘ │
│                                                      │
│  ┌──────────────────────┐  ┌──────────────────────┐ │
│  │ Paper Builder +      │  │ Results Analyzer     │ │
│  │ ReportLab PDF Engine │  │ (Matplotlib, sklearn)│ │
│  └──────────────────────┘  └──────────────────────┘ │
├──────────────────────────────────────────────────────┤
│  Data Layer: SQLite (users) | static/uploads | Gemini│
└──────────────────────────────────────────────────────┘
Quick Start
1. Prerequisites

Ensure you have installed:

Python 3.10+ (Download)
Node.js 18+ and npm (Download)
Git, for cloning the repository
2. Clone Repository
bash
git clone https://github.com/lalithhh/Question_Paper-_Generator.git
cd Question_Paper-_Generator
3. Set Up Backend
Create Virtual Environment

Windows:

bash
cd Backend
python -m venv .venv
.venv\Scripts\activate

macOS/Linux:

bash
cd Backend
python -m venv .venv
source .venv/bin/activate
Install Dependencies
bash
pip install -r req.txt
4. Configure API Keys & Environment

Copy the example file and fill in your values (.env is git-ignored, never commit it):

bash
cp .env.example .env        # Windows: copy .env.example .env
env
# Google Gemini (REQUIRED for Bloom's level verification)
GEMINI_API_KEY=your_gemini_api_key_here

# JWT signing secret (REQUIRED, use a long random string)
JWT_SECRET_KEY=your_long_random_secret

# Gmail SMTP for password-reset emails (REQUIRED for forgot-password)
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_gmail_app_password

app.py reads all of these from the environment. The server will not start if JWT_SECRET_KEY is missing.

How to get the keys:

Key	Source	Steps
GEMINI_API_KEY	Google AI Studio	Sign in → Get API key → Create key
MAIL_PASSWORD	Google Account	Security → 2-Step Verification → App passwords
JWT_SECRET_KEY	Generate locally	Run python -c "import secrets; print(secrets.token_hex(32))"
5. Start the Backend Server
bash
python app.py

Server will be available at: http://127.0.0.1:5000

6. Set Up & Start the Frontend

Create a React app, copy the frontend files into src/ as shown in the structure below, then:

bash
npm install react-router-dom @mui/material @emotion/react @emotion/styled
npm start

Frontend will be available at: http://localhost:3000

7. Verify Installation
bash
# Backend is running if this returns {"error": "All fields are required"}
curl -X POST http://127.0.0.1:5000/auth/signup -H "Content-Type: application/json" -d "{}"

Open http://localhost:3000 and you should see the QP Generator login page.

Project Structure
Question_Paper-_Generator/
├── Backend/
│   ├── app.py                       # Flask app factory, config, blueprints
│   ├── req.txt                      # Python dependencies
│   ├── .env.example                 # Template for your .env file
│   ├── extensions.py                # db, mail, jwt instances
│   │
│   ├── models/
│   │   └── user.py                  # User model (password hashing, role)
│   │
│   ├── routes/                      # API Blueprints
│   │   ├── auth_routes.py           # Signup, login, forgot/reset password
│   │   ├── dashboard_routes.py      # Dashboard endpoints
│   │   ├── qb_routes.py             # Question bank upload
│   │   ├── template_routes.py       # Template upload
│   │   └── paper_routes.py          # Paper generation (core logic)
│   │
│   ├── utils/                       # Processing modules
│   │   ├── preprocessing.py         # Load & normalise question bank
│   │   ├── template_parser.py       # Parse template into {section: {BL: count}}
│   │   ├── gemini_client.py         # Gemini API wrapper
│   │   ├── llm_integration.py       # Batch Bloom's level classifier
│   │   ├── reportlab_generator.py   # PDF rendering
│   │   └── results_analyzer.py      # Confusion matrix, metrics, charts
│   │
│   └── static/
│       ├── uploads/                 # current_qb.xlsx, current_template.xlsx
│       └── generated/               # PDFs, ZIP, results/
│
└── Frontend/
    └── src/
        ├── App.js                   # Routes: / , /dashboard , /generate
        ├── App.css                  # Login page styles
        └── components/
            ├── LoginPage.js         # Login / Sign up
            ├── Dashboard.js         # Upload steps + navigation
            ├── UploadQB.js          # Question bank upload
            ├── UploadTemplate.js    # Template upload
            ├── GenerateQP.js        # Set count + generate + download
            └── LogoutButton.js

Folder names routes and utils must stay lowercase, because the Python imports are case-sensitive on Linux/macOS.

Core Components
Backend Modules
Module	Responsibility
preprocessing.py	Reads the question bank Excel, detects the question and BL columns, hashes each question to a unique ID
template_parser.py	Reads the template Excel and builds {SECTION: {BL: count}}
gemini_client.py	Calls Gemini (gemini-2.5-flash) using GEMINI_API_KEY
llm_integration.py	Sends all questions in one prompt, parses the JSON reply, maps K/C/Ap/An/Ev/Sy → BL1–BL6
reportlab_generator.py	Renders A4 PDFs with wrapped text, section headings, BL tags, page breaks and footer
results_analyzer.py	Builds the confusion matrix, accuracy/precision/recall/F1 and BL distribution chart
Generation Pipeline
Load the question bank and normalise BL tags
Verify BL for every question with Gemini
Parse the template
Build shuffled question pools per BL
Check feasibility (maximum sets possible)
Select questions per section and BL, with no repetition across sets
Render one PDF per set
Generate analytics and bundle everything into one ZIP
Bloom's Level Mapping
Gemini Label	Level	Meaning
K	BL1	Remember
C	BL2	Understand
Ap	BL3	Apply
An	BL4	Analyze
Ev	BL5	Evaluate
Sy	BL6	Create
Input File Formats
Question Bank (.xlsx / .xls)

Column names are auto-detected (case-insensitive):

Column (name contains)	Description
question	Question text
bl or bloom	Bloom's level, e.g. BL1 to BL6
Question	BL
Define normalization in DBMS.	BL1
Compare B-Tree and B+ Tree indexing.	BL4
Template (.xlsx / .xls)
Column	Accepted aliases	Description
Section	section name, section_name	e.g. Section A
BL	bloom, bloom level, bloom_level	e.g. BL2
Count	no of questions, number, no_of_questions	Questions required
Section	BL	Count
Section A	BL1	5
Section A	BL2	5
Section B	BL3	3
Section B	BL4	2
API Reference
Method	Endpoint	Description
POST	/auth/signup	Register (username, email, password)
POST	/auth/login	Returns access_token, role, username
POST	/auth/forgot-password	Emails a reset token
POST	/auth/reset-password	Sets a new password (token, password)
GET	/dashboard/me	Current user info (requires Authorization: Bearer <token>)
POST	/qb/upload/qb	Upload question bank (multipart, field file)
POST	/template/upload/template	Upload template (multipart, field file)
POST	/paper/generate-qp	Body: {"num_sets": 3, "verify_with_llm": true} → returns ZIP

Example: generate 3 sets

bash
curl -X POST http://127.0.0.1:5000/paper/generate-qp \
  -H "Content-Type: application/json" \
  -d '{"num_sets": 3, "verify_with_llm": true}' \
  --output QuestionPapers.zip

Output ZIP:

QuestionPapers.zip
├── QuestionPaper_Set1.pdf
├── QuestionPaper_Set2.pdf
├── QuestionPaper_Set3.pdf
└── results/
    ├── confusion_matrix.png
    ├── bl_distribution.png
    └── metrics.json
Key Features

✅ Template-Driven Generation: section-wise, BL-wise question counts from Excel ✅ LLM Bloom's Verification: Gemini re-classifies every question ✅ No Repetition: questions are never reused across sets ✅ Feasibility Check: clear error if the bank cannot support the requested sets ✅ Professional PDFs: A4 layout, section headings, BL tags, page footers ✅ Analytics Bundle: confusion matrix, metrics JSON, BL distribution graph ✅ Secure Access: JWT login, password hashing, MLRIT-only sign-up ✅ Password Recovery: reset token sent by email ✅ Structured Logging: console and backend.log

Troubleshooting
Module Not Found: routes / utils

Error: ModuleNotFoundError: No module named 'routes'
Solution: Run python app.py from inside the Backend/ folder, and make sure the folders are named in lowercase (routes, utils, models).

JWT Secret Missing

Error: RuntimeError: JWT_SECRET_KEY is not set
Solution: Create Backend/.env from .env.example and set JWT_SECRET_KEY.

Gemini API Not Available

Error: Gemini API not available or LLM failed – generation aborted
Solution: Add GEMINI_API_KEY to Backend/.env and restart the server. There is no fallback, so generation stops if the LLM call fails.

Upload Required

Error: Upload Question Bank and Template first
Solution: Upload both Excel files from the Dashboard before generating.

Not Enough Questions

Error: Requested N sets, but only M set(s) can be generated...
Solution: Add more questions for the BL levels the template needs, or reduce the number of sets. Counts are checked after Gemini re-labels the questions.

Server Not Reachable (Frontend)

Error: Server not reachable.
Solution: Confirm the backend is running on port 5000. The frontend URLs are set to http://127.0.0.1:5000.

Sign-Up Rejected

Error: Username must contain 'MLRIT' or Email must be official MLRIT email
Solution: Use a username containing MLRIT and an email ending in @mlrit.ac.in.

Password Reset Email Not Sent

Solution: Use a Gmail App Password (not your normal password) as MAIL_PASSWORD in .env.

Port Already in Use

Solution: Change the port in app.py (app.run(debug=True, port=5001)) and update the API URLs in the frontend files.

Configuration Reference
Variable	Required	Default	Description
GEMINI_API_KEY	✅ Yes	—	Gemini API key
JWT_SECRET_KEY	✅ Yes	—	Secret for signing login tokens
MAIL_USERNAME	✅ Yes	—	Gmail address used to send reset emails
MAIL_PASSWORD	✅ Yes	—	Gmail App Password
num_sets (request body)	❌ No	1	Number of sets to generate
verify_with_llm (request body)	❌ No	true	Verify Bloom's levels with Gemini

The user database defaults to SQLite (sqlite:///mlrit_users.db) and is created automatically on first run.

Integration Flow
Faculty signs up / logs in → frontend stores token, username, role in localStorage
Dashboard uploads the question bank → POST /qb/upload/qb
Dashboard uploads the template → POST /template/upload/template
Generate page calls POST /paper/generate-qp with num_sets
Backend returns QuestionPapers.zip → browser downloads it
Recommended .gitignore
gitignore
# Python
.venv/
venv/
__pycache__/
*.pyc
backend.log

# Secrets / data
.env
*.db
Backend/static/uploads/
Backend/static/generated/

# Node
node_modules/
build/
Future Improvements
Per-user storage for uploaded question banks and templates
JWT protection on upload and generate endpoints (the frontend will need to send the token)
Persistent, expiring password-reset tokens
Batching of Gemini requests for very large question banks
Paper header details (college, subject, date, marks)
DOCX export and question bank preview
License

This project is currently shared for academic and learning purposes. A license has not been added yet.

Support & Contribution
🐛 Issues: Report bugs on GitHub Issues
🤝 Contributing: Fork → Branch → Push → Pull Request
📧 Questions: Create a discussion on the repository

Made with ❤️ for faster, fairer question paper setting.
