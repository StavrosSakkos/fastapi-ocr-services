from fastapi import FastAPI
from routers import chat

app = FastAPI(title = "Chat OCR API")
app.include_router(chat.router)
