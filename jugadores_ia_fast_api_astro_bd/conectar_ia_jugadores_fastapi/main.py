import os

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from pathlib import Path

from routers import jugadores, clubes, chat, autenticacion
from database import inicializar_base_datos
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI(
    title="API de Jugadores con Gemini",
    description="API de estadísticas de fútbol con asistente de IA y Tool Calling",
    version="1.1.0"
)

STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4321",
        "http://127.0.0.1:4321"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "Accept"],
)

# SESSION_SECRET debe cambiarse en producción. La cookie no expone su contenido al navegador.
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SESSION_SECRET", "desarrollo-cambia-esta-clave-por-una-secreta"),
    session_cookie="admin_session",
    same_site="lax",
    https_only=os.getenv("SESSION_HTTPS_ONLY", "false").lower() == "true",
    max_age=60 * 60 * 8,
)

app.include_router(jugadores.router)
app.include_router(clubes.router)
app.include_router(chat.router)
app.include_router(autenticacion.router)


@app.on_event("startup")
def preparar_base_datos():
    inicializar_base_datos()


@app.get("/")
def inicio():
    return {"mensaje": "API de jugadores con Gemini"}
