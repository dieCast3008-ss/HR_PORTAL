"""
Router para las vistas de estadísticas del proyecto.

Este archivo se encarga de:
1. Recibir las peticiones HTTP de las URLs /dashboard, /trabajadores, /departamentos.
2. Verificar que el usuario esté logueado y tenga Excel subido.
3. Pedir los datos calculados a excel_reader.py.
4. Pasarlos al template HTML correspondiente.

NO hace cálculos directamente; solo orquesta el flujo.
"""


from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates

from .. import models, auth, excel_reader



from .. import agent
from pydantic import BaseModel



#agrupar para organizar visualemte al ir al docs
router = APIRouter(tags=["Estadísticas"])

#es como darle la direccion a jinja2 de donde esta el dashboard
templates = Jinja2Templates(directory="app/templates")


# e spara ver si la sesion sigue activa
@router.get("/api/check-session")
def check_session(user: models.User = Depends(auth.get_current_user)):
    return {"ok": True}

#esto es para entrar a ls vitas de eompelado t departamentes




@router.get("/dashboard", response_class=HTMLResponse)
def show_dashboard(
    request: Request,

    user: models.User = Depends(auth.get_current_user)#llamdo para ver si hays esion activa o no
):

#se compara el excel_path de la bd pa ver si tiene o no
    if not user.excel_path:
        return RedirectResponse(
            url="/upload",
            status_code=status.HTTP_303_SEE_OTHER
        )
    
    
    #lee el archivo exel para mostrar su contenido
    datos = excel_reader.obtener_datos_dashboard(user.excel_path)
    
    #si el xel tiene algun error lo lleva a que lo suba de nuevo
    if datos is None:
        return RedirectResponse(
            url="/upload",
            status_code=status.HTTP_303_SEE_OTHER
        )
    
    
    
    context = {
        "username": user.username,
        

        "active_page": "dashboard",
        
        "kpis": datos["kpis"],
        
        "dona_estado": datos["dona_estado"],
        
        "dona_contrato": datos["dona_contrato"],
        
        "dona_genero": datos["dona_genero"],
        
        "barras_salario_dept": datos["barras_salario_dept"],
        
        "barras_nivel_educativo": datos["barras_nivel_educativo"],
    }
    

    
    #  se reemplaza todas las variables  con los valores del context, y devuelve el HTML final al navegador del usuario.
    response = templates.TemplateResponse(request, "dashboard.html", context)
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    return response


@router.get("/empleados", response_class=HTMLResponse)
def show_empleados(request: Request, user: models.User = Depends(auth.get_current_user)):
 
    if not user.excel_path:
        return RedirectResponse(url="/upload", status_code=status.HTTP_303_SEE_OTHER)
 
    datos = excel_reader.obtener_datos_empleados(user.excel_path)
 
    if datos is None:
        return RedirectResponse(url="/upload", status_code=status.HTTP_303_SEE_OTHER)
 
    context = {
        "username":    user.username,
        "active_page": "empleados",
 
        "kpis":         datos["kpis"],
        "dist_edad":    datos["dist_edad"],
        "estado_civil": datos["estado_civil"],
        "hijos":        datos["hijos"],
        "antiguedad":   datos["antiguedad"],
        "eps":          datos["eps"],
        "afp":          datos["afp"],
        "banco":        datos["banco"],
    }
 
    response = templates.TemplateResponse(request, "empleados.html", context)
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return response


# ──────────────────────────────────────────────────────────────────────────────
# En stats_router.py, REEMPLAZA la función show_departamentos existente
# por esta versión completa:
# ──────────────────────────────────────────────────────────────────────────────

@router.get("/departamentos", response_class=HTMLResponse)
def show_departamentos(request: Request, user: models.User = Depends(auth.get_current_user)):

    if not user.excel_path:
        return RedirectResponse(url="/upload", status_code=status.HTTP_303_SEE_OTHER)

    datos = excel_reader.obtener_datos_departamentos(user.excel_path)

    if datos is None:
        return RedirectResponse(url="/upload", status_code=status.HTTP_303_SEE_OTHER)

    context = {
        "username":           user.username,
        "active_page":        "departamentos",
        "kpis":               datos["kpis"],
        "headcount_dept":     datos["headcount_dept"],
        "comparativa_sal":    datos["comparativa_sal"],
        "cargos_frecuentes":  datos["cargos_frecuentes"],
        "tabla_depts":        datos["tabla_depts"],
        "headcount_ciudad":   datos["headcount_ciudad"],
    }

    response = templates.TemplateResponse(request, "departamentos.html", context)
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return response




# ──────────────────────────────────────────────────────────────────────────────
# PEGA ESTA FUNCIÓN en stats_router.py
# justo DESPUÉS de la función show_departamentos (no reemplaces nada)
# ──────────────────────────────────────────────────────────────────────────────

@router.get("/estAnual", response_class=HTMLResponse)
def show_estAnual(request: Request, user: models.User = Depends(auth.get_current_user)):

    if not user.excel_path:
        return RedirectResponse(url="/upload", status_code=status.HTTP_303_SEE_OTHER)

    datos = excel_reader.obtener_datos_anuales(user.excel_path)

    if datos is None:
        return RedirectResponse(url="/upload", status_code=status.HTTP_303_SEE_OTHER)

    context = {
        "username":    user.username,
        "active_page": "departamentos",   # mantiene activo el tab Departamentos en la navbar
        "kpis":        datos["kpis"],
        "por_anio":    datos["por_anio"],
        "acumulado":   datos["acumulado"],
        "por_mes":     datos["por_mes"],
    }

    response = templates.TemplateResponse(request, "estAnual.html", context)
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return response





from pydantic import BaseModel

class PreguntaIn(BaseModel):
    pregunta: str

@router.post("/api/agente")
def agente_chat(
    body: PreguntaIn,
    user: models.User = Depends(auth.get_current_user)
):
    if not user.excel_path:
        return {"respuesta": "No tienes un archivo Excel cargado."}

    datos = {
        "dashboard":     excel_reader.obtener_datos_dashboard(user.excel_path),
        "empleados":     excel_reader.obtener_datos_empleados(user.excel_path),
        "departamentos": excel_reader.obtener_datos_departamentos(user.excel_path),
        "anuales":       excel_reader.obtener_datos_anuales(user.excel_path),
    }

    respuesta = agent.responder(body.pregunta, datos)
    return {"respuesta": respuesta}