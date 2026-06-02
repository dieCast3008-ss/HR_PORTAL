import os
import shutil
from pathlib import Path# Para manejar rutas de archivos de forma segura y multiplataforma
from datetime import datetime
from fastapi import APIRouter, Depends, Request, UploadFile, File, status
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from .. import models, auth
from ..database import get_db

router = APIRouter(tags=["Subir Excel"])
templates = Jinja2Templates(directory="app/templates")

UPLOAD_DIR = Path("app/uploads")# se efine la carpeta donde se guardarán los Excel subidos
UPLOAD_DIR.mkdir(exist_ok=True)#crea la carpeta si no existe

EXTENSIONES_PERMITIDAS = {".xlsx", ".xls"} # conjunto de extensiones válidas; usar set permite búsqueda


def formatear_tamanio(bytes_total: int) -> str:
    """Convierte bytes a una unidad legible (B, KB, MB)."""
    if bytes_total < 1024:                          #si pesa menos de 1 KB, muestra en bytes
        return f"{bytes_total} B"
    elif bytes_total < 1024 * 1024:                 #si pesa menos de 1 MB, muestra en KB con 1 decimal
        return f"{bytes_total / 1024:.1f} KB"
    else:                                           # i pesa 1 MB o mas, muestra en MB con 1 decimal
        return f"{bytes_total / (1024 * 1024):.1f} MB"


def formatear_fecha(timestamp: float) -> str:
    """Convierte un timestamp a fecha legible en español."""
    dt = datetime.fromtimestamp(timestamp)#cnvierte el número Unix timestamp a objeto datetime
    return dt.strftime("%d/%m/%Y %H:%M")


def get_file_info(file_path: str) -> dict:
    
    if not file_path or not os.path.exists(file_path):#si la ruta esta vacia o el archivo fue borrado, retorna None
        return None
    
    try:
        stats = os.stat(file_path)# Lee los metadatos del archivo (tamaño, fechas, permisos, etc.)
        return {
            "name": os.path.basename(file_path),
            "size": formatear_tamanio(stats.st_size),
            "date": formatear_fecha(stats.st_mtime)
        }
    except Exception:
        return None#si ocurre cualquier error leyendo el archivo, retorna None en lugar de romper la app


@router.get("/upload", response_class=HTMLResponse)
def show_upload(
    request: Request,
    user: models.User = Depends(auth.get_current_user)
):
    #intenta obtener informacion del Excel que el usuario tiene guardado en db
    existing_file = get_file_info(user.excel_path) if user.excel_path else None
    
    #lo mismo se arma el contexto base que se pasara a la plantilla HTML
    context = {
        "username": user.username,
        "existing_file": existing_file is not None,
    }
    
    if existing_file:
        context.update({
            "file_name": existing_file["name"],
            "file_size": existing_file["size"],
            "file_date": existing_file["date"],
        })
    
    return templates.TemplateResponse(request, "upload.html", context)#renderiza el html con los datos del contexto


@router.post("/upload")
def upload_excel(
    request: Request,
    file: UploadFile = File(...),
    user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    #obtiene info del archivo actual por si hay error y hay que re-renderizar la pagina con sus datos
    existing_file = get_file_info(user.excel_path) if user.excel_path else None
    
    def error_response(mensaje: str , tipo_error: str = "general"):
        """Helper local para no repetir código al devolver la página con un mensaje de error."""
        context = {
            "username": user.username,
            "existing_file": existing_file is not None,
            "error": mensaje,
            "error_type": tipo_error
        }
        if existing_file:
            context.update({
                "file_name": existing_file["name"],
                "file_size": existing_file["size"],
                "file_date": existing_file["date"],
            })
        return templates.TemplateResponse(request, "upload.html", context)#re-renderiza la pagina con el error
    
    if not file.filename:#si el formulario se envio sin seleccionar ningun archivo
        return error_response("No seleccionaste ningún archivo.")
    
    extension = Path(file.filename).suffix.lower()
    if extension not in EXTENSIONES_PERMITIDAS:#verifica que la extension sea .xlsx o .xls
        return error_response(
            f"El archivo debe ser Excel (.xlsx o .xls). Recibí: {extension}","extension"
        )
    
    nombre_archivo = f"user_{user.id}_data{extension}"#mombre unico por usuario para evitar colisiones entre archivos
    ruta_destino = UPLOAD_DIR / nombre_archivo#construye la ruta completa donde se guardará el archivo
    
    if user.excel_path and os.path.exists(user.excel_path):  # Si el usuario ya tenía un Excel guardado anteriormente
        try:
            os.remove(user.excel_path)#Lo elimina del disco para no acumular archivos huérfanos
        except Exception as e:
            print(f"No se pudo eliminar el archivo anterior: {e}")#Si falla, solo lo registra en consola y continua
    
    try:
        with open(ruta_destino, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        return error_response(f"Error al guardar el archivo: {str(e)}")
    
    user.excel_path = str(ruta_destino)
    db.commit()
    db.refresh(user)
    
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
