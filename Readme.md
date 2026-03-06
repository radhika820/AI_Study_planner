📚 AI Study Planner

AI Study Planner is a full-stack web application that automatically generates a study schedule based on a student’s exam date, number of topics, and daily study hours.
The system helps students stay consistent by tracking topic completion, progress, and daily study streaks.
🚀 Features

User Authentication (Signup / Login using JWT)

Automatic Study Plan Generation

Topic Completion Tracking

Progress Calculation

Daily Study Streak Tracking

Interactive Dashboard UI
🛠 Tech Stack

Frontend

React

CSS

Backend

FastAPI

Python

Database

MySQL

SQLAlchemy ORM

Authentication

JWT Token Authentication
⚙️ How It Works

User signs up and logs in.

User enters:

Subject

Total topics

Daily study hours

Exam date

The system generates an optimized study schedule.

Users mark topics as completed.

The dashboard updates:

Progress percentage

Study streak

Completed topics.
▶️ How to Run the Project
Clone the repository
git clone https://github.com/radhika820/AI_Study_planner.git
cd ai-study-planner
Backend Setup

Create virtual environment

python -m venv venv
Activate environment

Mac / Linux

source venv/bin/activate

Install dependencies

pip install -r requirements.txt

Run backend

uvicorn app.main:app --reload
Frontend Setup
cd frontend
npm install
npm run dev
👩‍💻 Author

Radhika
Computer Science  Engineering Student