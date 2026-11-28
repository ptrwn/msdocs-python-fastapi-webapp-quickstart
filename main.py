import math
import os
import time

import uvicorn
from fastapi import FastAPI, Form, Request, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    print("Request for index page received")
    return templates.TemplateResponse(request, "index.html")


@app.get("/favicon.ico")
async def favicon():
    file_name = "favicon.ico"
    file_path = "./static/" + file_name
    return FileResponse(
        path=file_path, headers={"mimetype": "image/vnd.microsoft.icon"}
    )


@app.post("/hello", response_class=HTMLResponse)
async def hello(request: Request, name: str = Form(...)):
    if name:
        deployment_slot = os.getenv("APP_ENV", "unknown")
        print("Request for hello page received with name=%s" % name)
        return templates.TemplateResponse(
            request, "hello.html", {"name": name, "deployment_slot": deployment_slot}
        )

    else:
        print(
            "Request for hello page received with no name or blank name -- redirecting"
        )
        return RedirectResponse(
            request.url_for("index"), status_code=status.HTTP_302_FOUND
        )


@app.get("/stress")
def generate_cpu_load(seconds: int = 60):
    """Generates heavy CPU load for a given number of seconds."""
    end_time = time.time() + seconds
    while time.time() < end_time:
        # Perform continuous floating-point math to spike CPU usage
        math.sqrt(64 * 64 * 64 * 64 * 64)
    return {"status": "completed", "duration_seconds": seconds}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000)
