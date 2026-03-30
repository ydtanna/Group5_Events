from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from datetime import date

import data

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Pydantic Models ─────────────────────────────────────

class EventBase(BaseModel):
    title: str
    description: Optional[str] = ""
    date: Optional[str] = ""
    time: Optional[str] = ""
    country: Optional[str] = ""
    city: Optional[str] = ""
    venue: Optional[str] = ""
    capacity: Optional[int] = 0
    price: Optional[float] = 0.0
    status: Optional[str] = "Upcoming"
    category: Optional[str] = ""


class MemberBase(BaseModel):
    name: str
    email: str
    phone: Optional[str] = ""
    organisation: Optional[str] = ""
    memberSince: Optional[str] = ""


class RegistrationBase(BaseModel):
    eventId: int
    memberId: int
    status: Optional[str] = "Confirmed"


# ── Event Routes ────────────────────────────────────────

@app.get("/events")
def get_events():
    return data.read_events()


@app.get("/events/{event_id}")
def get_event(event_id: int):
    events = data.read_events()
    for event in events:
        if event["id"] == event_id:
            return event
    raise HTTPException(status_code=404, detail="Event not found")


@app.post("/events")
def create_event(event: EventBase):
    events = data.read_events()
    new_event = {"id": data.next_id(events), **event.model_dump()}
    events.append(new_event)
    data.write_events(events)
    return new_event


@app.put("/events/{event_id}")
def update_event(event_id: int, event: EventBase):
    events = data.read_events()
    for i, e in enumerate(events):
        if e["id"] == event_id:
            events[i] = {"id": event_id, **event.model_dump()}
            data.write_events(events)
            return events[i]
    raise HTTPException(status_code=404, detail="Event not found")


@app.delete("/events/{event_id}")
def delete_event(event_id: int):
    events = data.read_events()
    updated = [e for e in events if e["id"] != event_id]
    if len(updated) == len(events):
        raise HTTPException(status_code=404, detail="Event not found")
    data.write_events(updated)
    # Cascade: remove registrations for this event
    registrations = data.read_registrations()
    registrations = [r for r in registrations if r["eventId"] != event_id]
    data.write_registrations(registrations)
    return {"message": "Event deleted"}


# ── Member Routes ───────────────────────────────────────

@app.get("/members")
def get_members():
    return data.read_members()


@app.get("/members/{member_id}")
def get_member(member_id: int):
    members = data.read_members()
    for member in members:
        if member["id"] == member_id:
            return member
    raise HTTPException(status_code=404, detail="Member not found")


@app.post("/members")
def create_member(member: MemberBase):
    members = data.read_members()
    # Check email uniqueness
    for m in members:
        if m["email"] == member.email:
            raise HTTPException(status_code=400, detail="A member with this email already exists")
    new_member = {"id": data.next_id(members), **member.model_dump()}
    members.append(new_member)
    data.write_members(members)
    return new_member


@app.put("/members/{member_id}")
def update_member(member_id: int, member: MemberBase):
    members = data.read_members()
    for i, m in enumerate(members):
        if m["id"] == member_id:
            # Check email uniqueness against other members
            for other in members:
                if other["id"] != member_id and other["email"] == member.email:
                    raise HTTPException(status_code=400, detail="A member with this email already exists")
            members[i] = {"id": member_id, **member.model_dump()}
            data.write_members(members)
            return members[i]
    raise HTTPException(status_code=404, detail="Member not found")


@app.delete("/members/{member_id}")
def delete_member(member_id: int):
    members = data.read_members()
    updated = [m for m in members if m["id"] != member_id]
    if len(updated) == len(members):
        raise HTTPException(status_code=404, detail="Member not found")
    data.write_members(updated)
    # Cascade: remove registrations for this member
    registrations = data.read_registrations()
    registrations = [r for r in registrations if r["memberId"] != member_id]
    data.write_registrations(registrations)
    return {"message": "Member deleted"}


# ── Registration Routes ─────────────────────────────────

@app.get("/registrations")
def get_registrations():
    return data.read_registrations()


@app.get("/events/{event_id}/registrations")
def get_event_registrations(event_id: int):
    registrations = data.read_registrations()
    members = data.read_members()
    member_map = {m["id"]: m for m in members}
    result = []
    for r in registrations:
        if r["eventId"] == event_id:
            member = member_map.get(r["memberId"], {})
            result.append({
                **r,
                "memberName": member.get("name", "Unknown"),
                "memberEmail": member.get("email", ""),
            })
    return result


@app.get("/members/{member_id}/registrations")
def get_member_registrations(member_id: int):
    registrations = data.read_registrations()
    events = data.read_events()
    event_map = {e["id"]: e for e in events}
    result = []
    for r in registrations:
        if r["memberId"] == member_id:
            event = event_map.get(r["eventId"], {})
            result.append({
                **r,
                "eventTitle": event.get("title", "Unknown"),
                "eventDate": event.get("date", ""),
                "eventStatus": event.get("status", ""),
            })
    return result


@app.post("/registrations")
def create_registration(reg: RegistrationBase):
    # Validate event exists
    events = data.read_events()
    if not any(e["id"] == reg.eventId for e in events):
        raise HTTPException(status_code=404, detail="Event not found")
    # Validate member exists
    members = data.read_members()
    if not any(m["id"] == reg.memberId for m in members):
        raise HTTPException(status_code=404, detail="Member not found")
    # Check for duplicate registration
    registrations = data.read_registrations()
    for r in registrations:
        if r["eventId"] == reg.eventId and r["memberId"] == reg.memberId and r["status"] == "Confirmed":
            raise HTTPException(status_code=400, detail="Member is already registered for this event")
    new_reg = {
        "id": data.next_id(registrations),
        "eventId": reg.eventId,
        "memberId": reg.memberId,
        "registeredAt": str(date.today()),
        "status": reg.status or "Confirmed",
    }
    registrations.append(new_reg)
    data.write_registrations(registrations)
    return new_reg


@app.delete("/registrations/{reg_id}")
def delete_registration(reg_id: int):
    registrations = data.read_registrations()
    updated = [r for r in registrations if r["id"] != reg_id]
    if len(updated) == len(registrations):
        raise HTTPException(status_code=404, detail="Registration not found")
    data.write_registrations(updated)
    return {"message": "Registration deleted"}
