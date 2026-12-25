import json, logging, os, sys, time
from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel, Field
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

STUDENT = "Fouad Abubakar (20232022828)"

class JsonFormatter(logging.Formatter):
    def format(self, r):
        return json.dumps({"time": self.formatTime(r), "level": r.levelname.lower(),
                           "message": r.getMessage(), "student": STUDENT})

log = logging.getLogger("notes")
log.setLevel(logging.INFO)
handlers = [logging.StreamHandler(sys.stdout)]
if os.getenv("LOG_FILE"):
    handlers.append(logging.FileHandler(os.environ["LOG_FILE"]))
for h in handlers:
    h.setFormatter(JsonFormatter())
    log.addHandler(h)

REQUESTS = Counter("http_requests_total", "Requests", ["method", "path", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Response time", ["path"])
app = FastAPI(title=f"Notes API - {STUDENT}")
notes: dict[int, str] = {}

class Note(BaseModel):
    text: str = Field(min_length=1, max_length=500)

@app.middleware("http")
async def observe(request: Request, call_next):
    start = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
    except Exception as e:
        log.error(f"unhandled error: {e}")
        response = Response("Internal Server Error", status_code=500)
    route = request.scope.get("route")
    path = route.path if route else "unmatched"
    REQUESTS.labels(request.method, path, status).inc()
    LATENCY.labels(path).observe(time.perf_counter() - start)
    log.info(f"{request.method} {request.url.path} -> {status}")
    return response

@app.get("/health")
def health():
    return {"status": "ok", "student": STUDENT}

@app.get("/notes")
def list_notes():
    return notes

@app.post("/notes", status_code=201)
def add_note(note: Note):
    if note.text == "crash":  # deliberate error for the demo
        raise RuntimeError("simulated crash")
    note_id = len(notes) + 1
    notes[note_id] = note.text
    return {"id": note_id, "text": note.text}

@app.get("/notes/{note_id}")
def get_note(note_id: int):
    if note_id not in notes:
        log.warning(f"note {note_id} not found")
        raise HTTPException(404, "Note not found")
    return {"id": note_id, "text": notes[note_id]}

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
