# Student Study Tracker & Planner

A beginner-friendly full-stack Flask application for tracking study sessions and planning tasks, featuring a clean dashboard UI, SQLite database, Docker support, and GitHub Actions CI.

## Features

### Study Tracker
- Add study sessions
- View total study hours
- View most studied subject
- Track progress toward a 100-hour goal
- Delete individual sessions
- Clear all sessions

### Study Planner
- Add study tasks with subject and due date
- View all planned tasks
- Mark tasks as Done
- Delete tasks

### General
- Interactive dashboard UI (HTML + CSS)
- SQLite database for persistent storage
- Docker containerization
- GitHub Actions CI for automated checks

---

## Tech Stack

- Python
- Flask
- SQLite
- HTML
- CSS
- Docker
- GitHub Actions

---

## Project Structure

```bash
student-study-tracker-api/
├── app.py
├── requirements.txt
├── Dockerfile
├── README.md
├── .gitignore
├── static/
│   └── style.css
├── templates/
│   └── index.html
└── .github/
    └── workflows/
        └── ci.yml 

```


## API Endpoints
Study Sessions
POST /add-session

Add a new study session.

{
  "subject": "Math",
  "hours": 2.5
}
GET /sessions

Return all sessions.

DELETE /delete-session/<id>

Delete a specific session.

DELETE /clear-sessions

Delete all sessions.

Study Planner
POST /add-plan

Add a study plan.

{
  "title": "Finish chapter 3",
  "subject": "Physics",
  "due_date": "2026-05-10"
}
GET /plans

Return all study plans.

PUT /mark-plan-done/<id>

Mark a plan as done.

DELETE /delete-plan/<id>

Delete a plan.

Statistics
GET /stats

Return:

total study hours
most studied subject
GET /progress

Return progress percentage toward the study goal.

Run Locally
1. Clone the repository
git clone https://github.com/YOUR_USERNAME/student-study-tracker-api.git
cd student-study-tracker-api
2. Create virtual environment

Windows

python -m venv venv
venv\Scripts\activate

Linux/macOS

python3 -m venv venv
source venv/bin/activate
3. Install dependencies
pip install -r requirements.txt
4. Run the app
python app.py

Open in browser:

http://127.0.0.1:5000
Run with Docker
Build image
docker build -t study-tracker-api .
Run container
docker run -p 5000:5000 study-tracker-api

Open:

http://127.0.0.1:5000
CI (GitHub Actions)

This project uses GitHub Actions to:

install dependencies
run a basic Python syntax check on every push    

## Future Improvements
Add authentication
Add charts
Use Docker volumes
Deploy online