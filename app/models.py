from sqlalchemy import Column, Integer, String, Date, Boolean, ForeignKey
from sqlalchemy.dialects.mysql import JSON
from sqlalchemy.orm import relationship
from app.database import Base
from sqlalchemy import Column, Integer, String, Date
from datetime import date


# -----------------------
# User Model
# -----------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True)
    hashed_password = Column(String(255))
    role = Column(String(50), default="user")

    plans = relationship("StudyPlan", back_populates="user")
     # 🔥 ADD THESE
    streak_count = Column(Integer, default=0)
    last_completed_date = Column(Date, nullable=True)


# -----------------------
# Study Plan Model
# -----------------------
class StudyPlan(Base):
    __tablename__ = "study_plans"

    id = Column(Integer, primary_key=True, index=True)

    subject = Column(String(255))
    exam_date = Column(Date)
    daily_hours = Column(Integer)
    total_topics = Column(Integer)

    generated_plan = Column(JSON)   # IMPORTANT: properly indented

    is_active = Column(Boolean, default=True)

    user_id = Column(Integer, ForeignKey("users.id"))

    user = relationship("User", back_populates="plans")