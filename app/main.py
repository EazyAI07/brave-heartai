from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.api.chat import router as chat_router
from app.api.whatsapp import router as whatsapp_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="BraveHeart API")

app.include_router(chat_router)
app.include_router(whatsapp_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://example.com",       
        "https://www.example.com",   
        "http://localhost:3000"       
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount(
    "/",
    StaticFiles(directory="app/frontend", html=True),
    name="frontend"
)

@app.get("/health")
def health():
    return {"status": "ok"}
