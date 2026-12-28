
import os
import psycopg
from psycopg.rows import dict_row
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Literal

app = FastAPI(title="TicketOps")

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
DATABASE_URL = os.getenv("DATABASE_URL")


# 1. AUTOMATIC PRIORITY RECOMMENDATION

def recommend_priority(title: str, description: str) -> str:
    text = f"{title} {description}".lower()

    # P1: Critical production or security incidents
    if (
        any(word in text for word in [
            "production",
            "system outage",
            "service unavailable",
            "security breach",
            "data breach"
        ])
        and any(word in text for word in [
            "down",
            "outage",
            "unavailable",
            "breach",
            "critical"
        ])
    ):
        return "P1"

    # P2: Major access or application issues
    if any(word in text for word in [
        "cannot access",
        "not working",
        "crashing",
        "connection timeout",
        "vpn issue"
    ]):
        return "P2"

    # P3: Performance-related issues
    if any(word in text for word in [
        "slow",
        "overheating",
        "performance issue"
    ]):
        return "P3"

    return "P4"


# 2. AUTOMATIC CATEGORY CLASSIFICATION

def recommend_category(title: str, description: str) -> str:
    text = f"{title} {description}".lower()

    if any(word in text for word in [
        "phishing",
        "suspicious email",
        "malware",
        "security breach",
        "data breach"
    ]):
        return "Security"

    if any(word in text for word in [
        "vpn",
        "network",
        "wifi",
        "internet",
        "connection timeout"
    ]):
        return "Network"

    if any(word in text for word in [
        "gitlab",
        "access denied",
        "permission",
        "login",
        "unauthorized",
        "403"
    ]):
        return "Access"

    if any(word in text for word in [
        "laptop",
        "keyboard",
        "mouse",
        "overheating",
        "hardware",
        "battery"
    ]):
        return "Hardware"

    if any(word in text for word in [
        "application",
        "software",
        "crashing",
        "app error",
        "installation"
    ]):
        return "Software"

    return "uncategorized"


# 3. DATABASE CONNECTION

def get_connection():
    return psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row
    )


# 4. REQUEST MODELS

class Ticket(BaseModel):
    title: str
    description: str


class StatusUpdate(BaseModel):
    status: Literal[
        "open",
        "in_progress",
        "resolved",
        "closed"
    ]


class PriorityUpdate(BaseModel):
    priority: Literal["P1", "P2", "P3", "P4"]


# 5. DATABASE TABLE CREATION

@app.on_event("startup")
def create_table():
    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                CREATE TABLE IF NOT EXISTS tickets (
                    id SERIAL PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    description TEXT NOT NULL,
                    status VARCHAR(50) DEFAULT 'open',
                    category VARCHAR(50) DEFAULT 'uncategorized',
                    priority VARCHAR(2) DEFAULT 'P3'
                )
            """)

            cur.execute("""
                ALTER TABLE tickets
                ADD COLUMN IF NOT EXISTS category
                VARCHAR(50) DEFAULT 'uncategorized'
            """)

            cur.execute("""
                ALTER TABLE tickets
                ADD COLUMN IF NOT EXISTS priority
                VARCHAR(2) DEFAULT 'P3'
            """)


# 6. HEALTH CHECK

@app.get("/health")
def health_check():
    return {"status": "ok"}


# 7. CREATE A TICKET WITH AUTOMATIC TRIAGE

@app.post("/tickets")
def create_ticket(ticket: Ticket):

    category = recommend_category(
        ticket.title,
        ticket.description
    )

    priority = recommend_priority(
        ticket.title,
        ticket.description
    )

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                INSERT INTO tickets
                (title, description, category, priority)
                VALUES (%s, %s, %s, %s)
                RETURNING *
            """, (
                ticket.title,
                ticket.description,
                category,
                priority
            ))

            new_ticket = cur.fetchone()

    return new_ticket


# 8. GET ALL TICKETS

@app.get("/tickets")
def get_tickets():

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT * FROM tickets
                ORDER BY id
            """)

            tickets = cur.fetchall()

    return tickets


# 9. FILTER TICKETS BY CATEGORY

@app.get("/tickets/category/{category}")
def get_tickets_by_category(category: str):

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT * FROM tickets
                WHERE LOWER(category) = LOWER(%s)
                ORDER BY id
            """, (category,))

            tickets = cur.fetchall()

    return tickets


# 10. FILTER TICKETS BY PRIORITY

@app.get("/tickets/priority/{priority}")
def get_tickets_by_priority(priority: str):

    if priority.upper() not in ["P1", "P2", "P3", "P4"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid priority. Use P1, P2, P3 or P4."
        )

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT * FROM tickets
                WHERE UPPER(priority) = UPPER(%s)
                ORDER BY id
            """, (priority,))

            tickets = cur.fetchall()

    return tickets


# 11. GET TICKET BY ID

@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: int):

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT * FROM tickets
                WHERE id = %s
            """, (ticket_id,))

            ticket = cur.fetchone()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return ticket


# 12. UPDATE TICKET STATUS

@app.patch("/tickets/{ticket_id}/status")
def update_status(ticket_id: int, update: StatusUpdate):

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE tickets
                SET status = %s
                WHERE id = %s
                RETURNING *
            """, (update.status, ticket_id))

            ticket = cur.fetchone()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return ticket


# 13. MANUALLY UPDATE PRIORITY

@app.patch("/tickets/{ticket_id}/priority")
def update_priority(ticket_id: int, update: PriorityUpdate):

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE tickets
                SET priority = %s
                WHERE id = %s
                RETURNING *
            """, (update.priority, ticket_id))

            ticket = cur.fetchone()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return ticket


# 14. DELETE A TICKET

@app.delete("/tickets/{ticket_id}")
def delete_ticket(ticket_id: int):

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                DELETE FROM tickets
                WHERE id = %s
                RETURNING id
            """, (ticket_id,))

            deleted_ticket = cur.fetchone()

    if deleted_ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return {
        "message": "Ticket deleted successfully",
        "id": deleted_ticket["id"]
    }
