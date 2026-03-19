from fastapi import FastAPI, APIRouter, HTTPException, Depends, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
from jose import jwt, JWTError
from passlib.context import CryptContext

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

JWT_SECRET = os.environ.get('JWT_SECRET', 'probook-secret-key-change-in-prod')
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_HOURS = 24

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

app = FastAPI()
api_router = APIRouter(prefix="/api")

# --- Models ---
class UserCreate(BaseModel):
    email: str
    password: str
    name: str

class UserLogin(BaseModel):
    email: str
    password: str

class ServiceCreate(BaseModel):
    name: str
    description: str = ""
    duration: int = 30
    price: float = 0
    buffer_time: int = 10
    is_active: bool = True
    color: str = "#6366f1"

class ServiceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    duration: Optional[int] = None
    price: Optional[float] = None
    buffer_time: Optional[int] = None
    is_active: Optional[bool] = None
    color: Optional[str] = None

class AppointmentCreate(BaseModel):
    service_id: str
    customer_name: str
    customer_email: str
    customer_phone: str = ""
    date: str
    start_time: str
    notes: str = ""

class AppointmentUpdate(BaseModel):
    date: Optional[str] = None
    start_time: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[str] = None

class StatusUpdate(BaseModel):
    status: str

class SettingsUpdate(BaseModel):
    business_name: Optional[str] = None
    business_description: Optional[str] = None
    working_hours: Optional[dict] = None
    widget_config: Optional[dict] = None

class BookingCreate(BaseModel):
    service_id: str
    customer_name: str
    customer_email: str
    customer_phone: str = ""
    date: str
    start_time: str
    notes: str = ""

# --- Helpers ---
def create_token(user_id: str, email: str):
    payload = {
        "sub": user_id,
        "email": email,
        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRE_HOURS)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
        user = await db.users.find_one({"id": user_id}, {"_id": 0, "password_hash": 0})
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

def compute_end_time(start_time: str, duration: int) -> str:
    h, m = map(int, start_time.split(":"))
    total = h * 60 + m + duration
    return f"{total // 60:02d}:{total % 60:02d}"

DEFAULT_WORKING_HOURS = {
    "monday": {"start": "09:00", "end": "17:00", "enabled": True},
    "tuesday": {"start": "09:00", "end": "17:00", "enabled": True},
    "wednesday": {"start": "09:00", "end": "17:00", "enabled": True},
    "thursday": {"start": "09:00", "end": "17:00", "enabled": True},
    "friday": {"start": "09:00", "end": "17:00", "enabled": True},
    "saturday": {"start": "10:00", "end": "14:00", "enabled": False},
    "sunday": {"start": "10:00", "end": "14:00", "enabled": False},
}

DEFAULT_WIDGET_CONFIG = {
    "primary_color": "#6366f1",
    "accent_color": "#8b5cf6",
    "border_radius": "0.75rem",
}

# --- Auth ---
@api_router.post("/auth/register")
async def register(data: UserCreate):
    existing = await db.users.find_one({"email": data.email}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = {
        "id": str(uuid.uuid4()),
        "email": data.email,
        "password_hash": pwd_context.hash(data.password),
        "name": data.name,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.users.insert_one(user)
    token = create_token(user["id"], user["email"])
    return {"token": token, "user": {"id": user["id"], "email": user["email"], "name": user["name"]}}

@api_router.post("/auth/login")
async def login(data: UserLogin):
    user = await db.users.find_one({"email": data.email}, {"_id": 0})
    if not user or not pwd_context.verify(data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_token(user["id"], user["email"])
    return {"token": token, "user": {"id": user["id"], "email": user["email"], "name": user["name"]}}

@api_router.get("/auth/me")
async def get_me(user=Depends(get_current_user)):
    return user

# --- Services ---
@api_router.get("/services")
async def get_services(user=Depends(get_current_user)):
    return await db.services.find({}, {"_id": 0}).to_list(100)

@api_router.post("/services")
async def create_service(data: ServiceCreate, user=Depends(get_current_user)):
    service = {"id": str(uuid.uuid4()), **data.model_dump(), "created_at": datetime.now(timezone.utc).isoformat()}
    await db.services.insert_one(service)
    return await db.services.find_one({"id": service["id"]}, {"_id": 0})

@api_router.get("/services/{service_id}")
async def get_service(service_id: str, user=Depends(get_current_user)):
    svc = await db.services.find_one({"id": service_id}, {"_id": 0})
    if not svc:
        raise HTTPException(status_code=404, detail="Service not found")
    return svc

@api_router.put("/services/{service_id}")
async def update_service(service_id: str, data: ServiceUpdate, user=Depends(get_current_user)):
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    result = await db.services.update_one({"id": service_id}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Service not found")
    return await db.services.find_one({"id": service_id}, {"_id": 0})

@api_router.delete("/services/{service_id}")
async def delete_service(service_id: str, user=Depends(get_current_user)):
    result = await db.services.delete_one({"id": service_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Service not found")
    return {"message": "Service deleted"}

# --- Appointments ---
@api_router.get("/appointments")
async def get_appointments(
    status: Optional[str] = None,
    date: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    user=Depends(get_current_user),
):
    query = {}
    if status:
        query["status"] = status
    if date:
        query["date"] = date
    elif date_from and date_to:
        query["date"] = {"$gte": date_from, "$lte": date_to}
    return await db.appointments.find(query, {"_id": 0}).sort([("date", 1), ("start_time", 1)]).to_list(500)

@api_router.post("/appointments")
async def create_appointment(data: AppointmentCreate, user=Depends(get_current_user)):
    service = await db.services.find_one({"id": data.service_id}, {"_id": 0})
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    end_time = compute_end_time(data.start_time, service["duration"])
    appointment = {
        "id": str(uuid.uuid4()),
        "service_id": data.service_id,
        "service_name": service["name"],
        "service_color": service.get("color", "#6366f1"),
        "duration": service["duration"],
        "customer_name": data.customer_name,
        "customer_email": data.customer_email,
        "customer_phone": data.customer_phone,
        "date": data.date,
        "start_time": data.start_time,
        "end_time": end_time,
        "status": "confirmed",
        "notes": data.notes,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.appointments.insert_one(appointment)
    return await db.appointments.find_one({"id": appointment["id"]}, {"_id": 0})

@api_router.put("/appointments/{appointment_id}")
async def update_appointment(appointment_id: str, data: AppointmentUpdate, user=Depends(get_current_user)):
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    if "start_time" in update_data:
        apt = await db.appointments.find_one({"id": appointment_id}, {"_id": 0})
        if apt:
            update_data["end_time"] = compute_end_time(update_data["start_time"], apt["duration"])
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    result = await db.appointments.update_one({"id": appointment_id}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return await db.appointments.find_one({"id": appointment_id}, {"_id": 0})

@api_router.delete("/appointments/{appointment_id}")
async def delete_appointment(appointment_id: str, user=Depends(get_current_user)):
    result = await db.appointments.delete_one({"id": appointment_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return {"message": "Appointment deleted"}

@api_router.patch("/appointments/{appointment_id}/status")
async def update_appointment_status(appointment_id: str, data: StatusUpdate, user=Depends(get_current_user)):
    if data.status not in ["confirmed", "pending", "cancelled"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    result = await db.appointments.update_one({"id": appointment_id}, {"$set": {"status": data.status}})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return await db.appointments.find_one({"id": appointment_id}, {"_id": 0})

# --- Settings ---
@api_router.get("/settings")
async def get_settings(user=Depends(get_current_user)):
    settings = await db.settings.find_one({}, {"_id": 0})
    if not settings:
        settings = {
            "id": "default",
            "business_name": "My Business",
            "business_description": "",
            "working_hours": DEFAULT_WORKING_HOURS,
            "widget_config": DEFAULT_WIDGET_CONFIG,
        }
        await db.settings.insert_one(settings)
        return await db.settings.find_one({"id": "default"}, {"_id": 0})
    return settings

@api_router.put("/settings")
async def update_settings(data: SettingsUpdate, user=Depends(get_current_user)):
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    existing = await db.settings.find_one({}, {"_id": 0})
    if not existing:
        default = {"id": "default", "business_name": "My Business", "business_description": "", "working_hours": DEFAULT_WORKING_HOURS, "widget_config": DEFAULT_WIDGET_CONFIG}
        await db.settings.insert_one(default)
    await db.settings.update_one({"id": "default"}, {"$set": update_data})
    return await db.settings.find_one({"id": "default"}, {"_id": 0})

# --- Widget (Public, no auth) ---
@api_router.get("/widget/services")
async def get_widget_services():
    return await db.services.find({"is_active": True}, {"_id": 0}).to_list(100)

@api_router.get("/widget/settings")
async def get_widget_settings():
    settings = await db.settings.find_one({}, {"_id": 0})
    if not settings:
        return {"business_name": "My Business", "business_description": "", "working_hours": DEFAULT_WORKING_HOURS, "widget_config": DEFAULT_WIDGET_CONFIG}
    return settings

@api_router.get("/widget/slots")
async def get_available_slots(service_id: str = Query(...), date: str = Query(...)):
    service = await db.services.find_one({"id": service_id, "is_active": True}, {"_id": 0})
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    settings = await db.settings.find_one({}, {"_id": 0})
    working_hours = (settings or {}).get("working_hours", DEFAULT_WORKING_HOURS)

    d = datetime.strptime(date, "%Y-%m-%d")
    day_name = d.strftime("%A").lower()
    day_hours = working_hours.get(day_name)
    if not day_hours or not day_hours.get("enabled"):
        return []

    duration = service["duration"]
    buffer = service.get("buffer_time", 0)
    slot_interval = duration + buffer

    sh, sm = map(int, day_hours["start"].split(":"))
    eh, em = map(int, day_hours["end"].split(":"))
    start_min = sh * 60 + sm
    end_min = eh * 60 + em

    existing = await db.appointments.find(
        {"date": date, "status": {"$ne": "cancelled"}}, {"_id": 0, "start_time": 1, "end_time": 1}
    ).to_list(100)

    booked = []
    for apt in existing:
        s = int(apt["start_time"][:2]) * 60 + int(apt["start_time"][3:])
        e = int(apt["end_time"][:2]) * 60 + int(apt["end_time"][3:])
        booked.append((s, e))

    slots = []
    cur = start_min
    while cur + duration <= end_min:
        slot_end = cur + duration
        available = all(not (cur < be and slot_end > bs) for bs, be in booked)
        slots.append({"time": f"{cur // 60:02d}:{cur % 60:02d}", "available": available})
        cur += slot_interval
    return slots

@api_router.post("/widget/book")
async def create_booking(data: BookingCreate):
    service = await db.services.find_one({"id": data.service_id, "is_active": True}, {"_id": 0})
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    end_time = compute_end_time(data.start_time, service["duration"])
    ns = int(data.start_time[:2]) * 60 + int(data.start_time[3:])
    ne = int(end_time[:2]) * 60 + int(end_time[3:])

    existing = await db.appointments.find(
        {"date": data.date, "status": {"$ne": "cancelled"}}, {"_id": 0, "start_time": 1, "end_time": 1}
    ).to_list(100)

    for apt in existing:
        s = int(apt["start_time"][:2]) * 60 + int(apt["start_time"][3:])
        e = int(apt["end_time"][:2]) * 60 + int(apt["end_time"][3:])
        if ns < e and ne > s:
            raise HTTPException(status_code=409, detail="Time slot is no longer available")

    appointment = {
        "id": str(uuid.uuid4()),
        "service_id": data.service_id,
        "service_name": service["name"],
        "service_color": service.get("color", "#6366f1"),
        "duration": service["duration"],
        "customer_name": data.customer_name,
        "customer_email": data.customer_email,
        "customer_phone": data.customer_phone,
        "date": data.date,
        "start_time": data.start_time,
        "end_time": end_time,
        "status": "confirmed",
        "notes": data.notes,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.appointments.insert_one(appointment)
    return await db.appointments.find_one({"id": appointment["id"]}, {"_id": 0})

# --- Dashboard ---
@api_router.get("/dashboard/stats")
async def get_dashboard_stats(user=Depends(get_current_user)):
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    total_appointments = await db.appointments.count_documents({})
    today_appointments = await db.appointments.count_documents({"date": today})
    pending_appointments = await db.appointments.count_documents({"status": "pending"})
    total_services = await db.services.count_documents({})
    todays_list = await db.appointments.find({"date": today}, {"_id": 0}).sort("start_time", 1).to_list(50)
    upcoming = await db.appointments.find(
        {"date": {"$gte": today}, "status": {"$ne": "cancelled"}}, {"_id": 0}
    ).sort([("date", 1), ("start_time", 1)]).to_list(10)
    return {
        "total_appointments": total_appointments,
        "today_appointments": today_appointments,
        "pending_appointments": pending_appointments,
        "total_services": total_services,
        "todays_list": todays_list,
        "upcoming": upcoming,
    }

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get("CORS_ORIGINS", "*").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
