
"""BriefReady: rule-based project analysis without an external API."""
import os
import re
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

ROOT = Path(__file__).parent
app = FastAPI(title="BriefReady")
calls = []

VAGUE = [
    "modern", "simple", "user-friendly", "attractive", "fast",
    "secure", "soon", "asap", "affordable", "high quality",
    "easy", "cheap", "better"
]

RULES = {
    "objective": ["aim", "goal", "objective", "purpose", "develop", "build"],
    "feature": ["provide", "include", "allow", "enable", "support"],
    "functional": ["login", "register", "search", "send", "upload", "monitor", "notify", "alert"],
    "audience": ["students", "customers", "users", "staff", "teachers", "farmers"],
    "deliverable": ["deliver", "report", "dashboard", "application", "website", "system"],
    "page": ["page", "screen", "module"],
    "timeline": ["deadline", "days", "weeks", "months", "date", "asap", "soon"],
    "budget": ["budget", "cost", "price", "rupees", "inr", "₹"],
    "constraint": ["must use", "only", "limited", "constraint", "platform"],
    "responsibility": ["client will", "team will", "responsible", "provided by"],
    "acceptance": ["testing", "approved", "acceptance", "success criteria"],
}

class Job(BaseModel):
    task: str
    data: str = Field(min_length=5, max_length=30000)


def sentences(text):
    return [
        s.strip(" \n\t-•")
        for s in re.split(r"(?<=[.!?])\s+|\n+", text)
        if len(s.strip()) > 3
    ]


def category(sentence):
    low = sentence.lower()
    for name, words in RULES.items():
        if any(w in low for w in words):
            return name
    return "feature"


def analyse(text):
    lines = sentences(text)
    items = []
    questions = []
    used = set()

    for line in lines:
        cat = category(line)
        low = line.lower()
        vague = next((w for w in VAGUE if w in low), None)

        status = "unclear" if vague else "confirmed"
        explanation = (
            f"The word '{vague}' is subjective. Ask the client for a measurable definition."
            if vague else
            "This information is stated in the supplied request. Verify it with the client."
        )

        items.append({
            "category": cat,
            "text": line,
            "status": status,
            "source": line,
            "explanation": explanation,
            "priority": "Medium"
        })

        if vague:
            questions.append({
                "text": f"Could you clarify what you mean by '{vague}' in: {line}",
                "priority": "High"
            })

    checks = [
        ("Project timeline", ["deadline", "days", "weeks", "months", "date"]),
        ("Budget", ["budget", "cost", "price", "₹", "inr"]),
        ("Target audience", ["students", "customers", "users", "staff", "farmers"]),
        ("Testing requirements", ["test", "testing"]),
        ("Acceptance criteria", ["acceptance", "approved", "success criteria"]),
        ("Technical requirements", ["python", "java", "arduino", "esp32", "database", "technology", "platform"]),
        ("Project responsibilities", ["responsible", "client will", "team will"]),
    ]

    missing = []
    for topic, keywords in checks:
        if not any(k in text.lower() for k in keywords):
            missing.append({
                "topic": topic,
                "explanation": f"The request does not clearly specify {topic.lower()}. Confirm this before starting.",
                "priority": "High" if topic in ("Project timeline", "Budget") else "Medium"
            })
            questions.append({
                "text": f"What are the requirements for {topic.lower()}?",
                "priority": "High" if topic in ("Project timeline", "Budget") else "Medium"
            })

    title = lines[0][:80] if lines else "Project brief"

    return {
        "title": title,
        "items": items,
        "missing": missing,
        "questions": questions,
        "contradictions": [],
        "risks": [
            {
                "risk": "Unclear requirements may cause rework.",
                "category": "Requirement",
                "level": "Medium",
                "likelihood": "Medium",
                "impact": "Changes to project scope or deliverables.",
                "basis": "Some requirements may need clarification.",
                "mitigation": "Confirm unclear requirements with the client."
            }
        ] if missing else [],
        "milestones": [
            {
                "name": "Requirement confirmation",
                "when": "To be confirmed",
                "deliverables": "Approved project requirements"
            },
            {
                "name": "Development and testing",
                "when": "To be confirmed",
                "deliverables": "Working project and test results"
            }
        ],
    }


def compare(data):
    match = re.search(r"New request:\s*(.*)", data, re.S | re.I)
    new_text = match.group(1).strip() if match else data
    lines = sentences(new_text)

    return {
        "changes": [
            {
                "source": line,
                "type": "Needs clarification",
                "timeline": "To be confirmed",
                "budget": "To be confirmed",
                "explanation": (
                    "Rule-based comparison cannot confirm whether this is "
                    "within the agreed scope. Review it against the original requirements."
                )
            }
            for line in lines
        ]
    }


@app.get("/")
def home():
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/api/health")
def health():
    return {
        "ok": True,
        "ai_configured": False,
        "offline_analysis": True
    }


@app.post("/api/ai")
async def run(job: Job):
    if job.task not in ("analyse", "compare"):
        raise HTTPException(422, "Unknown task")

    now = time.time()
    calls[:] = [t for t in calls if now - t < 86400]

    if len(calls) >= int(os.getenv("DAILY_LIMIT", "200")):
        raise HTTPException(429, "Daily limit reached")

    calls.append(now)

    try:
        if job.task == "analyse":
            match = re.search(
                r"<request>\s*(.*?)\s*</request>",
                job.data,
                re.S
            )
            text = match.group(1) if match else job.data
            return analyse(text)

        return compare(job.data)

    except Exception:
        raise HTTPException(500, "Analysis failed. Please try again.")
        
