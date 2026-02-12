import streamlit as st
import pandas as pd
import plotly.express as px
import random
from datetime import datetime, timedelta

# --- 1. CONFIGURACIÓN GLOBAL ---
st.set_page_config(page_title="Bizneo Clone - Suite RRHH", layout="wide", page_icon="🏢")

# --- 2. BASE DE DATOS SIMULADA ---
if 'empleados' not in st.session_state:
    st.session_state.empleados = [
        {"id": 1, "nombre": "Ana García", "puesto": "Director Comercial", "foto": "https://randomuser.me/api/portraits/women/44.jpg", "desempeno": 3.5, "potencial": 4.0, "salario": 45000, "variable": 5000, "cursos": ["Negociación Avanzada"], "vacaciones": 22},
        {"id": 2, "nombre": "Carlos Ruiz", "puesto": "Desarrollador Senior", "foto": "https://randomuser.me/api/portraits/men/32.jpg", "desempeno": 4.8, "potencial": 2.5, "salario": 38000, "variable": 2000, "cursos": [], "vacaciones": 15},
        {"id": 3, "nombre": "Lucía Méndez", "puesto": "HR Manager", "foto": "https://randomuser.me/api/portraits/women/68.jpg", "desempeno": 2.5, "potencial": 3.0, "salario": 35000, "variable": 1000, "cursos": ["Gestión del Talento", "Excel Avanzado"], "vacaciones": 20},
        {"id": 4, "nombre": "Marcos Leal", "puesto": "Becario Marketing", "foto": "https://randomuser.me/api/portraits/men/12.jpg", "desempeno": 3.0, "potencial": 5.0, "salario": 12000, "variable": 0, "cursos": [], "vacaciones": 22},
    ]

# Historial de fichajes
if 'fichajes' not in st.session_state:
    st.session_state.fichajes = []

if 'encuestas_clima' not in st.session_state:
    datos_mock = []
    fecha_base = datetime.now() - timedelta(days=30)
    for i in range(30):
        datos_mock.append({
            "fecha": (fecha_base + timedelta(days=i)).strftime("%Y-%m-%d"),
            "puntuacion": random.choice([2, 3, 4, 5]),
            "departamento": random.choice(["Ventas", "IT", "RRHH"]),
            "comentario": "Buen ambiente" if random.random() > 0.8 else ""
        })
    st.session_state.encuestas_clima = datos_mock

# --- 3. MENÚ LATERAL ---
st.sidebar.title("💎 HR Suite")
modulo = st.sidebar.radio("Navegación:", 
                          ["🏠 Inicio", "🕒 Fichaje y Turnos", "📊 Evaluación 360", "☀️ Clima Laboral", "💰 Compensación", "🎓 Formación IA"])
st.sidebar.divider()

# ==========================================
# MÓDULO 0: INICIO
# ==========================================
if modulo == "🏠 Inicio":
    st.title("Bienvenido a tu Portal de RRHH")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Empleados", len(st.session_state.empleados))
    col2.metric("Clima", "4.2 / 5.0")
    col3.metric("Masa Salarial", "130k €")
    col4.metric("Fichajes Hoy", len([f for f in st.session_state.fichajes if f['fecha'] == datetime.now().strftime("%Y-%m-%d")]))
    st.success("Sistema operativo al 100%.")

# ==========================================
# MÓDULO NUEVO: FICHAJE Y VACACIONES
# ==========================================
elif modulo == "🕒 Fichaje y Turnos":
    st.title("Portal del Empleado: Tiempo")
    
    nombres = [e["nombre"] for e in st.session_state.empleados]
    usuario_fichaje = st.selectbox("Identificarse como:", nombres)
    
    tab_fichaje, tab_vacaciones = st.tabs(["⏱️ Registro Horario", "🏖️ Solicitar Vacaciones"])
    
    with tab_fichaje:
        st.subheader(f"Registro de Jornada - {datetime.now().strftime('%d/%m/%Y')}")
        col_btn1, col_btn2 = st.columns(2)
        
        # Lógica de Fichaje
        ultimo_fichaje = next((f for f in reversed(st.session_state.fichajes) if f["usuario"] == usuario_fichaje), None)
        estado_actual = "Fuera"
        if ultimo_fichaje and ultimo_fichaje["tipo"] == "Entrada":
            estado_actual = "Dentro"
        
        with col_btn1:
            if estado_actual == "Fuera":
                if st.button("🟢 ENTRAR A TRABAJAR", use_container_width=True):
                    st.session_state.fichajes.append({"usuario": usuario_fichaje, "fecha": datetime.now().strftime("%Y-%m-%d"), "hora": datetime.now().strftime("%H:%M"), "tipo": "Entrada"})
                    st.balloons()
                    st.rerun()
            else:
                st.info(f"Trabajando desde las {ultimo_fichaje['hora']}")
                
        with col_btn2:
            if estado_actual == "Dentro":
                if st.button("🔴 SALIR / PAUSA", use_container_width=True):
                    st.session_state.fichajes.append({"usuario": usuario_fichaje, "fecha": datetime.now().strftime("%Y-%m-%d"), "hora": datetime.now().strftime("%H:%M"), "tipo": "Salida"})
                    st.success("Jornada finalizada.")
                    st.rerun()
            else:
                st.write("Debes entrar primero.")

        st.divider()
        st.write("### Mis Registros Recientes")
        mis_fichajes = [f for f in st.session_state.fichajes if f["usuario"] == usuario_fichaje]
        if mis_fichajes:
            st.dataframe(pd.DataFrame(mis_fichajes).sort_values(by="hora", ascending=False), use_container_width=True)
        else:
            st.info("No hay registros hoy.")

    with tab_vacaciones:
        emp_vac = next(e for e in st.session_state.empleados if e["nombre"] == usuario_fichaje)
        st.metric("Días de Vacaciones Disponibles", emp_vac.get("vacaciones", 22))
        
        c1, c2 = st.columns(2)
        ini = c1.date_input("Desde")
        fin = c2.date_input("Hasta")
        
        if st.button("Solicitar Días"):
            dias = (fin - ini).days + 1
            if dias > 0 and dias <= emp_vac["vacaciones"]:
                emp_vac["vacaciones"] -= dias
                st.success(f"¡Solicitud Aprobada Automáticamente! Te quedan {emp_vac['vacaciones']} días.")
                st.rerun()
            else:
                st.error("Error: Fechas inválidas o saldo insuficiente.")

# ==========================================
# MÓDULO 1: EVALUACIÓN
# ==========================================
elif modulo == "📊 Evaluación 360":
    st.title("Gestión del Desempeño")
    tab1, tab2 = st.tabs(["📝 Realizar Evaluación", "📈 Matriz 9-Box"])
    with tab1:
        nombres = [e["nombre"] for e in st.session_state.empleados]
        seleccionado = st.selectbox("Colaborador:", nombres)
        emp = next(e for e in st.session_state.empleados if e["nombre"] == seleccionado)
        col_a, col_b = st.columns([1, 3])
        with col_a: st.image(emp["foto"], width=100)
        with col_b:
            d = st.slider("Desempeño (KPIs)", 1.0, 5.0, float(emp["desempeno"]))
            p = st.slider("Potencial (Competencias)", 1.0, 5.0, float(emp["potencial"]))
            if st.button("Guardar"):
                emp["desempeno"] = d
                emp["potencial"] = p
                st.success("Guardado")
    with tab2:
        df = pd.DataFrame(st.session_state.empleados)
        fig = px.scatter(df, x="desempeno", y="potencial", text="nombre", 
                         title="Matriz de Talento", color="puesto", range_x=[0,5.5], range_y=[0,5.5])
        fig.add_hline(y=2.5, line_dash="dot"); fig.add_vline(x=2.5, line_dash="dot")
        st.plotly_chart(fig, use_container_width=True)

# ==========================================
# MÓDULO 2: CLIMA
# ==========================================
elif modulo == "☀️ Clima Laboral":
    st.title("Termómetro de Clima")
    vista = st.radio("Modo:", ["Encuesta", "Resultados"], horizontal=True)
    if vista == "Encuesta":
        voto = st.select_slider("¿Cómo estás?", ["😫", "😕", "😐", "🙂", "🤩"], value="😐")
        if st.button("Enviar Voto"):
            st.session_state.encuestas_clima.append({"fecha": datetime.now().strftime("%Y-%m-%d"), "puntuacion": 3, "departamento": "Gral", "comentario": ""})
            st.success("Gracias!")
    else:
        df = pd.DataFrame(st.session_state.encuestas_clima)
        st.metric("Felicidad", f"{df['puntuacion'].mean():.1f}")
        st.plotly_chart(px.line(df.groupby("fecha")["puntuacion"].mean().reset_index(), x="fecha", y="puntuacion"), use_container_width=True)

# ==========================================
# MÓDULO 3: COMPENSACIÓN
# ==========================================
elif modulo == "💰 Compensación":
    st.title("Compensación Total")
    nombres = [e["nombre"] for e in st.session_state.empleados]
    usuario = st.selectbox("Empleado:", nombres)
    datos = next(e for e in st.session_state.empleados if e["nombre"] == usuario)
    total = datos["salario"] + datos["variable"] + 7500 # Beneficios fijos
    c1, c2 = st.columns(2)
    c1.metric("Salario Nómina", f"{datos['salario']} €")
    c2.metric("Paquete Total", f"{total} €", delta="Beneficios incluidos")
    st.progress(datos["salario"]/total, text="Tu salario base es solo una parte del total")

# ==========================================
# MÓDULO 4: FORMACIÓN
# ==========================================
elif modulo == "🎓 Formación IA":
    st.title("Plan de Carrera Inteligente")
    st.markdown("El sistema detecta GAPs de competencias y sugiere cursos automáticamente.")
    col_izq, col_der = st.columns([1, 2])
    with col_izq:
        nombres = [e["nombre"] for e in st.session_state.empleados]
        me = st.selectbox("Ver plan de:", nombres)
        usuario = next(e for e in st.session_state.empleados if e["nombre"] == me)
        st.image(usuario["foto"], width=80)
        sugerencias = []
        if usuario["desempeno"] < 3.0:
            sugerencias.append("⚡ Curso: Gestión del Tiempo")
            sugerencias.append("⚡ Curso: Herramientas Técnicas")
            estado = "Refuerzo Técnico"
        elif usuario["potencial"] > 4.0:
            sugerencias.append("⭐ PDD: Programa Directivo")
            sugerencias.append("⭐ Mentoring con CEO")
            estado = "High Potential (HiPo)"
        else:
            sugerencias.append("📚 Inglés de Negocios")
            estado = "Desarrollo Continuo"
        st.info(f"Estado: {estado}")

    with col_der:
        if sugerencias:
            for curso in sugerencias:
                with st.expander(curso, expanded=True):
                    if st.button(f"Inscribirme a {curso.split(':')[0]}"):
                        st.toast("Solicitud enviada")
        else:
            st.write("No hay cursos urgentes.")
        st.divider()
        st.write("### Mis Cursos")
        for c in usuario["cursos"]:
            st.write(f"📖 {c}")
            st.progress(random.randint(10, 90))