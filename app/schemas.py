from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str
from pydantic import BaseModel
from datetime import date

class StudyPlanCreate(BaseModel):
    subject: str
    exam_date: date
    total_topics: int
    daily_hours: int    