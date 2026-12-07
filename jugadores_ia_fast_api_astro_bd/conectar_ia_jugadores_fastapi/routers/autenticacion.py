"""Autenticación de administradores mediante sesiones firmadas."""
import base64
import hashlib
import hmac
import os

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field, validator

from database import consultar_uno

router = APIRouter(prefix="/auth", tags=["autenticación"])


class Credenciales(BaseModel):
    usuario: str = Field(..., min_length=1, max_length=60)
    password: str = Field(..., min_length=1, max_length=200)

    @validator("usuario")
    def limpiar_usuario(cls, valor):
        valor = valor.strip()
        if not valor:
            raise ValueError("El usuario es obligatorio.")
        return valor


def verificar_password(password: str, password_hash: str) -> bool:
    """Comprueba hashes PBKDF2 almacenados como algoritmo$iteraciones$sal$hash."""
    try:
        algoritmo, iteraciones, sal, esperado = password_hash.split("$", 3)
        if algoritmo != "pbkdf2_sha256":
            return False
        calculado = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(sal), int(iteraciones)
        )
        return hmac.compare_digest(base64.b64encode(calculado).decode("ascii"), esperado)
    except (ValueError, TypeError):
        return False


def requerir_administrador(request: Request) -> int:
    """Dependencia para las operaciones que cambian clubes o jugadores."""
    usuario_id = request.session.get("usuario_id")
    if not usuario_id:
        raise HTTPException(status_code=401, detail="Debes iniciar sesión como administrador.")
    return int(usuario_id)


@router.post("/login")
def iniciar_sesion(credenciales: Credenciales, request: Request):
    usuario = consultar_uno(
        "SELECT id, usuario, password FROM usuarios WHERE usuario = %s", (credenciales.usuario,)
    )
    if usuario is None or not verificar_password(credenciales.password, usuario["password"]):
        raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos.")
    request.session.clear()
    request.session.update({"usuario_id": usuario["id"], "usuario": usuario["usuario"], "es_administrador": True})
    return {"autenticado": True, "usuario": usuario["usuario"]}


@router.get("/sesion")
def estado_sesion(request: Request):
    autenticado = bool(request.session.get("usuario_id"))
    return {"autenticado": autenticado, "usuario": request.session.get("usuario") if autenticado else None}


@router.post("/logout")
def cerrar_sesion(request: Request, response: Response):
    request.session.clear()
    return {"autenticado": False}
