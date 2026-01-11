from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, update
from app.api.deps import get_db, get_current_user
from app.models.task import Task
from app.celery_app import celery_app
from app.worker.tasks import execute_task

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("")
async def create_task(title: str, db=Depends(get_db), user=Depends(get_current_user)):
    task = Task(user_id=user.id, title=title, status="PENDING")
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return {"id": task.id, "title": task.title, "status": task.status}

@router.get("")
async def list_tasks(db=Depends(get_db), user=Depends(get_current_user)):
    q = await db.execute(select(Task).where(Task.user_id == user.id).order_by(Task.id.desc()))
    tasks = q.scalars().all()
    return [{"id": t.id, "title": t.title, "status": t.status, "job_id": t.celery_job_id} for t in tasks]

@router.get("/{task_id}")
async def get_task(task_id: int, db=Depends(get_db), user=Depends(get_current_user)):
    q = await db.execute(select(Task).where(Task.id == task_id, Task.user_id == user.id))
    t = q.scalar_one_or_none()
    if not t:
        raise HTTPException(404, "Task not found")
    return {"id": t.id, "title": t.title, "status": t.status, "job_id": t.celery_job_id, "result": t.result}

@router.post("/{task_id}/run")
async def run_task(task_id: int, db=Depends(get_db), user=Depends(get_current_user)):
    q = await db.execute(select(Task).where(Task.id == task_id, Task.user_id == user.id))
    t = q.scalar_one_or_none()
    if not t:
        raise HTTPException(404, "Task not found")

    job = execute_task.delay(task_id)  # celery enqueue

    await db.execute(
        update(Task).where(Task.id == task_id).values(celery_job_id=job.id, status="PENDING")
    )
    await db.commit()

    return {"task_id": task_id, "job_id": job.id, "status": "ENQUEUED"}

