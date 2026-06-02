# app/agent.py
import re

def responder(pregunta: str, datos: dict) -> str:
    p = pregunta.lower().strip()

    # ── Fuera de tema ──────────────────────────────────────────────
    temas_validos = [
        "empleado", "salario", "departamento", "contrato", "género",
        "genero", "educación", "educacion", "activo", "inactivo",
        "antigüedad", "antiguedad", "edad", "eps", "afp", "banco",
        "hijos", "ciudad", "cargo", "ingreso", "anual", "promedio",
        "total", "cuántos", "cuantos", "cuál", "cual", "qué", "que",
        "mayor", "menor", "más", "mas", "menos", "distribución",
        "distribucion", "headcount", "brecha", "estado civil"
    ]
    if not any(t in p for t in temas_validos):
        return "Solo puedo responder preguntas relacionadas con las estadísticas de empleados, departamentos y salarios de tu empresa."

    kpis_dash  = datos.get("dashboard", {}).get("kpis", {})
    kpis_emp   = datos.get("empleados", {}).get("kpis", {})
    kpis_dept  = datos.get("departamentos", {}).get("kpis", {})
    kpis_anual = datos.get("anuales", {}).get("kpis", {})

    dona_estado    = datos.get("dashboard", {}).get("dona_estado", {})
    dona_contrato  = datos.get("dashboard", {}).get("dona_contrato", {})
    dona_genero    = datos.get("dashboard", {}).get("dona_genero", {})
    barras_sal     = datos.get("dashboard", {}).get("barras_salario_dept", {})
    barras_educ    = datos.get("dashboard", {}).get("barras_nivel_educativo", {})

    dist_edad      = datos.get("empleados", {}).get("dist_edad", {})
    estado_civil   = datos.get("empleados", {}).get("estado_civil", {})
    eps_data       = datos.get("empleados", {}).get("eps", {})
    afp_data       = datos.get("empleados", {}).get("afp", {})
    banco_data     = datos.get("empleados", {}).get("banco", {})
    hijos_data     = datos.get("empleados", {}).get("hijos", {})
    ant_data       = datos.get("empleados", {}).get("antiguedad", {})

    hc_dept        = datos.get("departamentos", {}).get("headcount_dept", {})
    cargos         = datos.get("departamentos", {}).get("cargos_frecuentes", {})
    hc_ciudad      = datos.get("departamentos", {}).get("headcount_ciudad", {})

    por_anio       = datos.get("anuales", {}).get("por_anio", {})
    por_mes        = datos.get("anuales", {}).get("por_mes", {})

    # ── Total empleados ───────────────────────────────────────────
    if any(x in p for x in ["total empleados", "cuántos empleados", "cuantos empleados", "número de empleados", "numero de empleados"]):
        return f"La empresa tiene un total de {kpis_dash.get('total_empleados', 'N/D')} empleados registrados."

    # ── Salario promedio ──────────────────────────────────────────
    if any(x in p for x in ["salario promedio", "sueldo promedio", "salario medio"]):
        return f"El salario promedio de la empresa es {kpis_dash.get('salario_promedio', 'N/D')}."

    # ── Tasa de actividad ─────────────────────────────────────────
    if any(x in p for x in ["tasa de actividad", "empleados activos", "cuántos activos", "cuantos activos"]):
        return f"La tasa de actividad actual es {kpis_dash.get('tasa_actividad', 'N/D')}."

    # ── Antigüedad media ──────────────────────────────────────────
    if any(x in p for x in ["antigüedad", "antiguedad", "tiempo promedio"]):
        return f"La antigüedad media de los empleados es {kpis_dash.get('antiguedad_media', 'N/D')}."

    # ── Estado del empleado ───────────────────────────────────────
    if any(x in p for x in ["estado empleado", "activo", "inactivo", "estado del empleado"]):
        labels  = dona_estado.get("labels", [])
        valores = dona_estado.get("valores", [])
        porcs   = dona_estado.get("porcentajes", [])
        if labels:
            detalle = ", ".join(f"{l}: {v} ({p:.1f}%)" for l, v, p in zip(labels, valores, porcs))
            return f"Distribución por estado: {detalle}."
        return "No hay datos de estado de empleados disponibles."

    # ── Tipo de contrato ──────────────────────────────────────────
    if any(x in p for x in ["contrato", "tipo de contrato"]):
        labels  = dona_contrato.get("labels", [])
        valores = dona_contrato.get("valores", [])
        porcs   = dona_contrato.get("porcentajes", [])
        if labels:
            detalle = ", ".join(f"{l}: {v} ({p:.1f}%)" for l, v, p in zip(labels, valores, porcs))
            return f"Tipos de contrato: {detalle}."
        return "No hay datos de contratos disponibles."

    # ── Género ────────────────────────────────────────────────────
    if any(x in p for x in ["género", "genero", "hombres", "mujeres"]):
        labels  = dona_genero.get("labels", [])
        valores = dona_genero.get("valores", [])
        porcs   = dona_genero.get("porcentajes", [])
        if labels:
            detalle = ", ".join(f"{l}: {v} ({p:.1f}%)" for l, v, p in zip(labels, valores, porcs))
            return f"Distribución por género: {detalle}."
        return "No hay datos de género disponibles."

    # ── Nivel educativo ───────────────────────────────────────────
    if any(x in p for x in ["educación", "educacion", "nivel educativo", "estudio"]):
        labels  = barras_educ.get("labels", [])
        valores = barras_educ.get("valores", [])
        if labels:
            detalle = ", ".join(f"{l}: {v}" for l, v in zip(labels, valores))
            return f"Distribución por nivel educativo: {detalle}."
        return "No hay datos de nivel educativo disponibles."

    # ── Salario por departamento ───────────────────────────────────
    if any(x in p for x in ["salario por departamento", "sueldo por departamento", "salario departamento"]):
        labels  = barras_sal.get("labels", [])
        valores = barras_sal.get("valores", [])
        if labels:
            detalle = ", ".join(f"{l}: {v}" for l, v in zip(labels, valores))
            return f"Salario promedio por departamento: {detalle}."
        return "No hay datos de salario por departamento."

    # ── Edad promedio ─────────────────────────────────────────────
    if any(x in p for x in ["edad promedio", "edad media", "promedio de edad"]):
        return f"La edad promedio de los empleados es {kpis_emp.get('edad_promedio', 'N/D')}."

    # ── Rango de edad ─────────────────────────────────────────────
    if any(x in p for x in ["rango de edad", "edad mínima", "edad máxima"]):
        return f"El rango de edad de los empleados es {kpis_emp.get('rango_edad', 'N/D')}."

    # ── Estado civil ──────────────────────────────────────────────
    if any(x in p for x in ["estado civil", "casados", "solteros", "divorciados"]):
        labels  = estado_civil.get("labels", [])
        valores = estado_civil.get("valores", [])
        porcs   = estado_civil.get("porcentajes", [])
        if labels:
            detalle = ", ".join(f"{l}: {v} ({p:.1f}%)" for l, v, p in zip(labels, valores, porcs))
            return f"Estado civil de empleados: {detalle}."
        return "No hay datos de estado civil disponibles."

    # ── Hijos ─────────────────────────────────────────────────────
    if "hijos" in p:
        labels  = hijos_data.get("labels", [])
        valores = hijos_data.get("valores", [])
        if labels:
            detalle = ", ".join(f"{l} hijos: {v}" for l, v in zip(labels, valores))
            return f"Distribución por número de hijos: {detalle}."
        return "No hay datos de hijos disponibles."

    # ── EPS ───────────────────────────────────────────────────────
    if "eps" in p:
        labels  = eps_data.get("labels", [])
        valores = eps_data.get("valores", [])
        if labels:
            detalle = ", ".join(f"{l}: {v}" for l, v in zip(labels, valores))
            return f"Distribución por EPS: {detalle}."
        return "No hay datos de EPS disponibles."

    # ── AFP ───────────────────────────────────────────────────────
    if "afp" in p:
        labels  = afp_data.get("labels", [])
        valores = afp_data.get("valores", [])
        porcs   = afp_data.get("porcentajes", [])
        if labels:
            detalle = ", ".join(f"{l}: {v} ({p:.1f}%)" for l, v, p in zip(labels, valores, porcs))
            return f"Distribución por AFP: {detalle}."
        return "No hay datos de AFP disponibles."

    # ── Banco ─────────────────────────────────────────────────────
    if "banco" in p:
        labels  = banco_data.get("labels_full", banco_data.get("labels", []))
        valores = banco_data.get("valores", [])
        if labels:
            detalle = ", ".join(f"{l}: {v}" for l, v in zip(labels, valores))
            return f"Distribución por banco: {detalle}."
        return "No hay datos de banco disponibles."

    # ── Departamentos ─────────────────────────────────────────────
    if any(x in p for x in ["departamentos", "total departamentos", "cuántos departamentos"]):
        return (f"La empresa tiene {kpis_dept.get('total_depts', 'N/D')} departamentos. "
                f"El de mayor salario es {kpis_dept.get('mayor_salario', 'N/D')} y "
                f"el que tiene más empleados es {kpis_dept.get('mas_empleados', 'N/D')}.")

    # ── Brecha salarial ───────────────────────────────────────────
    if any(x in p for x in ["brecha salarial", "brecha", "diferencia salarial"]):
        return f"La brecha salarial entre departamentos es de {kpis_dept.get('brecha_salarial', 'N/D')}."

    # ── Headcount por departamento ────────────────────────────────
    if any(x in p for x in ["headcount", "empleados por departamento"]):
        labels  = hc_dept.get("labels", [])
        valores = hc_dept.get("valores", [])
        if labels:
            top = sorted(zip(labels, valores), key=lambda x: x[1], reverse=True)[:5]
            detalle = ", ".join(f"{l}: {v}" for l, v in top)
            return f"Top 5 departamentos por headcount: {detalle}."
        return "No hay datos de headcount disponibles."

    # ── Cargos más frecuentes ─────────────────────────────────────
    if any(x in p for x in ["cargo", "cargos", "puesto", "puestos"]):
        labels  = cargos.get("labels", [])
        valores = cargos.get("valores", [])
        if labels:
            detalle = ", ".join(f"{l}: {v}" for l, v in zip(labels, valores))
            return f"Cargos más frecuentes: {detalle}."
        return "No hay datos de cargos disponibles."

    # ── Ciudad ────────────────────────────────────────────────────
    if any(x in p for x in ["ciudad", "ciudades"]):
        labels  = hc_ciudad.get("labels", [])
        valores = hc_ciudad.get("valores", [])
        if labels:
            detalle = ", ".join(f"{l}: {v}" for l, v in zip(labels, valores))
            return f"Distribución por ciudad: {detalle}."
        return "No hay datos de ciudad disponibles."

    # ── Estadísticas anuales ──────────────────────────────────────
    if any(x in p for x in ["anual", "año", "anio", "ingresos por año", "primer ingreso", "último ingreso"]):
        return (f"Primer ingreso registrado: {kpis_anual.get('primer_ingreso', 'N/D')}. "
                f"Último ingreso: {kpis_anual.get('ultimo_ingreso', 'N/D')}. "
                f"Promedio anual de ingresos: {kpis_anual.get('promedio_anual', 'N/D')}. "
                f"Año más activo: {kpis_anual.get('anio_mas_activo', 'N/D')}.")

    # ── Fallback dentro del tema ──────────────────────────────────
    return ("No encontré una respuesta específica para esa pregunta. "
            "Puedes preguntarme sobre empleados, salarios, departamentos, contratos, género, educación, EPS, AFP, banco, antigüedad, edad o estadísticas anuales.")