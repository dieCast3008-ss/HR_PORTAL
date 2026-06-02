from fastapi import APIRouter, Depends, Request, Form, status
from fastapi.responses import RedirectResponse, HTMLResponse #devolver el html
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from .. import models, auth
from ..database import get_db#conexion para llegar a la db

router = APIRouter(tags=["Autenticación"])
templates = Jinja2Templates(directory="app/templates")# es decirle al jinja2 en done estan los arhivos



#se implementan las funciones para mostras los html de registro como del login
@router.get("/registro", response_class=HTMLResponse)
def show_register(request: Request):
    
    return templates.TemplateResponse(request, "registro.html")


@router.get("/login", response_class=HTMLResponse)
def show_login(request: Request):
    return templates.TemplateResponse(request, "login.html")


#parametro que debe de cumplir si o si para que se pueda regitrar
@router.post("/registro")
def register_user(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db)
):
    
    
    # validar que las contraseñas coincidan, osea si no es igual manda error
    if password != confirm_password:
        return templates.TemplateResponse(
            request,
            "registro.html",
            {"error": "Las contraseñas no coinciden"}
        )
    
    # verificar si el username ya existe
    if auth.get_user_by_username(db, username):
        return templates.TemplateResponse(
            request,
            "registro.html",
            {"error": "El nombre de usuario ya está en uso"}
        )
    
    # verificar si el email ya existe
    if auth.get_user_by_email(db, email):
        return templates.TemplateResponse(
            request,
            "registro.html",
            {"error": "El email ya está registrado"}
        )
    
    # crea el usuario con la contrasena hasheada
    new_user = models.User(
        username=username,
        email=email,
        hashed_password=auth.hash_password(password),
        excel_path=None
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # inicia sesion automaticamente al registrarse
    request.session["user_id"] = new_user.id
    
    # redirigir a /upload (porque es usuario nuevo)
    return RedirectResponse(url="/upload", status_code=status.HTTP_303_SEE_OTHER)

#al loguearse se busca al usuario por su email
@router.post("/login")
def login_user(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    
    user = auth.authenticate_user_by_email(db, email, password)
    
    if not user:
        return templates.TemplateResponse(
            request,
            "login.html",
            {"error": "Usuario o contraseña incorrectos"}
        )
    

    request.session["user_id"] = user.id

    if user.excel_path:
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)#el see other se usa para qeue no cargue la pagina al cerrar sesion
    else:
        return RedirectResponse(url="/upload", status_code=status.HTTP_303_SEE_OTHER)

#cierra la sesion como tal y evita regresar y mostar un vista priv
@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    response = RedirectResponse(url="/login", status_code=302)
    return response
