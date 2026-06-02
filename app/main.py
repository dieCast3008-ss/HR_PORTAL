import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from dotenv import load_dotenv
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.responses import Response

from .database import engine, Base
from .routers import auth_router,upload_router,stats_router


load_dotenv()


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sistema de Estadísticas desde Excel",
    description="Aplicación que muestra estadísticas de bases de datos en Excel",
    version="1.0.0"
)

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SECRET_KEY", "fallback-key-change-me"),
    max_age=60 * 60 * 24 * 7
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth_router.router)
app.include_router(upload_router.router)
app.include_router(stats_router.router)

@app.get("/")
def root(request: Request):
    
    if request.session.get("user_id"):
        return RedirectResponse(url="/dashboard")
    return RedirectResponse(url="/login")


class NoCacheMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        if request.url.path in ["/dashboard", "/empleados", "/departamentos", "/upload"]:
            response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
            response.headers["Pragma"] = "no-cache"
        return response

app.add_middleware(NoCacheMiddleware)