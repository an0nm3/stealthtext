from fastapi import FastAPI, Request, Form
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os
from pathlib import Path

import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from humanizer import humanize_text

app = FastAPI(title="StealthText - AI Writing Bypass")

STATIC_DIR = Path(__file__).parent.parent / "static"
TEMPLATE_DIR = Path(__file__).parent / "templates"

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATE_DIR))

@app.get("/")
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/humanize")
async def api_humanize(text: str = Form(...)):
    if len(text) < 30:
        return JSONResponse({"success": False, "error": "Text must be at least 30 characters"}, status_code=400)
    if len(text) > 5000:
        return JSONResponse({"success": False, "error": "Text must be under 5000 characters"}, status_code=400)

    result = await humanize_text(text)
    return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
