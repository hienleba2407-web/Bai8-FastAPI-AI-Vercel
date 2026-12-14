import os

import requests
from dotenv import load_dotenv
from fastapi import BackgroundTasks, Depends, FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import Base, SessionLocal, engine, get_db
from models import Task

load_dotenv()

app = FastAPI(title="Bài 7: Background Tasks & UX")

# Tạo bảng summary_tasks nếu bảng chưa tồn tại
Base.metadata.create_all(bind=engine)

templates = Jinja2Templates(directory="templates")

LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-3.5-flash-lite")
LLM_API_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    f"{LLM_MODEL}:generateContent"
)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home_page(request: Request):
    """Hiển thị trang chủ có form nhập tài liệu."""
    return templates.TemplateResponse(
        request=request,
        name="summarize.html",
    )


@app.post("/", include_in_schema=False)
def create_task(
    background_tasks: BackgroundTasks,
    document_text: str = Form(...),
    db: Session = Depends(get_db),
):
    """Lưu task vào PostgreSQL rồi chuyển việc gọi Gemini sang chạy nền."""
    text = document_text.strip()

    if not text:
        return RedirectResponse("/", status_code=303)

    # 1. Lưu nội dung đầu vào và trạng thái running
    task = Task(input_text=text, status="running")
    db.add(task)
    db.commit()
    db.refresh(task)
    task_id = task.id

    # 2. Hàm chạy nền: gọi Gemini và cập nhật kết quả vào DB
    def run_task():
        prompt = (
            "Hãy tóm tắt tài liệu sau theo 3 phần: ý chính, kỹ thuật quan trọng, "
            "gợi ý trình bày.\n\n"
            f"Tài liệu:\n{text}"
        )

        payload = {
            "systemInstruction": {
                "parts": [
                    {
                        "text": (
                            "Bạn là trợ lý học tập. Ưu tiên tiếng Việt, ngắn gọn."
                        )
                    }
                ]
            },
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": prompt}],
                }
            ],
            "generationConfig": {
                "temperature": 0.4,
                "maxOutputTokens": 2048,
            },
        }

        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": LLM_API_KEY,
        }

        try:
            response = requests.post(
                LLM_API_URL,
                headers=headers,
                json=payload,
                timeout=90,
            )
            response.raise_for_status()

            candidates = response.json().get("candidates") or []
            parts = (
                candidates[0].get("content", {}).get("parts", [])
                if candidates
                else []
            )
            answer_parts = [
                part.get("text")
                for part in parts
                if part.get("text")
            ]
            result = "\n".join(answer_parts).strip()
            if not result:
                result = "Gemini không trả về nội dung."

            status = "done"

        except requests.exceptions.HTTPError as exc:
            # Lưu nội dung lỗi API để có thể xem trên trang trạng thái.
            detail = ""
            if exc.response is not None:
                detail = exc.response.text
            result = f"Lỗi HTTP khi gọi Gemini: {exc}\n{detail}"
            status = "failed"

        except Exception as exc:
            result = f"Lỗi khi gọi Gemini: {exc}"
            status = "failed"

        # 3. Request ban đầu đã kết thúc, vì vậy phải mở DB session riêng.
        with SessionLocal() as bg_db:
            task_record = bg_db.get(Task, task_id)
            if task_record:
                task_record.result_text = result
                task_record.status = status
                bg_db.commit()

    background_tasks.add_task(run_task)

    # Trả trang theo dõi ngay, không chờ Gemini xử lý xong.
    return RedirectResponse(
        f"/tasks/{task_id}",
        status_code=303,
    )


@app.get(
    "/tasks/{task_id}",
    response_class=HTMLResponse,
    include_in_schema=False,
)
def task_status_page(
    task_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    """Lấy trạng thái task và hiển thị kết quả."""
    task = db.get(Task, task_id)

    if not task:
        return RedirectResponse("/", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="task_status.html",
        context={"task": task},
    )
