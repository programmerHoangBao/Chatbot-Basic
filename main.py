from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
from api.version01.router import v1_router
from api.version02.router import v2_router

app = FastAPI(
    title="Chatbot-Basic-API",
    version="1.0"
)

app.include_router(v1_router)
app.include_router(v2_router)

frontend = Path(__file__).resolve().parent / "front-end"
app.mount("/chat-assets", StaticFiles(directory=frontend), name="chat-assets")


@app.get("/", include_in_schema=False)
def chat_page():
    return FileResponse(frontend / "index.html")


@app.get("/.well-known/appspecific/com.chrome.devtools.json", include_in_schema=False)
def chrome_devtools_settings():
    return {}


def main():
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )


if __name__ == "__main__":
    main()
