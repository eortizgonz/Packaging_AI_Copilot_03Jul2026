from flask import Flask, render_template, jsonify
import random

app = Flask(__name__)

QUESTIONS = [
    {"perfil":"Operacional","pregunta":"¿Estamos cumpliendo el plan de producción de packaging?","kpi":"Cumplimiento 92.6%","respuesta":"El plan está bajo presión por cambios de formato, menor velocidad en la línea de impresión y acumulación en troquelado.","accion":"Reprogramar secuencia, priorizar órdenes críticas y reducir tiempos de setup.","fuente":"SAP ERP + SAP MII"},
    {"perfil":"Operacional","pregunta":"¿Qué línea tiene menor OEE?","kpi":"Línea Flexo 3 - OEE 66%","respuesta":"La Línea Flexo 3 presenta baja eficiencia por microparadas, ajustes de color, cambio de bobina y esperas de material.","accion":"Atacar microparadas, revisar parámetros de impresión y asegurar bobinas críticas.","fuente":"SAP MII"},
    {"perfil":"Operacional","pregunta":"¿Qué orden ME está atrasada?","kpi":"ME-PKG-7312 - 61%","respuesta":"La orden ME-PKG-7312 está atrasada por falta de sustrato, cambio de cliché y retrabajo de impresión.","accion":"Liberar material, acelerar setup y proteger la secuencia de producción.","fuente":"SAP ME"},
    {"perfil":"Operacional","pregunta":"¿Dónde está el cuello de botella?","kpi":"Troquelado + pegado","respuesta":"El cuello de botella está en troquelado y pegado, generando acumulación de WIP y atraso en despacho.","accion":"Aumentar capacidad temporal, balancear turnos y priorizar pedidos con fecha crítica.","fuente":"SAP MII + SAP ME"},
    {"perfil":"Calidad","pregunta":"¿Qué defectos están afectando la calidad?","kpi":"Registro color + adhesión","respuesta":"Los defectos principales son variación de color, problemas de adhesión, mala alineación y cortes fuera de tolerancia.","accion":"Bloquear lote afectado, ajustar parámetros y activar inspección de calidad por muestra reforzada.","fuente":"SAP ME + SAP MII"},
    {"perfil":"Calidad","pregunta":"¿Qué lotes están bloqueados?","kpi":"5 lotes bloqueados","respuesta":"Hay cinco lotes bloqueados por diferencias de color, baja resistencia de pegado y desviaciones dimensionales.","accion":"Priorizar revisión de lotes con pedido comprometido y activar CAPA.","fuente":"SAP ME + SAP CAP"},
    {"perfil":"Calidad","pregunta":"¿Qué indicador requiere atención inmediata?","kpi":"Scrap 6.4%","respuesta":"El scrap está sobre el umbral esperado, concentrado en impresión flexográfica y troquelado.","accion":"Revisar causa raíz, ajustar máquina y reducir desperdicio en arranque.","fuente":"SAP MII + SAP ERP"},
    {"perfil":"Financiero","pregunta":"¿Dónde estamos perdiendo más dinero?","kpi":"USD 142k/mes","respuesta":"La mayor pérdida proviene de scrap de material, reproceso, downtime, horas extra y penalidades por pedidos atrasados.","accion":"Reducir scrap, estabilizar Flexo 3 y controlar horas extra.","fuente":"SAP ERP + SAP MII"},
    {"perfil":"Financiero","pregunta":"¿Cuál es el costo real por millar?","kpi":"USD 38.7 / 1000 u","respuesta":"El costo real por millar está 5.9% sobre presupuesto por desperdicio, energía, tintas y menor eficiencia de línea.","accion":"Optimizar consumo de tinta, reducir merma y mejorar OEE.","fuente":"SAP ERP"},
    {"perfil":"Financiero","pregunta":"¿Cuánto cuesta el reproceso?","kpi":"USD 39k","respuesta":"El reproceso acumulado se concentra en color fuera de especificación y corrección de pegado.","accion":"Reducir variabilidad de impresión y reforzar control de calidad en línea.","fuente":"SAP ERP + SAP ME"},
    {"perfil":"Ejecutivo","pregunta":"¿Qué riesgo requiere decisión inmediata?","kpi":"4 riesgos críticos","respuesta":"Los riesgos críticos son Flexo 3, falta de sustrato, lotes bloqueados y pedidos de clientes estratégicos.","accion":"Aprobar contingencia de materiales, capacidad extra y prioridad comercial.","fuente":"SAP BTP Workflow"},
    {"perfil":"Ejecutivo","pregunta":"¿Qué proceso destruye más valor?","kpi":"Impresión - USD 76k","respuesta":"Impresión concentra la mayor destrucción de valor por scrap, reproceso, ajustes y baja velocidad.","accion":"Asignar célula de recuperación y seguimiento ejecutivo diario.","fuente":"SAP ERP + SAP MII"},
    {"perfil":"Ejecutivo","pregunta":"¿Qué workflow está pendiente?","kpi":"6 aprobaciones BTP","respuesta":"Hay workflows pendientes de compra urgente, cambio de secuencia, liberación de lote, horas extra y despacho prioritario.","accion":"Aprobar o reasignar responsables con SLA de 24 horas.","fuente":"SAP BTP"},
    {"perfil":"Comercial","pregunta":"¿Qué clientes están en riesgo?","kpi":"Top 4 clientes","respuesta":"Cuatro clientes estratégicos tienen pedidos en riesgo por atrasos de producción y liberación de calidad.","accion":"Reservar capacidad, priorizar pedidos y comunicar fechas realistas.","fuente":"SAP ERP"},
    {"perfil":"Comercial","pregunta":"¿Tenemos inventario para cumplir?","kpi":"Cobertura 86%","respuesta":"La cobertura de producto liberado cubre 86% de compromisos; el resto depende de lotes bloqueados y producción actual.","accion":"Prometer solo stock liberado y acelerar revisión de calidad.","fuente":"SAP ERP + SAP CAP"},
    {"perfil":"Comercial","pregunta":"¿Podemos aceptar un nuevo pedido grande?","kpi":"Capacidad limitada","respuesta":"Solo se recomienda aceptar si no desplaza pedidos con penalidad o clientes estratégicos.","accion":"Validar capacidad en CAP y confirmar fecha con producción asegurada.","fuente":"SAP CAP + SAP ERP"}
]

PROFILE = {
    "Operacional":{"color":"#3b82f6","titulo":"Operación Packaging en Vivo","resumen":"Líneas, impresión, troquelado, pegado, órdenes ME, eventos MII, cambios de formato y OEE.","accion":"Recuperar Flexo 3, reducir setup y estabilizar flujo de producción.","icono":"🏭"},
    "Calidad":{"color":"#22c55e","titulo":"Calidad, Defectos y Liberación","resumen":"Lotes bloqueados, defectos, color, adhesión, tolerancias, inspección y CAPA.","accion":"Reducir scrap, cerrar desviaciones y liberar lotes críticos.","icono":"✅"},
    "Financiero":{"color":"#f59e0b","titulo":"Finanzas, Costo y Margen","resumen":"Costo por millar, desperdicio, reproceso, downtime, tintas, energía y penalidades.","accion":"Reducir merma, reproceso y costo de operación.","icono":"💰"},
    "Ejecutivo":{"color":"#8b5cf6","titulo":"Vista Ejecutiva de Riesgo","resumen":"Riesgos críticos, workflows BTP, decisiones, valor en riesgo y continuidad.","accion":"Aprobar contingencias y proteger clientes estratégicos.","icono":"📊"},
    "Comercial":{"color":"#06b6d4","titulo":"Clientes, Pedidos y OTIF","resumen":"Pedidos, cobertura, clientes críticos, promesa comercial, inventario y despacho.","accion":"Priorizar pedidos críticos y comunicar fechas realistas.","icono":"📦"}
}

def kpis():
    return {
        "cumplimiento":round(random.uniform(88,97),1),
        "oee":round(random.uniform(66,84),1),
        "flexo3":round(random.uniform(60,76),1),
        "calidad":round(random.uniform(84,96),1),
        "otif":round(random.uniform(86,96),1),
        "costo_millar":round(random.uniform(36.5,41.8),1),
        "scrap":round(random.uniform(4.2,7.4),1),
        "perdida":random.randint(118,168),
        "downtime":round(random.uniform(12,24),1),
        "pedidos":random.randint(8,16),
        "inventario_liberado":random.randint(14000,24000),
        "inventario_bloqueado":random.randint(1600,4600),
        "ordenes_me":random.randint(5,13),
        "eventos_mii":random.randint(14,32),
        "servicios_cap":random.randint(7,16),
        "workflows_btp":random.randint(4,9),
        "score":round(random.uniform(72,86),1),
        "lotes_bloqueados":random.randint(3,7)
    }

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/kpis")
def api_kpis():
    return jsonify(kpis())

@app.route("/api/profile/<perfil>")
def api_profile(perfil):
    return jsonify({"perfil":perfil,"info":PROFILE[perfil],"preguntas":[q for q in QUESTIONS if q["perfil"]==perfil],"kpis":kpis()})

@app.route("/api/simulator/<sim>")
def api_simulator(sim):
    sim = sim.upper()
    simulators = {
        "ERP": {"nombre":"SAP ERP Packaging","respuesta":"Simulación ERP: inventario, pedidos, clientes, costos, compras, ventas, materiales y presupuesto.","endpoint":"/sap/erp/packaging/status","datos":{"inventario_liberado":random.randint(14000,24000),"pedidos_riesgo":random.randint(8,16),"costo_millar":"USD "+str(round(random.uniform(36.5,41.8),1)),"cliente_critico":"Retail Packaging Norte"}},
        "MII": {"nombre":"SAP MII Packaging","respuesta":"Simulación MII: OEE por línea, microparadas, scrap, velocidad, cambios de formato y eventos de planta.","endpoint":"/XMII/Illuminator?QueryTemplate=Packaging/Plant/GetEvents","datos":{"evento_critico":"Microparadas Flexo 3","downtime_horas":round(random.uniform(12,24),1),"oee_flexo3":str(round(random.uniform(60,76),1))+"%","alertas":random.randint(14,32)}},
        "ME": {"nombre":"SAP ME Packaging","respuesta":"Simulación ME: órdenes, lotes, avance, trazabilidad, bloqueos y ejecución de producción.","endpoint":"/ME/api/packaging-orders","datos":{"orden_critica":"ME-PKG-7312","avance":"61%","estado":"Atrasada","motivo":"Falta de sustrato + cambio de cliché"}},
        "CAP": {"nombre":"SAP CAP Packaging","respuesta":"Simulación CAP: servicios OData, reglas de priorización, capacidad, inventario y promesa comercial.","endpoint":"/cap/odata/v4/packaging","datos":{"servicio":"PackagingCopilotService","entidades":["ProductionOrder","LineKPI","QualityDefect","CustomerOrder","FinancialImpact"],"regla":"Priorizar por cliente + OTIF + margen + material disponible"}},
        "BTP": {"nombre":"SAP BTP Packaging","respuesta":"Simulación BTP: workflows, aprobaciones, alertas ejecutivas, liberación de lote y despacho prioritario.","endpoint":"/btp/workflow/packaging-tasks","datos":{"workflow":"Compra urgente de sustrato + liberación de lote","estado":"Pendiente aprobación","responsable":"Gerencia Operaciones","sla":"24 horas","alertas":random.randint(4,9)}}
    }
    return jsonify(simulators.get(sim, simulators["ERP"]))

@app.route("/api/actions")
def api_actions():
    return jsonify([
        {"prioridad":"Alta","area":"Operación","accion":"Recuperar OEE de Flexo 3","responsable":"Jefe Planta","color":"red"},
        {"prioridad":"Alta","area":"Calidad","accion":"Cerrar lotes bloqueados por color y adhesión","responsable":"QA Manager","color":"green"},
        {"prioridad":"Alta","area":"ME","accion":"Recuperar orden ME-PKG-7312","responsable":"Supervisor Producción","color":"blue"},
        {"prioridad":"Alta","area":"MII","accion":"Atacar microparadas y scrap de impresión","responsable":"Ingeniería de Proceso","color":"teal"},
        {"prioridad":"Media","area":"Finanzas","accion":"Reducir costo por millar y reproceso","responsable":"Controller","color":"yellow"},
        {"prioridad":"Alta","area":"BTP","accion":"Aprobar workflow de material urgente","responsable":"Gerencia","color":"purple"},
        {"prioridad":"Media","area":"CAP","accion":"Validar reglas de promesa comercial","responsable":"Arquitecto SAP","color":"pink"},
        {"prioridad":"Alta","area":"Comercial","accion":"Proteger clientes con pedidos críticos","responsable":"Gerente Comercial","color":"cyan"}
    ])

if __name__=="__main__":
    app.run(host="0.0.0.0",port=5000,debug=True)
