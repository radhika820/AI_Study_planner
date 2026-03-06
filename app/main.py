from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified
from datetime import date, timedelta

from app.database import engine, SessionLocal
from app import models
from app.models import StudyPlan
from app.schemas import UserCreate, StudyPlanCreate
from app.auth import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)

# -----------------------------
# Create database tables
# -----------------------------
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# -----------------------------
# CORS FIX (IMPORTANT)
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


# -----------------------------
# Database Dependency
# -----------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -----------------------------
# Token Verification
# -----------------------------
def verify_token(token: str = Depends(oauth2_scheme)):
    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return payload.get("sub")


# -----------------------------
# Root
# -----------------------------
@app.get("/")
def root():
    return {"message": "Study Intelligence API is running 🚀"}


# -----------------------------
# Signup
# -----------------------------
@app.post("/signup")
def signup(user: UserCreate, db: Session = Depends(get_db)):

    existing_user = db.query(models.User).filter(
        models.User.email == user.email
    ).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = models.User(
        email=user.email,
        hashed_password=hash_password(user.password),
        role="user",
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User created successfully"}


# -----------------------------
# Login
# -----------------------------
@app.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):

    db_user = db.query(models.User).filter(
        models.User.email == form_data.username
    ).first()

    if not db_user or not verify_password(
        form_data.password, db_user.hashed_password
    ):
        raise HTTPException(status_code=400, detail="Invalid credentials")

    access_token = create_access_token({"sub": db_user.email})

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }


# -----------------------------
# Current User
# -----------------------------
@app.get("/me")
def get_current_user(
    current_user: str = Depends(verify_token),
    db: Session = Depends(get_db),
):
    user = db.query(models.User).filter(
        models.User.email == current_user
    ).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "id": user.id,
        "email": user.email,
        "role": user.role,
    }


# -----------------------------
# Generate Study Plan
# -----------------------------
@app.post("/generate-plan")
def generate_plan(
    plan_data: StudyPlanCreate,
    current_user: str = Depends(verify_token),
    db: Session = Depends(get_db),
):

    user = db.query(models.User).filter(
        models.User.email == current_user
    ).first()

    existing_plan = db.query(StudyPlan).filter(
        StudyPlan.user_id == user.id,
        StudyPlan.is_active == True,
    ).first()

    if existing_plan:
        existing_plan.is_active = False
        db.commit()

    today = date.today()
    days_left = (plan_data.exam_date - today).days

    if days_left <= 0:
        raise HTTPException(status_code=400, detail="Exam date must be in future")

    revision_days = max(1, int(days_left * 0.2))
    mock_test_days = 1
    study_days = days_left - revision_days - mock_test_days

    if study_days <= 0:
        raise HTTPException(status_code=400, detail="Not enough days")

    topics_per_day = max(1, plan_data.total_topics // study_days)

    plan_schedule = []
    topic_counter = 1

    # Study phase
    for i in range(study_days):

        if topic_counter > plan_data.total_topics:
            break

        topics_for_day = []

        for _ in range(topics_per_day):

            if topic_counter > plan_data.total_topics:
                break

            topics_for_day.append({
                "title": f"Topic {topic_counter}",
                "completed": False
            })

            topic_counter += 1

        plan_schedule.append({
            "day": str(today + timedelta(days=i)),
            "topics": topics_for_day
        })

    # Revision phase
    for i in range(revision_days):
        plan_schedule.append({
            "day": str(today + timedelta(days=study_days + i)),
            "topics": [
                {
                    "title": "Revision & Weak Area Practice",
                    "completed": False
                }
            ]
        })

    # Mock test day
    plan_schedule.append({
        "day": str(plan_data.exam_date - timedelta(days=1)),
        "topics": [
            {
                "title": "Full Mock Test + Analysis",
                "completed": False
            }
        ]
    })

    new_plan = StudyPlan(
        subject=plan_data.subject,
        exam_date=plan_data.exam_date,
        total_topics=plan_data.total_topics,
        daily_hours=plan_data.daily_hours,
        generated_plan=plan_schedule,
        user_id=user.id,
        is_active=True,
    )

    db.add(new_plan)
    db.commit()
    db.refresh(new_plan)

    return {
        "message": "Study plan generated successfully",
        "days_left": days_left,
        "plan": plan_schedule,
    }


# -----------------------------
# Get Active Plan
# -----------------------------
@app.get("/active-plan")
def get_active_plan(
    current_user: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(
        models.User.email == current_user
    ).first()

    active_plan = db.query(StudyPlan).filter(
        StudyPlan.user_id == user.id,
        StudyPlan.is_active == True
    ).first()

    if not active_plan:
        raise HTTPException(
            status_code=404,
            detail="No active plan found"
        )

    return active_plan
@app.patch("/update-topic")
def update_topic(
    day_index: int,
    topic_index: int,
    current_user: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(
        models.User.email == current_user
    ).first()

    active_plan = db.query(StudyPlan).filter(
        StudyPlan.user_id == user.id,
        StudyPlan.is_active == True
    ).first()

    if not active_plan:
        raise HTTPException(status_code=404, detail="No active plan")

    plan_data = active_plan.generated_plan

    try:
        topic = plan_data[day_index]["topics"][topic_index]
        topic["completed"] = not topic["completed"]
    except:
        raise HTTPException(status_code=400, detail="Invalid index")

    # Save JSON change
    active_plan.generated_plan = plan_data
    flag_modified(active_plan, "generated_plan")

    # -----------------------------
    # STREAK LOGIC
    # -----------------------------
    today = date.today()

    if topic["completed"]:   # only count when marking complete

        if not user.last_completed_date:
            user.streak_count = 1
            user.last_completed_date = today

        elif user.last_completed_date == today:
            pass

        elif user.last_completed_date == today - timedelta(days=1):
            user.streak_count += 1
            user.last_completed_date = today

        else:
            user.streak_count = 1
            user.last_completed_date = today

    db.commit()
    db.refresh(active_plan)

    return {
        "message": "Topic updated",
        "streak": user.streak_count
    }