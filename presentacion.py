"""
Presentación de la defensa (15 min) - Grupo 7, DADIA UTEC.

    streamlit run presentacion.py

Una sola página scrolleable, guía visual de la defensa (el guion se dice en voz):
1 Problema · 2 Bases de datos · 3 EDA · 4 Modelo · 5 Índice de demanda
6 20 paradas x 5 variantes · 7 App (embebida en vivo) · 8 Limitaciones y cierre.

No carga los 25,9 M de registros: usa la tabla de día típico de la app (data/) y cifras
del informe guardadas en data/presentacion/ (ver data/presentacion/README.md).
"""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Defensa | ¿Cuánta gente sube?", page_icon="🚌", layout="wide",
                   initial_sidebar_state="collapsed")

import app as stm  # noqa: E402  (la app; al importarla no se dibuja nada)

DATOS = Path(__file__).parent / "data" / "presentacion"

# Quién presenta cada sección. Completar con el nombre y aparece una etiqueta arriba del título.
ORADORES = {
    1: "",  # Problema
    2: "",  # Bases de datos
    3: "",  # EDA
    4: "",  # Modelo
    5: "",  # Índice de demanda
    6: "",  # 20 paradas y 5 variantes
    7: "",  # App
    8: "",  # Limitaciones y cierre
}

SECCIONES = [(1, "Problema"), (2, "Datos"), (3, "EDA"), (4, "Modelo"), (5, "Índice"),
             (6, "20 × 5"), (7, "App"), (8, "Cierre")]

# Colores: tinta y amarillo de la app, niveles de demanda de la app, y una serie categórica validada.
TINTA, GRIS, GRIS_CLARO, AMARILLO = "#14181F", "#4A5260", "#C9CED6", "#F2B705"
AZUL, TEAL, VIOLETA, VERDE = "#225EA8", "#0F9BB0", "#8E6CE8", "#6AA84F"
COLOR_TIPO = {"habil": AZUL, "sabado": TEAL, "domingo": VERDE, "turismo": VIOLETA}
NOMBRE_TIPO = {"habil": "Día hábil", "sabado": "Sábado", "domingo": "Domingo",
               "turismo": "Día hábil (Semana de Turismo)"}
# Score socioeconómico del barrio (ECH): rampa secuencial, igual que el mapa.
COLOR_SCORE = {"Bajo": "#C7E9B4", "Medio bajo": "#7FCDBB", "Medio": "#1D91C0", "Medio alto": "#225EA8",
               "Alto": "#0C1E5A", "Sin muestra": "#E0E0E0"}
CONFIG = {"displayModeBar": False, "responsive": True}
num = stm.num


# ------------------------------------------------------------------
# ESTILO
# ------------------------------------------------------------------

st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">
<style>
html, body, [class*="css"], .stApp { font-family: Inter, system-ui, sans-serif; }
.stApp { background: #F4F5F7; }
header[data-testid="stHeader"], [data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none; }
.block-container { padding-top: 0 !important; max-width: 1180px; }
html { scroll-behavior: smooth; }
.nav { position: sticky; top: 0; z-index: 999; background: rgba(20,24,31,.96); border-radius: 0 0 14px 14px;
       display: flex; gap: 4px; padding: 8px 10px; overflow-x: auto; margin-bottom: 8px; }
.nav a { color: #C9CED6 !important; text-decoration: none !important; font-size: 14px; font-weight: 600;
         padding: 6px 12px; border-radius: 999px; white-space: nowrap; }
.nav a:hover { background: #F2B705; color: #14181F !important; }
.nav b { color: #F2B705; margin-right: 4px; }
.ancla { scroll-margin-top: 70px; }
.hero { background: #14181F; color: #fff; border-radius: 20px; padding: 64px 52px; margin: 8px 0 28px; }
.hero-k { color: #F2B705; font-weight: 700; letter-spacing: .08em; font-size: 14px; }
.hero-t { font-family: 'Space Grotesk', Inter, sans-serif; font-size: 60px; line-height: 1.03; font-weight: 700;
          margin: 16px 0 20px; }
.hero-t span { color: #F2B705; }
.hero-s { font-size: 26px; color: #C9CED6; max-width: 820px; line-height: 1.35; }
.hero-p { margin-top: 34px; font-size: 14px; color: #8A929E; }
.sec { margin: 80px 0 14px; }
.sec-n { font-family: 'Space Grotesk', Inter, sans-serif; font-size: 15px; font-weight: 700; color: #4A5260;
         letter-spacing: .1em; }
.sec-t { font-family: 'Space Grotesk', Inter, sans-serif; font-size: 44px; font-weight: 700; color: #14181F;
         line-height: 1.1; margin: 4px 0 8px; }
.frase { font-family: 'Space Grotesk', Inter, sans-serif; font-size: 26px; font-weight: 600; color: #2A303A;
         line-height: 1.3; max-width: 980px; margin: 4px 0 18px; }
.frase span { background: linear-gradient(transparent 72%, #F2B70599 72%); padding: 0 2px; }
.orador { display: inline-block; background: #F2B705; color: #14181F; font-weight: 700; font-size: 13px;
          padding: 3px 12px; border-radius: 999px; margin-left: 10px; vertical-align: middle; }
.sub { font-family: 'Space Grotesk', Inter, sans-serif; font-size: 28px; font-weight: 700; color: #14181F;
       margin: 44px 0 10px; }
.sub small { font-size: 16px; font-weight: 600; color: #8A929E; margin-right: 10px; }
.kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 14px; margin: 10px 0 14px; }
.kpi { background: #fff; border: 1px solid #E2E5EA; border-radius: 16px; padding: 18px 20px; }
.kpi-v { font-family: 'Space Grotesk', Inter, sans-serif; font-size: 40px; font-weight: 700; color: #14181F;
         line-height: 1.05; }
.kpi-l { font-size: 16px; color: #4A5260; margin-top: 6px; line-height: 1.35; }
.kpi.acento { border-top: 5px solid #F2B705; }
.pasos { display: flex; gap: 10px; flex-wrap: wrap; align-items: stretch; margin: 14px 0; }
.paso { flex: 1 1 150px; background: #fff; border: 1px solid #E2E5EA; border-radius: 14px; padding: 16px 18px; }
.paso-v { font-family: 'Space Grotesk', Inter, sans-serif; font-size: 30px; font-weight: 700; color: #14181F; }
.paso-l { font-size: 15px; color: #4A5260; line-height: 1.35; }
.flecha { align-self: center; font-size: 28px; color: #8A929E; }
.igual { display: flex; gap: 14px; align-items: center; flex-wrap: wrap; font-family: 'Space Grotesk', Inter, sans-serif;
         font-size: 40px; font-weight: 700; color: #14181F; margin: 6px 0 12px; }
.igual span.ne { color: #B53A22; }
.vs { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin: 6px 0 18px; }
.vs > div { background: #fff; border: 1px solid #E2E5EA; border-radius: 16px; padding: 22px 24px;
          font-family: 'Space Grotesk', Inter, sans-serif; font-size: 26px; font-weight: 700; color: #14181F; }
.vs > .si { border-left: 8px solid #2F7A4C; } .vs > .no { border-left: 8px solid #B53A22; }
.chips { display: flex; gap: 10px; flex-wrap: wrap; margin: 6px 0 18px; }
.chips span { background: #fff; border: 1px solid #E2E5EA; border-radius: 999px; padding: 10px 18px;
              font-size: 18px; font-weight: 600; color: #14181F; }
.banner { background: #14181F; color: #fff; border-radius: 20px; padding: 38px 46px; margin: 26px 0 10px; }
.banner-t { font-family: 'Space Grotesk', Inter, sans-serif; font-size: 34px; line-height: 1.2; font-weight: 700; }
.banner-t span { color: #F2B705; }
.marco-app { border-top: 3px dashed #F2B705; color: #8A6A00; font-weight: 700; font-size: 13px; letter-spacing: .08em;
             padding: 8px 0; margin: 12px 0; text-align: center; }
div[data-testid="stVerticalBlockBorderWrapper"] { background: #fff; border-radius: 16px; }
</style>
""", unsafe_allow_html=True)


def html(s: str):
    st.markdown(s, unsafe_allow_html=True)


def nav():
    links = "".join(f"<a href='#s{n}'><b>{n}</b>{t}</a>" for n, t in SECCIONES)
    html(f"<div class='nav'><a href='#inicio'><b>↑</b></a>{links}</div>")


def seccion(n: int, titulo: str, frase: str = ""):
    orador = f"<span class='orador'>🎤 {ORADORES[n]}</span>" if ORADORES.get(n) else ""
    html(f"<div id='s{n}' class='ancla sec'><div class='sec-n'>{n:02d} / 08{orador}</div>"
         f"<div class='sec-t'>{titulo}</div>" + (f"<div class='frase'>{frase}</div>" if frase else "") + "</div>")


def kpis(items, acento=(), chico=False):
    estilo_v = " style='font-size:28px'" if chico else ""
    cajas = "".join(f"<div class='kpi{' acento' if i in acento else ''}'><div class='kpi-v'{estilo_v}>{v}</div>"
                    f"<div class='kpi-l'>{l}</div></div>" for i, (v, l) in enumerate(items))
    html(f"<div class='kpis'>{cajas}</div>")


def sub(titulo: str, numero: str = ""):
    html(f"<div class='sub'>{f'<small>{numero}</small>' if numero else ''}{titulo}</div>")


def lienzo(fig: go.Figure, alto: int = 420, **kw) -> go.Figure:
    """Formato común: legible proyectado, grilla suave, sin barra de herramientas."""
    fig.update_layout(height=alto, margin=dict(l=10, r=10, t=30, b=10), plot_bgcolor="#FFFFFF",
                      paper_bgcolor="#FFFFFF", font=dict(family="Inter, sans-serif", size=16, color=TINTA),
                      hoverlabel=dict(font_size=15, font_family="Inter, sans-serif"), separators=",.",
                      legend=dict(orientation="h", y=1.08, x=0, font=dict(size=15)))
    fig.update_xaxes(showgrid=False, linecolor=GRIS_CLARO, tickfont=dict(size=14, color=GRIS))
    fig.update_yaxes(gridcolor="#ECEEF2", zeroline=False, tickfont=dict(size=14, color=GRIS))
    fig.update_layout(**kw)
    return fig


def grafico(fig, alto=420, **kw):
    with st.container(border=True):
        st.plotly_chart(lienzo(fig, alto, **kw), width="stretch", config=CONFIG)


@st.cache_data
def leer(nombre: str) -> pd.DataFrame:
    return pd.read_csv(DATOS / nombre)


TABLA = stm.TABLA
CON_BUS = TABLA[TABLA.salidas > 0]   # las 5.289 horas con al menos un ómnibus programado


# ------------------------------------------------------------------
# PORTADA
# ------------------------------------------------------------------

html("<div id='inicio'></div>")
nav()
html("""
<div class="hero">
  <div class="hero-k">PROYECTO FINAL · DIPLOMA EN ANALÍTICA DE DATOS E IA APLICADA</div>
  <div class="hero-t">25,9 M de filas <span>→</span> una app</div>
  <div class="hero-t" style="font-size:46px;margin-top:0">A esta hora y en esta parada,<br>
  <span>¿cuánta gente sube a mi línea?</span></div>
  <div class="hero-p">Grupo 7 · Fabrizio Bengoechea · Maite de los Santos · Tutor: Andrés Pio · UTEC – Tecnológico de Monterrey</div>
</div>
""")


# ------------------------------------------------------------------
# 1. PROBLEMA
# ------------------------------------------------------------------

seccion(1, "El problema", "¿Va a subir <span>mucha gente</span> en esta parada al mismo ómnibus?")
html("""
<div class="vs">
  <div class="si">✓ Cuándo llega el ómnibus<div class="kpi-l">lo que ya informan las apps de Montevideo</div></div>
  <div class="no">✗ Cuánta gente suele subir<div class="kpi-l">nadie lo informa · Google Maps sí, en otras ciudades</div></div>
</div>""")
kpis([("🧍 Quien viaja", "¿sube mucha gente a mi línea, acá y ahora? → <b>la app</b>"),
      ("🗺️ Quien planifica", "¿dónde y cuándo la demanda presiona sobre la oferta? → <b>evidencia</b>")],
     acento=(0,), chico=True)


# ------------------------------------------------------------------
# 2. BASES DE DATOS
# ------------------------------------------------------------------

seccion(2, "Bases de datos", "STM marzo 2026 · <span>1 fila = 1 ascenso</span>")
html("<div class='igual'>Ascenso <span class='ne'>≠</span> persona <span class='ne'>≠</span> viaje</div>")
c1, c2 = st.columns([1.5, 1], gap="medium")
with c1:
    unidades = pd.DataFrame({"unidad": ["Viajes", "Ascensos", "Pasajeros"],
                             "valor": [19_819_589, 25_888_128, 26_719_262]})
    fig = go.Figure(go.Bar(
        y=unidades["unidad"], x=unidades["valor"], orientation="h",
        marker=dict(color=[GRIS_CLARO, AZUL, GRIS_CLARO], cornerradius=4), cliponaxis=False,
        text=[f"{v / 1e6:.1f} M".replace(".", ",") for v in unidades["valor"]], textposition="outside",
        textfont=dict(size=20, color=TINTA), hovertemplate="%{y}: %{x:,.0f}<extra></extra>"))
    grafico(fig, 280, xaxis=dict(visible=False, range=[0, 31e6]), yaxis=dict(tickfont=dict(size=18, color=TINTA)))
with c2:
    kpis([("1,31", "tramos por viaje"), ("97 %", "de los ascensos = 1 persona")], acento=(0,))

sub("+ cruzada con")
html("""<div class="chips"><span>📍 Paradas</span><span>🗺️ Recorridos</span><span>🕒 Horarios (oferta)</span>
<span>🏘️ ECH (barrios)</span></div>""")

sub("Optimización")
c1, c2 = st.columns([1.5, 1], gap="medium")
with c1:
    fig = go.Figure(go.Bar(
        y=["Optimizado", "Original"], x=[1.48, 2.93], orientation="h", cliponaxis=False,
        marker=dict(color=[AMARILLO, GRIS_CLARO], cornerradius=4), text=["1,48 GB", "2,93 GB"],
        textposition="outside", textfont=dict(size=20, color=TINTA), hovertemplate="%{y}: %{x} GB<extra></extra>"))
    grafico(fig, 200, xaxis=dict(visible=False, range=[0, 3.5]), yaxis=dict(tickfont=dict(size=18, color=TINTA)))
with c2:
    kpis([("−50 %", "sin perder un registro"), ("0", "filas eliminadas")], acento=(0,))


# ------------------------------------------------------------------
# 3. EDA
# ------------------------------------------------------------------

seccion(3, "Análisis exploratorio")

# 3.1 Regularidad
dias = leer("ascensos_por_dia.csv")
dias["fecha"] = pd.to_datetime(dias["fecha"])
DIAS_SEM = ["Lu", "Ma", "Mi", "Ju", "Vi", "Sá", "Do"]
sub("Regularidad", "1")
kpis([("≈ 1 M", "ascensos por día hábil"), ("3,7 %", "variación entre días hábiles"),
      ("½", "un sábado"), ("⅓", "un domingo")], acento=(1,))
fig = go.Figure()
for tipo in ["habil", "sabado", "domingo", "turismo"]:
    d = dias[dias.tipo == tipo]
    fig.add_trace(go.Bar(
        x=d["fecha"].dt.day, y=d["ascensos"], name=NOMBRE_TIPO[tipo], width=0.8,
        marker=dict(color=COLOR_TIPO[tipo], cornerradius=4),
        customdata=[DIAS_SEM[f.weekday()] for f in d["fecha"]],
        hovertemplate="%{customdata} %{x}/3 · %{y:,.0f} ascensos<extra>" + NOMBRE_TIPO[tipo] + "</extra>"))
fig.add_hline(y=1_044_684, line=dict(color=TINTA, width=1.5, dash="dot"),
              annotation=dict(text="Promedio hábil: 1.044.684", font=dict(size=14, color=TINTA),
                              xanchor="left", x=0, yanchor="bottom"))
fig.add_annotation(x=30.5, y=690_000, text="Turismo<br>−36 %", showarrow=False, yanchor="bottom",
                   font=dict(size=14, color=GRIS))
grafico(fig, 430, barmode="overlay", bargap=0.18,
        xaxis=dict(tickmode="array", tickvals=list(range(1, 32)), tickfont=dict(size=12),
                   ticktext=[f"{f.day}<br>{DIAS_SEM[f.weekday()]}" for f in dias["fecha"]]),
        yaxis=dict(tickformat=",.0f"))

# 3.2 Tipos de usuario
grupos = leer("grupos_usuario.csv").sort_values("ascensos")
grupos["pct"] = grupos["ascensos"] / grupos["ascensos"].sum() * 100
sub("Tipos de usuario", "2")
c1, c2 = st.columns([1.6, 1], gap="medium")
with c1:
    color_g = [AZUL if g == "Usuario corriente" else TEAL if g == "Estudiante" else GRIS_CLARO
               for g in grupos["grupo"]]
    fig = go.Figure(go.Bar(
        y=grupos["grupo"], x=grupos["pct"], orientation="h", marker=dict(color=color_g, cornerradius=4),
        text=[(f"{p:.1f} %" if p >= 0.1 else f"{p:.2f} %").replace(".", ",") for p in grupos["pct"]],
        textposition="outside", cliponaxis=False, textfont=dict(size=15, color=TINTA), customdata=grupos["ascensos"],
        hovertemplate="%{y}: %{customdata:,.0f} ascensos<extra></extra>"))
    grafico(fig, 400, xaxis=dict(visible=False, range=[0, 62]))
with c2:
    kpis([("53 %", "usuario corriente"), ("26 %", "estudiantes")], acento=(0,))

# 3.3 Picos horarios
hora_g = leer("ascensos_hora_grupo.csv")
sub("Tres picos: 7 · 13 · 17 h", "3")
fig = go.Figure()
for col, nombre, color in [("usuario_corriente", "Usuario corriente", AZUL), ("estudiante", "Estudiante", TEAL)]:
    fig.add_trace(go.Scatter(
        x=hora_g["hora"], y=hora_g[col], name=nombre, mode="lines+markers", line=dict(color=color, width=3),
        marker=dict(size=8, line=dict(color="#fff", width=2)),
        hovertemplate="%{x}:00 · ≈ %{y:,.0f} ascensos<extra>" + nombre + "</extra>"))
for h in (7, 13, 17):
    fig.add_vrect(x0=h - 0.45, x1=h + 0.45, fillcolor=AMARILLO, opacity=0.2, line_width=0, layer="below")
    fig.add_annotation(x=h, y=48_000, text=f"<b>{h} h</b>", showarrow=False, font=dict(size=18, color=TINTA))
grafico(fig, 440, hovermode="x unified",
        xaxis=dict(tickmode="array", tickvals=list(range(24)), title="Hora · día hábil"),
        yaxis=dict(range=[0, 51_000], tickformat=",.0f"))

# 3.4 Concentración
conc = leer("concentracion_paradas.csv")
sub("Concentración", "4")
c1, c2 = st.columns([1.6, 1], gap="medium")
with c1:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[0, 100], y=[0, 100], mode="lines", name="Reparto igualitario",
                             line=dict(color=GRIS_CLARO, dash="dash", width=2), hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=conc["pct_paradas"], y=conc["pct_ascensos"], mode="lines", name="Paradas",
                             line=dict(color=AZUL, width=3, shape="spline"), fill="tonexty",
                             fillcolor="rgba(34,94,168,0.08)", hoverinfo="skip"))
    hitos = [(1.9, 25, "90 paradas"), (7.0, 50, "336 paradas"), (22.5, 80, "1.082 paradas")]
    fig.add_trace(go.Scatter(
        x=[h[0] for h in hitos], y=[h[1] for h in hitos], mode="markers+text", showlegend=False,
        marker=dict(size=14, color=AMARILLO, line=dict(color=TINTA, width=2)),
        text=[f"  <b>{y} %</b> en {t}" for x, y, t in hitos], textposition="middle right",
        textfont=dict(size=17, color=TINTA), hovertemplate="%{x} % de las paradas<extra></extra>"))
    grafico(fig, 430, xaxis=dict(title="% de paradas (de mayor a menor)", ticksuffix=" %", range=[0, 100]),
            yaxis=dict(title="% de ascensos", ticksuffix=" %", range=[0, 102]))
with c2:
    kpis([("25 %", "de los ascensos en el <b>2 %</b> de las paradas"),
          ("90", "paradas de ~4.800")], acento=(0,))
    html("<div class='chips'><span>Portones</span><span>Paso Molino</span><span>Terminal Colón</span></div>")

# 3.5 ECH
sub("Cruce con la ECH", "5")
c1, c2 = st.columns([1.35, 1], gap="medium")
with c1:
    with st.container(border=True):
        st.image(str(DATOS / "mapa_ech_top20.png"), width="stretch")
with c2:
    kpis([("débil", "relación demanda ↔ nivel socioeconómico del barrio<br>(Spearman 0,08 – 0,22)")], acento=(0,))
    html("<div class='frase' style='font-size:22px'>Pesa la <span>función de la parada</span>, no el barrio</div>")
c1, c2 = st.columns([1.7, 1], gap="medium")
with c1:
    with st.container(border=True):
        st.image(str(DATOS / "mapa_ech_lineas.png"), width="stretch")
with c2:
    html("<div class='frase' style='font-size:22px'>Las 5 líneas más usadas van de la <span>periferia</span> "
         "(nivel bajo) al <span>centro</span> (nivel alto)</div>")
    kpis([("🧑‍💼 → 🏙️", "suponemos: viajes al trabajo")], acento=(0,), chico=True)


# ------------------------------------------------------------------
# 4. MODELO
# ------------------------------------------------------------------

seccion(4, "Modelo", "Gradient Boosting · entrena días <span>1–21</span> · testea <span>22–31</span>")
c1, c2 = st.columns([1.4, 1], gap="medium")
with c1:
    fig = go.Figure()
    for nombre, vals, color in [("Día típico (promedio)", [5.79, 10.29], GRIS_CLARO),
                                ("Gradient Boosting", [5.43, 9.22], AZUL)]:
        fig.add_trace(go.Bar(
            x=["MAE", "RMSE"], y=vals, name=nombre, marker=dict(color=color, cornerradius=4),
            text=[num(v, 2) for v in vals], textposition="outside", textfont=dict(size=20, color=TINTA),
            cliponaxis=False, hovertemplate="%{x}: %{y:.2f} personas por hora<extra>" + nombre + "</extra>"))
    grafico(fig, 400, barmode="group", bargap=0.35, bargroupgap=0.08,
            yaxis=dict(title="personas por hora", range=[0, 12.5]), xaxis=dict(tickfont=dict(size=18, color=TINTA)))
with c2:
    kpis([("−6 %", "error (MAE 5,79 → 5,43)"), ("61,2 → 61,6 %", "exactitud del nivel: <b>&lt; 1 punto</b>")],
         acento=(1,))
html("<div class='banner'><div class='banner-t'>La demanda es tan regular que <span>el promedio ya acierta</span>"
     " → usamos el día típico</div></div>")


# ------------------------------------------------------------------
# 5. ÍNDICE DE DEMANDA
# ------------------------------------------------------------------

seccion(5, "Índice de demanda", "Ómnibus de <span>70 personas = 100 %</span>")
html(f"""
<div class="kpis">
  <div class="kpi" style="border-left:10px solid {stm.COLOR['baja']}"><div class="kpi-v">Baja</div>
    <div class="kpi-l">&lt; 5 % · menos de 3,5 personas</div></div>
  <div class="kpi" style="border-left:10px solid {stm.COLOR['media']}"><div class="kpi-v">Media</div>
    <div class="kpi-l">5 – 10 % · 3,5 a 7 personas</div></div>
  <div class="kpi" style="border-left:10px solid {stm.COLOR['alta']}"><div class="kpi-v">Alta</div>
    <div class="kpi-l">≥ 10 % · 7 personas o más</div></div>
</div>
<div class="chips"><span>personas que suben por hora ÷ ómnibus programados ÷ 70</span></div>
""")

sub("4 umbrales probados")
OPCIONES = {"15 % / 30 %": (0.15, 0.30), "6 % / 12 %": (0.06, 0.12), "5 % / 10 % ✓": (0.05, 0.10),
            "4,5 % / 8,5 %": (0.045, 0.085)}
elegido = st.segmented_control("Umbrales (media / alta)", list(OPCIONES), default="5 % / 10 % ✓",
                               key="umbral_pres", label_visibility="collapsed") or "5 % / 10 % ✓"
um, ua = OPCIONES[elegido]
carga = CON_BUS["indice"] / stm.CAPACIDAD
reparto = {"baja": (carga < um).mean(), "media": ((carga >= um) & (carga < ua)).mean(), "alta": (carga >= ua).mean()}
pico = CON_BUS[(CON_BUS.tipo_dia == "habil") & CON_BUS.hora.isin([7, 8, 12, 13, 17, 18])]
alta_pico = (pico["indice"] / stm.CAPACIDAD >= ua).mean()
c1, c2 = st.columns([1.6, 1], gap="medium")
with c1:
    fig = go.Figure()
    for k in ["baja", "media", "alta"]:
        fig.add_trace(go.Bar(
            y=["Horas"], x=[reparto[k] * 100], name=stm.NOMBRE_NIVEL[k], orientation="h",
            marker=dict(color=stm.COLOR[k], line=dict(color="#fff", width=2)),
            text=f"{stm.NOMBRE_NIVEL[k]}<br><b>{reparto[k] * 100:.0f} %</b>" if reparto[k] > 0.04 else "",
            textposition="inside", insidetextanchor="middle", textfont=dict(size=22, color=stm.TEXTO_SOBRE[k]),
            hovertemplate=f"{stm.NOMBRE_NIVEL[k]}: %{{x:.1f}} % de las horas<extra></extra>"))
    grafico(fig, 200, barmode="stack", showlegend=False, xaxis=dict(visible=False, range=[0, 100]),
            yaxis=dict(visible=False), margin=dict(l=0, r=0, t=0, b=0))
with c2:
    kpis([(f"{alta_pico * 100:.0f} %", "horas pico en nivel <b>alto</b>")], acento=(0,))

sub("Personas que suben por ómnibus")
x = CON_BUS["indice"].clip(upper=30)
cuenta, bordes = np.histogram(x, bins=np.arange(0, 30.5, 0.5))
centros = (bordes[:-1] + bordes[1:]) / 2
nivel_b = np.where(centros / stm.CAPACIDAD >= ua, "alta", np.where(centros / stm.CAPACIDAD >= um, "media", "baja"))
fig = go.Figure(go.Bar(
    x=centros, y=cuenta, marker=dict(color=[stm.COLOR[n] for n in nivel_b]), width=0.46,
    customdata=np.stack([bordes[:-1], bordes[1:]], axis=-1),
    hovertemplate="%{customdata[0]:.1f} a %{customdata[1]:.1f} personas por ómnibus: %{y} horas<extra></extra>"))
for v in (um * 70, ua * 70):
    fig.add_vline(x=v, line=dict(color=TINTA, width=2, dash="dot"),
                  annotation=dict(text=f"{num(v)}", font=dict(size=15), yanchor="top", y=1))
c1, c2 = st.columns([1.9, 1], gap="medium")
with c1:
    grafico(fig, 360, showlegend=False, bargap=0.05, xaxis=dict(title="personas por ómnibus (30+ al final)"),
            yaxis=dict(title="horas"))
with c2:
    kpis([("4,4", "mediana"), ("10,7", "90 % de las horas por debajo")], acento=(0,))
html("<div class='banner'><div class='banner-t'>Mucha gente con mucha frecuencia puede estar mejor que poca gente "
     "con pocos ómnibus: <span>demanda + oferta</span></div></div>")


# ------------------------------------------------------------------
# 6. 20 PARADAS Y 5 VARIANTES
# ------------------------------------------------------------------

seccion(6, "20 paradas × 5 variantes", "Límite de memoria + <span>ahí está la demanda</span>")
html("""
<div class="pasos">
  <div class="paso"><div class="paso-v">25,9 M</div><div class="paso-l">ascensos</div></div>
  <div class="flecha">→</div>
  <div class="paso"><div class="paso-v">20</div><div class="paso-l">paradas · 9 % del sistema</div></div>
  <div class="flecha">→</div>
  <div class="paso"><div class="paso-v">× 5</div><div class="paso-l">variantes · 56,3 % de sus pasajeros</div></div>
  <div class="flecha">→</div>
  <div class="paso" style="border-top:5px solid #F2B705"><div class="paso-v">100</div><div class="paso-l">combinaciones</div></div>
</div>""")

# Mapa sin teselas (no depende de internet): recorridos de las 100 combinaciones + las 20 paradas.
par = stm.PARADAS.copy()
hab = TABLA[TABLA.tipo_dia == "habil"]
por_parada = hab.drop_duplicates(["codigo_parada", "hora"]).groupby("codigo_parada")["total_parada"].sum()
par["pasajeros"] = par["codigo_parada"].map(por_parada)
par["dir"] = par["codigo_parada"].map(stm.DIRECCION)
fig = go.Figure()
lats, lons = [], []
for r in stm.RECORRIDOS.drop_duplicates("sevar_codigo").itertuples():
    lats += stm.a_lista(r.lat) + [None]
    lons += stm.a_lista(r.lon) + [None]
fig.add_trace(go.Scatter(x=lons, y=lats, mode="lines", line=dict(color="#AEB6C2", width=1.4),
                         hoverinfo="skip", name="Recorridos de las variantes"))
fig.add_trace(go.Scatter(
    x=par["lon"], y=par["lat"], mode="markers", name="20 paradas",
    marker=dict(size=np.sqrt(par["pasajeros"]) / 3.6, color=AMARILLO, line=dict(color=TINTA, width=2), sizemin=10),
    text=par["dir"], customdata=par["pasajeros"],
    hovertemplate="%{text}<br>%{customdata:,.0f} pasajeros en un día hábil<extra></extra>"))
grafico(fig, 620, margin=dict(l=0, r=0, t=0, b=0), showlegend=True,
        legend=dict(y=0.02, x=0.01, yanchor="bottom", bgcolor="rgba(255,255,255,.85)"),
        xaxis=dict(visible=False, range=[-56.34, -56.03]),
        yaxis=dict(visible=False, range=[-34.935, -34.76], scaleanchor="x", scaleratio=1 / np.cos(np.radians(34.87))))


# ------------------------------------------------------------------
# 7. APP (EN VIVO)
# ------------------------------------------------------------------

seccion(7, "La app")
html("""<div class="chips"><span>📍 Parada + línea</span><span>🚦 Nivel</span><span>⏳ Si podés esperar</span>
<span>📈 Perfil 24 h</span><span>🗺️ Mapa</span></div>""")
html("<div class='marco-app'>▼ EN VIVO</div>")
stm.render_app()
html("<div class='marco-app'>▲</div>")


# ------------------------------------------------------------------
# 8. LIMITACIONES Y CIERRE
# ------------------------------------------------------------------

seccion(8, "Limitaciones y cierre")
kpis([("🚏 Sube ≠ ocupación", "medimos la parada, no el ómnibus"),
      ("📅 1 mes", "sin estacionalidad anual")], chico=True)
sub("Mejoras")
kpis([("↩︎ Rezagos", "ascensos de paradas anteriores → ocupación aproximada"),
      ("💬 Feedback de usuarios", "validar el nivel y saber cómo vienen realmente los ómnibus")],
     acento=(1,), chico=True)
html("""
<div class="banner" style="margin-bottom:70px">
  <div class="banner-t" style="font-size:40px">Con datos abiertos y un promedio bien construido se puede informar algo que
  <span>hoy ninguna app de Montevideo informa.</span></div>
</div>
""")
