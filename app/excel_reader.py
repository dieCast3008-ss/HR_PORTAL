
import os
import pandas as pd
from typing import Optional



_cache = {}


def cargar_excel(ruta: str) -> Optional[pd.DataFrame]:
    
    if not ruta or not os.path.exists(ruta):
        return None
    
    timestamp_actual = os.path.getmtime(ruta)
    
    
    if ruta in _cache:
        timestamp_cache, df_cache = _cache[ruta]
        if timestamp_cache == timestamp_actual:
            
            return df_cache
        
        
    
    try:
        
        df = pd.read_excel(ruta)
        
        
        _cache[ruta] = (timestamp_actual, df)
        return df
    except Exception as e:
        
        print(f"Error al leer el Excel: {e}")
        return None


def invalidar_cache(ruta: str):
    
    if ruta in _cache:
        del _cache[ruta]



def formatear_dinero(valor: float) -> str:
    
    if valor >= 1_000_000:
        return f"{valor / 1_000_000:.1f}M"
    elif valor >= 1_000:
        return f"{valor / 1_000:.0f}K"
    else:
        return f"{valor:.0f}"


def calcular_kpis(df: pd.DataFrame) -> dict:
    
    #total de empleados: simplemente cuántas filas tiene el DataFrame
    total_empleados = len(df)
    
    #salario promedio: la media de la columna Salario_Base
    
    salario_promedio = df["Salario_Base"].mean()
    
    
    activos = (df["Estado_Empleado"] == "Activo").sum()
    
    
    tasa_actividad = (activos / total_empleados) * 100 if total_empleados > 0 else 0
    
    
    antiguedad_media = df["Antigüedad_Años"].mean()
    
    return {
        
        "total_empleados": f"{total_empleados:,}".replace(",", "."),
        "salario_promedio": formatear_dinero(salario_promedio),
        "tasa_actividad": f"{tasa_actividad:.1f}%",
        "antiguedad_media": f"{antiguedad_media:.1f} Años"
    }


def datos_dona_estado(df: pd.DataFrame) -> dict:
    
    conteo = df["Estado_Empleado"].value_counts()
    
    total = conteo.sum()
    
    return {
        
        "labels": conteo.index.tolist(),
        
        "valores": conteo.values.tolist(),
        
        "porcentajes": [(v / total * 100) for v in conteo.values]
    }


def datos_dona_contrato(df: pd.DataFrame) -> dict:
    
    conteo = df["Tipo_Contrato"].value_counts()
    total = conteo.sum()
    
    return {
        "labels": conteo.index.tolist(),
        "valores": conteo.values.tolist(),
        "porcentajes": [(v / total * 100) for v in conteo.values]
    }


def datos_dona_genero(df: pd.DataFrame) -> dict:
    
    conteo = df["Género"].value_counts()
    total = conteo.sum()
    
    return {
        "labels": conteo.index.tolist(),
        "valores": conteo.values.tolist(),
        "porcentajes": [(v / total * 100) for v in conteo.values]
    }


def datos_barras_salario_departamento(df: pd.DataFrame) -> dict:
    
    promedios = df.groupby("Departamento_Empresa")["Salario_Base"].mean().sort_values(ascending=False)
    
    
    return {
        "labels": promedios.index.tolist(),
        "valores": promedios.values.tolist()
    }


def datos_barras_nivel_educativo(df: pd.DataFrame) -> dict:
    
    
    conteo = df["Nivel_Educación"].value_counts()
    
    return {
        "labels": conteo.index.tolist(),
        "valores": conteo.values.tolist()
    }




def obtener_datos_dashboard(ruta_excel: str) -> Optional[dict]:
    
    df = cargar_excel(ruta_excel)
    
    
    if df is None:
        return None
    
    
    return {
        "kpis": calcular_kpis(df),
        "dona_estado": datos_dona_estado(df),
        "dona_contrato": datos_dona_contrato(df),
        "dona_genero": datos_dona_genero(df),
        "barras_salario_dept": datos_barras_salario_departamento(df),
        "barras_nivel_educativo": datos_barras_nivel_educativo(df),
    }





def datos_distribucion_edad(df: pd.DataFrame) -> dict:
    """Agrupa la edad en rangos de 5 años y devuelve conteo por grupo."""
    bins   = [25, 30, 35, 40, 45, 50, 55, 60, 65]
    labels = ["26-30", "31-35", "36-40", "41-45", "46-50", "51-55", "56-60", "61+"]
    grupos = pd.cut(df["Edad"], bins=bins, labels=labels, right=True)
    conteo = grupos.value_counts().sort_index()
    return {
        "labels":  conteo.index.tolist(),
        "valores": conteo.values.tolist()
    }


def datos_estado_civil(df: pd.DataFrame) -> dict:
    """Distribución de Estado_Civil para gráfica dona."""
    conteo = df["Estado_Civil"].value_counts()
    total  = conteo.sum()
    return {
        "labels":      conteo.index.tolist(),
        "valores":     conteo.values.tolist(),
        "porcentajes": [(v / total * 100) for v in conteo.values]
    }


def datos_hijos(df: pd.DataFrame) -> dict:
    """Conteo de empleados por número de hijos."""
    conteo = df["Hijos"].value_counts().sort_index()
    labels = [f"{i} Hijo{'s' if i != 1 else ''}" for i in conteo.index]
    return {
        "labels":  labels,
        "valores": conteo.values.tolist()
    }


def datos_antiguedad_grupos(df: pd.DataFrame) -> dict:
    """Agrupa antigüedad en rangos de años."""
    bins   = [0, 3, 7, 11, 15, 18, 22]
    labels = ["0-3a", "4-7a", "8-11a", "12-15a", "16-18a", "19-21a"]
    grupos = pd.cut(df["Antigüedad_Años"], bins=bins, labels=labels, right=True)
    conteo = grupos.value_counts().sort_index()
    return {
        "labels":  conteo.index.tolist(),
        "valores": conteo.values.tolist()
    }


def datos_eps(df: pd.DataFrame) -> dict:
    """Conteo de empleados por EPS (barras horizontales)."""
    conteo = df["EPS"].value_counts().sort_values(ascending=True)
    return {
        "labels":  conteo.index.tolist(),
        "valores": conteo.values.tolist()
    }


def datos_afp(df: pd.DataFrame) -> dict:
    """Distribución de AFP para gráfica dona."""
    conteo = df["AFP"].value_counts()
    total  = conteo.sum()
    return {
        "labels":      conteo.index.tolist(),
        "valores":     conteo.values.tolist(),
        "porcentajes": [(v / total * 100) for v in conteo.values]
    }


def datos_banco(df: pd.DataFrame) -> dict:
    """Conteo de empleados por banco (barras verticales)."""
    conteo = df["Banco"].value_counts().sort_values(ascending=False)
    # Acortar nombres largos para que quepan en el eje X
    labels_cortos = [
        b.replace("Scotiabank Colpatria", "Scotiabank")
        .replace("Banco de Bogotá", "Bco. Bogotá")
        .replace("Banco Popular", "Bco. Popular")
        for b in conteo.index
    ]
    return {
        "labels":        labels_cortos,
        "labels_full":   conteo.index.tolist(),   # tooltip con nombre completo
        "valores":       conteo.values.tolist()
    }


def calcular_kpis_empleados(df: pd.DataFrame) -> dict:
    """KPIs específicos para la vista de empleados."""
    edad_promedio = df["Edad"].mean()
    edad_min      = int(df["Edad"].min())
    edad_max      = int(df["Edad"].max())

    salario_min = df["Salario_Base"].min()
    salario_max = df["Salario_Base"].max()

    con_auxilio      = (df["Aux_Transporte"] > 0).sum()
    pct_aux          = (con_auxilio / len(df)) * 100

    return {
        "edad_promedio": f"{edad_promedio:.1f} años",
        "rango_edad":    f"{edad_min} – {edad_max}",
        "rango_salario": f"{formatear_dinero(salario_min)} – {formatear_dinero(salario_max)}",
        "pct_aux_transporte": f"~{pct_aux:.1f}%"
    }


def obtener_datos_empleados(ruta_excel: str) -> Optional[dict]:
    """Función principal que orquesta todos los datos para /empleados."""
    df = cargar_excel(ruta_excel)
    if df is None:
        return None

    return {
        "kpis":            calcular_kpis_empleados(df),
        "dist_edad":       datos_distribucion_edad(df),
        "estado_civil":    datos_estado_civil(df),
        "hijos":           datos_hijos(df),
        "antiguedad":      datos_antiguedad_grupos(df),
        "eps":             datos_eps(df),
        "afp":             datos_afp(df),
        "banco":           datos_banco(df),
    }







def datos_headcount_departamento(df: pd.DataFrame) -> dict:
    """Headcount total por departamento, ordenado de mayor a menor."""
    conteo = df["Departamento_Empresa"].value_counts().sort_values(ascending=False)
    return {
        "labels":  conteo.index.tolist(),
        "valores": conteo.values.tolist()
    }


def datos_comparativa_salario(df: pd.DataFrame) -> dict:
    """Top 6 depts con mayor salario promedio (azul) y top 6 con menor (rojo)."""
    promedios = df.groupby("Departamento_Empresa")["Salario_Base"].mean()
    top_altos = promedios.sort_values(ascending=False).head(6)
    top_bajos = promedios.sort_values(ascending=True).head(6)
    return {
        "labels_altos":  top_altos.index.tolist(),
        "valores_altos": top_altos.values.tolist(),
        "labels_bajos":  top_bajos.index.tolist(),
        "valores_bajos": top_bajos.values.tolist(),
    }


def datos_cargos_frecuentes(df: pd.DataFrame) -> dict:
    """Top 8 cargos más frecuentes (barras horizontales rojas)."""
    conteo = df["Cargo"].value_counts().head(8).sort_values(ascending=True)
    return {
        "labels":  conteo.index.tolist(),
        "valores": conteo.values.tolist()
    }


def datos_tabla_departamentos(df: pd.DataFrame) -> list:
    """
    Tabla resumen: por cada dept devuelve headcount, salario promedio
    y ancho relativo de barra (para la columna visual).
    """
    grp = df.groupby("Departamento_Empresa").agg(
        headcount  = ("ID_Empleado",  "count"),
        sal_prom   = ("Salario_Base", "mean"),
        sal_max    = ("Salario_Base", "max"),
    ).reset_index().sort_values("sal_prom", ascending=False)

    max_sal = grp["sal_prom"].max()

    filas = []
    for _, row in grp.iterrows():
        filas.append({
            "departamento": row["Departamento_Empresa"],
            "headcount":    int(row["headcount"]),
            "sal_prom":     formatear_dinero(row["sal_prom"]),
            "barra_pct":    round((row["sal_prom"] / max_sal) * 100, 1),
        })
    return filas


def datos_headcount_ciudad(df: pd.DataFrame) -> dict:
    """Headcount por ciudad, top 10 ordenado de mayor a menor."""
    conteo = df["Ciudad"].value_counts().sort_values(ascending=False).head(10)
    return {
        "labels":  [c.lower() for c in conteo.index.tolist()],
        "valores": conteo.values.tolist()
    }


def calcular_kpis_departamentos(df: pd.DataFrame) -> dict:
    """KPIs para la cabecera de la vista de departamentos."""
    total_depts     = df["Departamento_Empresa"].nunique()

    promedios       = df.groupby("Departamento_Empresa")["Salario_Base"].mean()
    dept_mayor_sal  = promedios.idxmax()

    dept_mas_emp    = df["Departamento_Empresa"].value_counts().idxmax()

    sal_max_dept    = promedios.max()
    sal_min_dept    = promedios.min()
    brecha          = sal_max_dept / sal_min_dept

    return {
        "total_depts":    str(total_depts),
        "mayor_salario":  dept_mayor_sal,
        "mas_empleados":  dept_mas_emp,
        "brecha_salarial": f"{brecha:.2f}x",
    }


def obtener_datos_departamentos(ruta_excel: str) -> Optional[dict]:
    """Función principal que orquesta todos los datos para /departamentos."""
    df = cargar_excel(ruta_excel)
    if df is None:
        return None

    return {
        "kpis":               calcular_kpis_departamentos(df),
        "headcount_dept":     datos_headcount_departamento(df),
        "comparativa_sal":    datos_comparativa_salario(df),
        "cargos_frecuentes":  datos_cargos_frecuentes(df),
        "tabla_depts":        datos_tabla_departamentos(df),
        "headcount_ciudad":   datos_headcount_ciudad(df),
    }






def calcular_kpis_anuales(df: pd.DataFrame) -> dict:
    df["anio_ingreso"] = pd.to_datetime(df["Fecha_Ingreso"]).dt.year
    por_anio = df["anio_ingreso"].value_counts().sort_index()

    return {
        "primer_ingreso": str(int(por_anio.index.min())),
        "ultimo_ingreso": str(int(por_anio.index.max())),
        "promedio_anual": f"{por_anio.mean():,.0f}".replace(",", "."),
        "anio_mas_activo": str(int(por_anio.idxmax())),
    }


def datos_ingresos_por_anio(df: pd.DataFrame) -> dict:
    df["anio_ingreso"] = pd.to_datetime(df["Fecha_Ingreso"]).dt.year
    por_anio = df["anio_ingreso"].value_counts().sort_index()
    anio_min = int(por_anio.index.min())
    anio_max = int(por_anio.index.max())
    return {
        "labels":  [str(a) for a in por_anio.index.tolist()],
        "valores": por_anio.values.tolist(),
        "titulo":  f"Ingresos por año ({anio_min} – {anio_max})",
    }


def datos_crecimiento_acumulado(df: pd.DataFrame) -> dict:
    df["anio_ingreso"] = pd.to_datetime(df["Fecha_Ingreso"]).dt.year
    por_anio = df["anio_ingreso"].value_counts().sort_index()
    acum = por_anio.cumsum()
    anio_min = int(acum.index.min())
    anio_max = int(acum.index.max())
    return {
        "labels":  [str(a) for a in acum.index.tolist()],
        "valores": acum.values.tolist(),
        "titulo":  f"Crecimiento acumulado de la planta ({anio_min} – {anio_max})",
    }


def datos_ingresos_por_mes(df: pd.DataFrame) -> dict:
    df["mes_ingreso"] = pd.to_datetime(df["Fecha_Ingreso"]).dt.month
    por_mes = df["mes_ingreso"].value_counts().sort_index()
    meses   = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
               "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    mes_max = int(por_mes.idxmax())   # mes con más ingresos (para resaltar)
    return {
        "labels":   [meses[i - 1] for i in por_mes.index.tolist()],
        "valores":  por_mes.values.tolist(),
        "mes_pico": mes_max - 1,      # índice 0-based para colorear en JS
    }


def obtener_datos_anuales(ruta_excel: str) -> Optional[dict]:
    """Función principal para /estAnual."""
    df = cargar_excel(ruta_excel)
    if df is None:
        return None

    return {
        "kpis":        calcular_kpis_anuales(df),
        "por_anio":    datos_ingresos_por_anio(df),
        "acumulado":   datos_crecimiento_acumulado(df),
        "por_mes":     datos_ingresos_por_mes(df),
    }