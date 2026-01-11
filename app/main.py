from fastapi import FastAPI
from app import auth, tasks

app = FastAPI(title="Task Service")

app.include_router(auth.router)
app.include_router(tasks.router)

@app.get("/health")
async def health():
    return {"status": "ok"}
