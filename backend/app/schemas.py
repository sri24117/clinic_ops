from typing import Optional

from pydantic import BaseModel, Field


class MockMessage(BaseModel):
    clinic_id: int
    patient_name: str = Field(default="Patient", min_length=1)
    patient_phone: str = Field(default="+919876543210", min_length=6)
    message: str = Field(min_length=1)


class AppointmentCreate(BaseModel):
    clinic_id: int
    patient_name: str
    patient_phone: str
    scheduled_at: str
    complaint: str = ""
    source: str = "dashboard"


class ClinicCreate(BaseModel):
    name: str = Field(min_length=2)
    owner_name: str = Field(min_length=2)
    doctor_name: str = Field(min_length=2)
    phone: str = Field(min_length=6)
    area: str = Field(min_length=2)
    address: str = ""
    consultation_fee: int = Field(default=300, ge=0)
    open_time: str = "10:00"
    close_time: str = "20:00"
    break_start: str = "13:00"
    break_end: str = "16:00"
    closed_days: str = "Sunday"
    slot_duration: int = Field(default=15, ge=5, le=60)
    languages: str = "English, Telugu"
    plan: str = "Starter"


class ClinicUpdate(BaseModel):
    name: Optional[str] = None
    owner_name: Optional[str] = None
    doctor_name: Optional[str] = None
    phone: Optional[str] = None
    area: Optional[str] = None
    address: Optional[str] = None
    consultation_fee: Optional[int] = Field(default=None, ge=0)
    open_time: Optional[str] = None
    close_time: Optional[str] = None
    break_start: Optional[str] = None
    break_end: Optional[str] = None
    closed_days: Optional[str] = None
    slot_duration: Optional[int] = Field(default=None, ge=5, le=60)
    languages: Optional[str] = None
    plan: Optional[str] = None
    bot_status: Optional[str] = None


class SlotConfig(BaseModel):
    open_time: str
    close_time: str
    break_start: str
    break_end: str
    closed_days: str = "Sunday"
    slot_duration: int = Field(default=15, ge=5, le=60)


class FaqCreate(BaseModel):
    clinic_id: int
    question: str = Field(min_length=2)
    answer: str = Field(min_length=2)
    category: str = "General"


class AppointmentUpdate(BaseModel):
    status: Optional[str] = None
    scheduled_at: Optional[str] = None
    complaint: Optional[str] = None


class AuthLogin(BaseModel):
    password: str = Field(min_length=1)


class PasswordChange(BaseModel):
    current_password: str = Field(min_length=1)
    new_password: str = Field(min_length=8)
