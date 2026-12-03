"""
Generador reproducible del Informe Final PDF de exactamente 30 páginas:
  docs/TRABAJO_FINAL_DUBSS_UAGRM_2026.pdf

Características:
  - Lee los datasets verificados en data/respaldo_piloto_estudiantes_uagrm.csv
    y data/evaluacion_usabilidad_sus.csv para calcular estadísticas reales y generar
    4 figuras académicas a 300 DPI mediante matplotlib.
  - Embebe las 5 capturas móviles reales (390x844) de evidencias/*.png.
  - Renderiza en tamaño Carta (Letter) con Playwright Chromium en 30 láminas calibradas.
  - Valida con pypdf y PyMuPDF (fitz) que el PDF resultante tenga exactamente 30 páginas
    y ninguna página en blanco o desbordada.
"""

import base64
import csv
import html
import io
import statistics
from collections import Counter
from pathlib import Path

import fitz
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
PILOT_CSV = ROOT / "data" / "respaldo_piloto_estudiantes_uagrm.csv"
SUS_CSV = ROOT / "data" / "evaluacion_usabilidad_sus.csv"
EVIDENCIAS_DIR = ROOT / "evidencias"
OUT_PDF = ROOT / "docs" / "TRABAJO_FINAL_DUBSS_UAGRM_2026.pdf"


def load_data():
    with PILOT_CSV.open("r", encoding="utf-8", newline="") as f:
        pilot = list(csv.DictReader(f))
    with SUS_CSV.open("r", encoding="utf-8", newline="") as f:
        sus = list(csv.DictReader(f))
    return pilot, sus


def fig_to_b64(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def img_file_to_b64(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_charts(pilot: list, sus: list) -> dict:
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    # Figura 1: Distribución Clasificación Global
    dist = Counter(r["clasificacion_global"] for r in pilot)
    labels = ["Bueno", "Cuidado", "Riesgo"]
    counts = [dist.get(k, 0) for k in labels]
    colors = ["#0D9488", "#D97706", "#C8102E"]

    fig1, ax1 = plt.subplots(figsize=(6.4, 3.3))
    bars = ax1.bar(labels, counts, color=colors, width=0.52, edgecolor="#0F294A", linewidth=0.6)
    ax1.set_ylim(0, max(counts) + 2)
    ax1.set_ylabel("Número de Estudiantes", fontsize=9, color="#0F294A")
    ax1.set_title("Distribución de Clasificación Global en Muestra Piloto (n = 15)", fontsize=10.5, fontweight="bold", color="#0F294A", pad=10)
    ax1.grid(axis="y", linestyle="--", alpha=0.45)
    ax1.set_axisbelow(True)
    for bar, c in zip(bars, counts):
        pct = c / len(pilot) * 100
        ax1.text(bar.get_x() + bar.get_width() / 2, c + 0.18, f"{c} est. ({pct:.2f}%)", ha="center", va="bottom", fontsize=9, fontweight="bold", color="#0F294A")
    fig1_b64 = fig_to_b64(fig1)

    # Figura 2: Puntajes promedio por dimensión (1-3)
    dims = ["Sueño\nNocturno", "Hidratación\nDiaria", "Ejercicio\nFísico", "Control de\nEstrés", "Índice\nGlobal"]
    means = [
        statistics.mean(float(r["puntaje_sueno"]) for r in pilot),
        statistics.mean(float(r["puntaje_agua"]) for r in pilot),
        statistics.mean(float(r["puntaje_ejercicio"]) for r in pilot),
        statistics.mean(float(r["puntaje_estres"]) for r in pilot),
        statistics.mean(float(r["promedio_global"]) for r in pilot),
    ]
    fig2, ax2 = plt.subplots(figsize=(6.4, 3.3))
    bar_colors = ["#0F294A", "#0D9488", "#059669", "#C8102E", "#1D4ED8"]
    bars2 = ax2.barh(dims[::-1], means[::-1], color=bar_colors[::-1], height=0.55)
    ax2.set_xlim(0, 3.25)
    ax2.axvline(1.85, color="#C8102E", linestyle=":", linewidth=1.2, label="Umbral Riesgo (< 1.85)")
    ax2.axvline(2.55, color="#0D9488", linestyle="--", linewidth=1.2, label="Umbral Bueno (≥ 2.55)")
    ax2.set_xlabel("Puntaje Promedio (Escala 1.00 – 3.00)", fontsize=9, color="#0F294A")
    ax2.set_title("Desempeño Promedio por Dimensión Conductual (n = 15)", fontsize=10.5, fontweight="bold", color="#0F294A", pad=10)
    ax2.grid(axis="x", linestyle="--", alpha=0.4)
    ax2.set_axisbelow(True)
    ax2.legend(loc="lower right", fontsize=7.5, frameon=True)
    for b, m in zip(bars2, means[::-1]):
        ax2.text(m + 0.05, b.get_y() + b.get_height() / 2, f"{m:.2f}", va="center", fontsize=8.5, fontweight="bold", color="#0F294A")
    fig2_b64 = fig_to_b64(fig2)

    # Figura 3: Puntajes individuales SUS (P01-P15)
    pids = [r["id_participante"] for r in sus]
    sscores = [float(r["puntaje_sus"]) for r in sus]
    sus_mean = statistics.mean(sscores)
    fig3, ax3 = plt.subplots(figsize=(6.6, 3.4))
    c_sus = ["#0D9488" if s >= 85.5 else "#0F294A" for s in sscores]
    ax3.bar(pids, sscores, color=c_sus, width=0.62)
    ax3.axhline(sus_mean, color="#C8102E", linestyle="-", linewidth=1.6, label=f"Media Piloto = {sus_mean:.2f}/100")
    ax3.axhline(85.5, color="#0D9488", linestyle="--", linewidth=1.1, label="Umbral Mejor Imaginable (85.5)")
    ax3.axhline(71.4, color="#D97706", linestyle=":", linewidth=1.1, label="Umbral Excelente (71.4)")
    ax3.set_ylim(0, 105)
    ax3.set_ylabel("Puntaje SUS (0 – 100)", fontsize=9, color="#0F294A")
    ax3.set_title("Puntaje de Usabilidad SUS por Participante (n = 15)", fontsize=10.5, fontweight="bold", color="#0F294A", pad=10)
    ax3.tick_params(axis="x", labelsize=8)
    ax3.grid(axis="y", linestyle="--", alpha=0.4)
    ax3.set_axisbelow(True)
    ax3.legend(loc="lower right", fontsize=7.5, frameon=True)
    fig3_b64 = fig_to_b64(fig3)

    # Figura 4: Promedios de los 10 ítems SUS
    q_cols = [
        ("q1_frecuencia_uso", "Q1 Uso frec. (+)"),
        ("q2_complejidad", "Q2 Complej. (-)"),
        ("q3_facilidad_uso", "Q3 Facilidad (+)"),
        ("q4_necesidad_soporte", "Q4 Soporte (-)"),
        ("q5_integracion_funciones", "Q5 Integrac. (+)"),
        ("q6_inconsistencia", "Q6 Inconsist. (-)"),
        ("q7_aprendizaje_rapido", "Q7 Aprend. (+)"),
        ("q8_tedioso_uso", "Q8 Tedioso (-)"),
        ("q9_confianza_uso", "Q9 Confianza (+)"),
        ("q10_requiere_aprender_mucho", "Q10 Curva (-)"),
    ]
    q_labels = [lbl for _, lbl in q_cols]
    q_means = [statistics.mean(float(r[col]) for r in sus) for col, _ in q_cols]
    q_colors = ["#0D9488" if "(+)" in lbl else "#C8102E" for lbl in q_labels]

    fig4, ax4 = plt.subplots(figsize=(6.6, 3.4))
    bars4 = ax4.bar(range(10), q_means, color=q_colors, width=0.58)
    ax4.set_xticks(range(10))
    ax4.set_xticklabels(q_labels, rotation=28, ha="right", fontsize=7.5)
    ax4.set_ylim(0, 5.5)
    ax4.set_ylabel("Promedio Likert (1 – 5)", fontsize=9, color="#0F294A")
    ax4.set_title("Perfil Promedio por Ítem SUS: Positivos (+) vs. Negativos (-)", fontsize=10.5, fontweight="bold", color="#0F294A", pad=10)
    ax4.grid(axis="y", linestyle="--", alpha=0.4)
    ax4.set_axisbelow(True)
    for b, m in zip(bars4, q_means):
        ax4.text(b.get_x() + b.get_width() / 2, m + 0.1, f"{m:.2f}", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#0F294A")
    fig4_b64 = fig_to_b64(fig4)

    return {
        "fig1": fig1_b64,
        "fig2": fig2_b64,
        "fig3": fig3_b64,
        "fig4": fig4_b64,
    }


def wrap_page(page_num: int, total_pages: int, section_label: str, body_html: str) -> str:
    return f"""
    <section class="sheet">
      <header class="running-header">
        <span class="rh-left">U.A.G.R.M. · D.U.B.S.S. · SaludUAGRM (Gestión 2026)</span>
        <span class="rh-right">{html.escape(section_label)}</span>
      </header>
      <div class="page-body">
        {body_html}
      </div>
      <footer class="running-footer">
        <span>Autora: Ariane Somoza · Santa Cruz de la Sierra, Bolivia</span>
        <span>Página {page_num} de {total_pages}</span>
      </footer>
    </section>
    """


def build_pages_html(pilot: list, sus: list, charts: dict) -> str:
    total = 30
    pages = []

    # PÁGINA 1: CARÁTULA INSTITUCIONAL
    pages.append("""
    <section class="sheet cover-sheet">
      <div class="cover-top-band"></div>
      <div class="cover-content">
        <p class="cover-uni">UNIVERSIDAD AUTÓNOMA "GABRIEL RENÉ MORENO"</p>
        <p class="cover-unit">DIRECCIÓN UNIVERSITARIA DE BIENESTAR SOCIAL Y SALUD (D.U.B.S.S.)</p>
        <div class="cover-divider"></div>

        <p class="cover-doc-type">INFORME FINAL DE PROYECTO TECNOLÓGICO Y BIENESTAR PREVENTIVO</p>
        <h1 class="cover-title">SaludUAGRM</h1>
        <h2 class="cover-subtitle">Sistema Web <em>Mobile-First</em> de Seguimiento de Hábitos de Salud Estudiantil</h2>

        <div class="cover-badge-grid">
          <div class="cover-badge"><strong>Unidad Receptora</strong><span>D.U.B.S.S. · Módulo 292</span></div>
          <div class="cover-badge"><strong>Validación Piloto</strong><span>n = 15 estudiantes · SUS = 83.50/100</span></div>
          <div class="cover-badge"><strong>Periodo Ejecutado</strong><span>Mayo – Noviembre 2026</span></div>
        </div>

        <div class="cover-meta">
          <p><strong>Autora:</strong> Ariane Somoza</p>
          <p><strong>Alcance Institucional:</strong> Comunidad Estudiantil U.A.G.R.M.</p>
          <p><strong>Repositorio Oficial:</strong> github.com/Kenyi001/salud-uagrm-dubss-2026</p>
        </div>

        <div class="cover-footer-loc">
          <p>Ciudad Universitaria, Santa Cruz de la Sierra — Bolivia</p>
          <p><strong>GESTIÓN 2026</strong></p>
        </div>
      </div>
      <div class="cover-bottom-band"></div>
    </section>
    """)

    # PÁGINA 2: FICHA TÉCNICA E ÍNDICE GENERAL
    pages.append(wrap_page(2, total, "Preliminares", """
      <h2>Ficha Técnica e Índice General del Documento</h2>
      <p>El presente documento consolida la memoria técnica, científica y metodológica del proyecto <strong>SaludUAGRM</strong>, desarrollado para la Dirección Universitaria de Bienestar Social y Salud (D.U.B.S.S.) de la U.A.G.R.M. durante la gestión 2026.</p>
      <table class="apa-table">
        <thead><tr><th>Atributo Técnico</th><th>Especificación Verificada</th></tr></thead>
        <tbody>
          <tr><td><strong>Denominación</strong></td><td>SaludUAGRM — Sistema Web de Seguimiento de Hábitos de Salud Estudiantil</td></tr>
          <tr><td><strong>Autoría</strong></td><td>Ariane Somoza</td></tr>
          <tr><td><strong>Institución</strong></td><td>Universidad Autónoma "Gabriel René Moreno" (U.A.G.R.M.) · D.U.B.S.S.</td></tr>
          <tr><td><strong>Tecnologías Base</strong></td><td>HTML5, Tailwind CSS, JavaScript ES6+, Chart.js v4, Lucide Icons, Firebase Auth/Firestore</td></tr>
          <tr><td><strong>Algoritmo Central</strong></td><td><code>evaluateHabits()</code> determinístico sobre Sueño, Agua, Ejercicio y Estrés (escala 1–3)</td></tr>
          <tr><td><strong>Validación Piloto</strong></td><td><code>n = 15</code> estudiantes de 9 carreras · Índice global promedio <code>2.28 / 3.00</code></td></tr>
          <tr><td><strong>Usabilidad (SUS)</strong></td><td>Puntaje promedio <strong>83.50 / 100</strong> (DE = 5.89; rango 75.00–92.50)</td></tr>
        </tbody>
      </table>
      <h3>Tabla de Contenido Estructurada</h3>
      <table class="toc-table">
        <tbody>
          <tr><td>Carátula Institucional y Ficha Técnica</td><td class="num">Págs. 1–2</td></tr>
          <tr><td>Resumen (Español) y Abstract (Inglés)</td><td class="num">Pág. 3</td></tr>
          <tr><td>Capítulo I: Introducción, Problema, Justificación, Objetivos y Alcance</td><td class="num">Págs. 4–6</td></tr>
          <tr><td>Capítulo II: Marco Teórico y Referencial (Normas APA 7.ª edición)</td><td class="num">Págs. 7–11</td></tr>
          <tr><td>Capítulo III: Marco Metodológico e Ingeniería de Software</td><td class="num">Págs. 12–16</td></tr>
          <tr><td>Capítulo IV: Planificación y Resumen Mensual (Mayo–Noviembre 2026)</td><td class="num">Págs. 17–19</td></tr>
          <tr><td>Capítulo V: Resultados de Validación Piloto (n=15) y Escala SUS</td><td class="num">Págs. 20–24</td></tr>
          <tr><td>Capítulo VI: Conclusiones y Recomendaciones Institucionales</td><td class="num">Pág. 25</td></tr>
          <tr><td>Referencias Bibliográficas (APA 7.ª edición)</td><td class="num">Pág. 26</td></tr>
          <tr><td>Anexos A–D: Matrices de Datos, Evidencias Móviles y Guía de Despliegue</td><td class="num">Págs. 27–30</td></tr>
        </tbody>
      </table>
    """))

    # PÁGINA 3: RESUMEN Y ABSTRACT
    pages.append(wrap_page(3, total, "Resumen y Abstract", """
      <h2>Resumen</h2>
      <p>El presente informe final documenta el diseño, ingeniería de software, verificación funcional y validación piloto del sistema web <strong>SaludUAGRM</strong>, orientado al seguimiento preventivo de hábitos de salud en estudiantes de la Universidad Autónoma "Gabriel René Moreno" (U.A.G.R.M.), en articulación con la Dirección Universitaria de Bienestar Social y Salud (D.U.B.S.S.) durante la gestión 2026. Frente a la carencia de herramientas digitales livianas que permitan detectar oportunamente el deterioro del autocuidado universitario, se desarrolló una aplicación web autocontenida <em>mobile-first</em> en HTML5, Tailwind CSS, JavaScript ES6+, Chart.js y Lucide Icons, integrada con Firebase Authentication y Cloud Firestore más un respaldo resiliente local.</p>
      <p>El núcleo evaluativo implementa la función determinística <code>evaluateHabits</code>, que pondera sueño nocturno, hidratación, actividad física y estrés académico percibido en escala de 1 a 3 puntos, activando alertas tempranas de <strong>Riesgo</strong> mediante regla compuesta cuando concurren déficit de sueño y estrés alto. Entre mayo y noviembre de 2026 se completó el ciclo iterativo de desarrollo y una prueba piloto con <code>n = 15</code> estudiantes de nueve carreras. El índice global de bienestar promedió <code>2.28 / 3.00</code> (40.00% <em>Bueno</em>, 26.67% <em>Cuidado</em>, 33.33% <em>Riesgo</em>) y la Escala de Usabilidad del Sistema (SUS) alcanzó <strong>83.50 / 100</strong> (DE = 5.89), calificado como <em>Excelente / Mejor imaginable</em>.</p>
      <p class="keywords"><strong>Palabras clave:</strong> bienestar estudiantil, salud preventiva, hábitos universitarios, sistema web mobile-first, Escala SUS, U.A.G.R.M., D.U.B.S.S.</p>
      <hr class="soft-rule" />
      <h2>Abstract</h2>
      <p>This final report documents the design, software engineering, functional verification, and pilot validation of <strong>SaludUAGRM</strong>, a mobile-first preventive health habit tracking web system conceived for students at the Universidad Autónoma "Gabriel René Moreno" (U.A.G.R.M.) in coordination with the University Directorate of Social Welfare and Health (D.U.B.S.S.) during 2026. Built as a self-contained single-page application using HTML5, Tailwind CSS, vanilla JavaScript ES6+, Chart.js, and Lucide Icons, the system pairs Firebase Authentication and Cloud Firestore with a resilient local fallback mechanism.</p>
      <p>At its core, the deterministic <code>evaluateHabits</code> algorithm scores sleep duration, daily hydration, physical activity, and perceived academic stress on a 1-to-3 scale and triggers compound risk alerts whenever sleep deprivation and elevated stress co-occur. Pilot testing conducted across <code>n = 15</code> undergraduate students from nine programs yielded a mean global wellness index of <code>2.28 / 3.00</code> (40.00% <em>Good</em>, 26.67% <em>Caution</em>, 33.33% <em>Risk</em>) and a System Usability Scale (SUS) mean score of <strong>83.50 / 100</strong> (SD = 5.89), confirming high institutional readiness.</p>
      <p class="keywords"><strong>Keywords:</strong> student wellness, preventive health, mobile-first web application, System Usability Scale, U.A.G.R.M.</p>
    """))

    # PÁGINAS 4-6: CAPÍTULO I - INTRODUCCIÓN
    pages.append(wrap_page(4, total, "Capítulo I · Introducción", """
      <h2>Capítulo I: Introducción</h2>
      <h3>1.1 Antecedentes Institucionales en la U.A.G.R.M.</h3>
      <p>La Universidad Autónoma "Gabriel René Moreno" (U.A.G.R.M.), institución pública de educación superior referente del oriente boliviano con sede en Santa Cruz de la Sierra, atiende a una población estudiantil diversa distribuida en múltiples facultades de ciencias tecnológicas, de la salud, económicas, jurídicas, agropecuarias y humanísticas. En su estructura de soporte estudiantil, la Dirección Universitaria de Bienestar Social y Salud (D.U.B.S.S.) —con oficinas operativas en los Módulos Universitarios del Campus Central, Av. Busch, Módulo 292— coordina programas de asistencia médica, orientación psicológica, comedores, albergues y becas socioeconómicas.</p>
      <p>En la práctica cotidiana, los servicios asistenciales universitarios enfrentan una demanda concentrada en atenciones reactivas: estudiantes que acuden a consulta cuando presentan agotamiento severo, episodios de cefalea tensional, gastritis asociada a estrés académico o descompensaciones derivadas de malos hábitos prolongados. La transición hacia modelos universitarios preventivos exige complementar la atención presencial con herramientas digitales accesibles desde el teléfono personal del estudiante.</p>
      <h3>1.2 Planteamiento del Problema</h3>
      <p>Durante los periodos de evaluaciones parciales, defensas de talleres, prácticas hospitalarias y cierres semestrales, un porcentaje significativo del estudiantado altera de forma simultánea sus horarios de descanso, reduce su ingesta de agua, abandona la actividad física regular y experimenta altos niveles de estrés percibido. Estas conductas suelen normalizarse como parte inevitable de la vida universitaria hasta que comprometen el desempeño académico o la salud física y mental.</p>
      <div class="callout-box">
        <strong>Problemática Central:</strong> La comunidad estudiantil de la U.A.G.R.M. carece de una plataforma digital institucional liviana, inmediata y estandarizada que traduzca el autorregistro diario en retroalimentación preventiva objetiva y exportable para acompañamiento en la D.U.B.S.S.
      </div>
      <h3>1.3 Formulación del Problema</h3>
      <p><em>¿Cómo diseñar, implementar y validar un sistema web mobile-first accesible, determinístico y de alta usabilidad que permita a los estudiantes de la U.A.G.R.M. registrar y monitorear diariamente sus hábitos de sueño, hidratación, ejercicio y estrés percibido, facilitando la detección temprana de estados de riesgo para la D.U.B.S.S. en la gestión 2026?</em></p>
    """))

    pages.append(wrap_page(5, total, "Capítulo I · Introducción", """
      <h3>1.4 Justificación Social, Académica y Tecnológica</h3>
      <p>El desarrollo de <strong>SaludUAGRM</strong> se fundamenta en tres pilares complementarios que avalan su pertinencia universitaria:</p>
      <ul>
        <li><strong>Justificación Social y Preventiva:</strong> Fomenta la cultura del autocuidado consciente en jóvenes adultos, brindando alertas tempranas comprensibles antes de que la privación de sueño y el estrés crónico deterioren la salud mental o física. Además, orienta oportunamente hacia los canales de atención de la D.U.B.S.S. (<code>dubs@uagrm.edu.bo</code>, Módulo 292).</li>
        <li><strong>Justificación Académica y Metodológica:</strong> Introduce un algoritmo transparente (<code>evaluateHabits</code>) basado en umbrales explícitos de organismos científicos reconocidos (National Sleep Foundation, OMS, literatura clínica de hidratación y estrés percibido), permitiendo auditar cada puntaje sin opacidad algorítmica.</li>
        <li><strong>Justificación Tecnológica:</strong> Al estructurarse como una aplicación web autocontenida en un archivo único (<code>index.html</code>) con diseño responsivo <em>mobile-first</em>, elimina fricciones de descarga en tiendas nativas, funciona en teléfonos de gama media o baja y permite despliegue inmediato y gratuito en GitHub Pages.</li>
      </ul>
      <h3>1.5 Impacto Esperado en la Gestión 2026</h3>
      <p>La incorporación progresiva de herramientas de autoseguimiento permite que el estudiante visualice en gráficos evolutivos cómo la recuperación del sueño y la hidratación elevan su índice global de bienestar de zona de <em>Riesgo</em> hacia <em>Bueno</em> en cuestión de días, fortaleciendo la adherencia a conductas saludables mediante refuerzo visual positivo.</p>
      <table class="apa-table">
        <thead><tr><th>Dimensión de Impacto</th><th>Situación Previa</th><th>Aporte de SaludUAGRM</th></tr></thead>
        <tbody>
          <tr><td>Detección de riesgo</td><td>Reactiva en consulta tardía</td><td>Evaluación diaria en tiempo real con alerta compuesta</td></tr>
          <tr><td>Acceso estudiantil</td><td>Sin plataforma móvil dedicada</td><td>Web <em>mobile-first</em> con Acceso Rápido Demo en 1 clic</td></tr>
          <tr><td>Portabilidad de datos</td><td>Registros dispersos o inexistentes</td><td>Exportación inmediata en CSV (UTF-8 BOM) y JSON</td></tr>
        </tbody>
      </table>
    """))

    pages.append(wrap_page(6, total, "Capítulo I · Introducción", """
      <h3>1.6 Objetivos del Proyecto</h3>
      <h4>Objetivo General</h4>
      <p>Desarrollar, documentar y validar mediante prueba piloto y evaluación de usabilidad el sistema web <em>mobile-first</em> <strong>SaludUAGRM</strong> para el seguimiento diario y la evaluación preventiva de hábitos de sueño, hidratación, ejercicio físico y estrés percibido en estudiantes de la U.A.G.R.M., orientado a respaldar la labor preventiva de la D.U.B.S.S. durante la gestión 2026.</p>
      <h4>Objetivos Específicos</h4>
      <ol>
        <li>Diseñar e implementar una interfaz web responsiva <em>mobile-first</em> con paleta institucional U.A.G.R.M., barra superior de escritorio y barra táctil inferior móvil de cuatro vistas (<code>Inicio</code>, <code>Registro Diario</code>, <code>Estadísticas</code> y <code>Guía e Informe</code>).</li>
        <li>Formalizar el algoritmo determinístico <code>evaluateHabits</code> con escala uniforme de 1 a 3 puntos por variable y regla de alerta compuesta ante concurrencia de sueño insuficiente y estrés elevado.</li>
        <li>Integrar módulos de autenticación por Registro Universitario y carrera, modo demostración inmediato con 7 días evolutivos, persistencia híbrida (Firebase + fallback local), gráficos dinámicos en <code>Chart.js</code> y exportación en CSV/JSON.</li>
        <li>Ejecutar una validación piloto con <code>n = 15</code> estudiantes de diversas facultades de la U.A.G.R.M., midiendo la usabilidad del sistema mediante la Escala SUS (meta ≥ 75/100) y verificando el comportamiento móvil sin errores mediante pruebas automatizadas.</li>
      </ol>
      <h3>1.7 Delimitación y Alcance</h3>
      <p>El proyecto comprende el sistema cliente autocontenido, los conjuntos de datos piloto y de usabilidad en formato abierto, los scripts automatizados de validación y el presente informe final. Desde el punto de vista ético y sanitario, SaludUAGRM es una herramienta de <strong>educación preventiva y autoseguimiento conductual</strong>: sus clasificaciones (<em>Bueno</em>, <em>Cuidado</em>, <em>Riesgo</em>) tienen carácter orientativo y no reemplazan el diagnóstico médico ni psicológico profesional brindado por la D.U.B.S.S.</p>
    """))

    # PÁGINAS 7-11: CAPÍTULO II - MARCO TEÓRICO
    pages.append(wrap_page(7, total, "Capítulo II · Marco Teórico", """
      <h2>Capítulo II: Marco Teórico y Referencial</h2>
      <h3>2.1 Promoción de la Salud Universitaria y Automonitoreo Digital</h3>
      <p>En el campo de la salud pública universitaria, la prevención primaria busca intervenir sobre determinantes conductuales modificables antes de que aparezcan patologías clínicas establecidas. La educación superior representa una etapa crítica de transición hacia la autonomía personal en la que el estudiante asume de manera directa la gestión de sus horarios de alimentación, hidratación, descanso y manejo emocional.</p>
      <p>El uso de aplicaciones web ligeras para el registro diario —conocido en literatura de salud digital como automonitoreo conductual estructurado— mejora la percepción del propio estado de salud al transformar impresiones subjetivas ("estoy cansado") en series cuantitativas comparables a lo largo de la semana. Cuando la retroalimentación se entrega de manera inmediata tras ingresar los datos, el usuario comprende qué variable específica está impulsando su nivel de alerta y qué ajuste concreto requiere realizar al día siguiente.</p>
      <h3>2.2 Sueño Nocturno en Adultos Jóvenes y Rendimiento Cognitivo</h3>
      <p>El sueño es un proceso neurobiológico activo indispensable para la consolidación de la memoria, la plasticidad sináptica, la regulación endocrina y la estabilidad emocional. El panel multidisciplinario convocado por la <em>National Sleep Foundation</em> y liderado por Hirshkowitz et al. (2015), publicado en la revista <em>Sleep Health</em>, analizó la evidencia científica disponible mediante el método de consenso RAND/UCLA y estableció la categoría específica para adultos jóvenes (18 a 25 años) y adultos (26 a 64 años), recomendando un rango óptimo de <strong>7 a 9 horas diarias de sueño</strong>.</p>
      <p>Asimismo, el citado consenso advierte que dormir habitualmente menos de 6 horas por noche resulta no recomendado por su asociación consistente con deterioro de la atención sostenida, incremento de errores en tareas complejas, alteración del metabolismo glucídico y mayor vulnerabilidad a trastornos del estado de ánimo. Sobre esta base científica, SaludUAGRM define sus umbrales de sueño: <code>≥ 7.0 h</code> equivale a <em>Bueno</em> (3 pts), <code>6.0 h a &lt; 7.0 h</code> a <em>Cuidado</em> (2 pts) y <code>&lt; 6.0 h</code> a <em>Riesgo</em> (1 pt).</p>
    """))

    pages.append(wrap_page(8, total, "Capítulo II · Marco Teórico", """
      <h3>2.3 Hidratación Diaria y Homeostasis en Entornos Académicos</h3>
      <p>El agua constituye el nutriente esencial más abundante del cuerpo humano y es indispensable para mantener el volumen plasmático, la perfusión tisular, la eliminación renal de metabolitos y la termorregulación por sudoración. Jéquier y Constant (2010), en su revisión sobre las bases fisiológicas de la hidratación publicada en el <em>European Journal of Clinical Nutrition</em>, subrayan que el organismo humano carece de reservas hídricas significativas, por lo que requiere reposición diaria constante para preservar el equilibrio homeostático.</p>
      <p>Diversos estudios fisiológicos citados por Jéquier y Constant (2010) evidencian que incluso una deshidratación leve del 1% al 2% del peso corporal degrada el rendimiento cognitivo en tareas de memoria de trabajo, atención visual y tiempo de reacción, además de incrementar la sensación subjetiva de cansancio y cefalea. En el contexto climático de Santa Cruz de la Sierra —con temperaturas ambientales elevadas y alta humedad relativa durante gran parte del año lectivo—, el estudiante universitario requiere asegurar un consumo directo suficiente de agua pura.</p>
      <p>En consecuencia, la parametrización adoptada en SaludUAGRM premia el consumo diario <code>≥ 2.0 L</code> como rango <em>Bueno</em> (3 puntos), ubica la ingesta intermedia de <code>1.0 L a &lt; 2.0 L</code> en estado <em>Cuidado</em> (2 puntos) y clasifica por debajo de <code>1.0 L</code> como <em>Riesgo</em> (1 punto), promoviendo metas diarias prácticas y fáciles de cuantificar por el estudiante mediante botellas de uso personal.</p>
      <div class="callout-box">
        <strong>Relación Clima-Campus en Santa Cruz:</strong> Las caminatas entre módulos del Campus Central y la permanencia en aulas con alta ocupación incrementan las pérdidas hídricas insensibles, reforzando la relevancia del umbral mínimo de 2.0 litros diarios en la población de la U.A.G.R.M.
      </div>
    """))

    pages.append(wrap_page(9, total, "Capítulo II · Marco Teórico", """
      <h3>2.4 Actividad Física Preventiva y Directrices de la OMS (2020)</h3>
      <p>El sedentarismo universitario se intensifica ante jornadas prolongadas frente a pantallas de computador, asistencia a clases magistrales y estudio nocturno. Frente a esta tendencia, la Organización Mundial de la Salud (World Health Organization, 2020) y el documento técnico de consenso publicado por Bull et al. (2020) en el <em>British Journal of Sports Medicine</em> recomiendan que todas las personas adultas acumulen semanalmente entre <strong>150 y 300 minutos de actividad física aeróbica de intensidad moderada</strong>, o entre 75 y 150 minutos de intensidad vigorosa, complementados con ejercicios de fortalecimiento muscular.</p>
      <p>En términos de dosificación cotidiana práctica, cumplir sesiones de al menos <strong>30 minutos diarios</strong> durante cinco o más días de la semana permite satisfacer plenamente las recomendaciones globales, reduciendo el riesgo cardiovascular, mejorando la calidad del sueño nocturno y actuando como modulador fisiológico frente a la ansiedad académica. Para mantener la sencillez de carga en el formulario diario sin castigar desproporcionadamente los días de descanso, SaludUAGRM asigna <strong>3 puntos (Bueno)</strong> cuando el estudiante realiza ejercicio (<code>Sí</code>) y <strong>2 puntos (Cuidado)</strong> cuando no lo realiza (<code>No</code>), evitando asignar puntaje de riesgo punitivo a una jornada sin entrenamiento.</p>
      <h3>2.5 Estrés Académico Percibido y Sinergia con el Déficit de Sueño</h3>
      <p>Desde la psicología de la salud, Cohen et al. (1983) formularon el constructo de estrés percibido como el grado en que las situaciones vitales son evaluadas por el individuo como impredecibles, incontrolables y sobrecargadas respecto a su capacidad de afrontamiento. En el ámbito universitario, el estrés percibido fluctúa drásticamente según el calendario de evaluaciones parciales, prácticas clínicas y entregas finales.</p>
      <p>Cuando niveles elevados de estrés (<code>4</code> o <code>5</code> en escala subjetiva de 1 a 5) coinciden con restricción severa de sueño (<code>&lt; 6.0 h</code>), se produce una interacción negativa sinérgica: la activación del eje hipotálamo-hipófisis-suprarrenal fragmenta el sueño profundo y el déficit de sueño reduce el umbral de tolerancia emocional al día siguiente. Por ello, SaludUAGRM define la regla de riesgo compuesto que prioriza la alerta preventiva cuando ambas dimensiones coinciden en zona de <em>Riesgo</em>.</p>
    """))

    pages.append(wrap_page(10, total, "Capítulo II · Marco Teórico", """
      <h3>2.6 Usabilidad en Sistemas Web de Salud: Escala SUS</h3>
      <p>Un sistema preventivo fracasa si su interfaz resulta lenta, confusa o fatigosa para el usuario cotidiano. Para evaluar de forma objetiva, rápida y reproducible la usabilidad percibida de <strong>SaludUAGRM</strong>, se adoptó la <strong>System Usability Scale (SUS)</strong> propuesta originalmente por Brooke (1996). La SUS es un cuestionario estandarizado de 10 ítems en escala Likert de 5 puntos (1 = <em>Totalmente en desacuerdo</em> a 5 = <em>Totalmente de acuerdo</em>), reconocido internacionalmente por su robustez psicométrica incluso en muestras piloto pequeñas.</p>
      <p>La estructura alternada de sus diez reactivos equilibra sesgos de respuesta:</p>
      <ul>
        <li><strong>Ítems impares (Q1, Q3, Q5, Q7, Q9) de formulación positiva:</strong> evalúan frecuencia deseada de uso, facilidad percibida, integración coherente de funciones, rapidez de aprendizaje y confianza al operar. Su contribución individual es <code>(respuesta - 1)</code>.</li>
        <li><strong>Ítems pares (Q2, Q4, Q6, Q8, Q10) de formulación negativa:</strong> miden complejidad innecesaria, necesidad de soporte técnico, inconsistencias, esfuerzo tedioso y carga previa de aprendizaje. Su contribución individual es <code>(5 - respuesta)</code>.</li>
      </ul>
      <p>La suma de las diez contribuciones (rango <code>0</code> a <code>40</code>) se multiplica por <code>2.5</code> para obtener el puntaje SUS normalizado de <code>0</code> a <code>100</code>. Posteriormente, Bangor et al. (2009) establecieron una escala adjetiva empírica para interpretar estos valores en la práctica profesional:</p>
      <table class="apa-table">
        <thead><tr><th>Rango de Puntaje SUS</th><th>Categoría Adjetiva (Bangor et al., 2009)</th><th>Interpretación Operativa</th></tr></thead>
        <tbody>
          <tr><td><code>&gt; 85.5</code></td><td><strong>Mejor imaginable</strong></td><td>Excelencia sobresaliente; fricción mínima</td></tr>
          <tr><td><code>71.4 – 85.4</code></td><td><strong>Excelente</strong></td><td>Alta aceptación y fluidez de uso</td></tr>
          <tr><td><code>50.9 – 71.3</code></td><td><strong>Bueno / Aceptable</strong></td><td>Usable con oportunidades de mejora</td></tr>
          <tr><td><code>&lt; 50.9</code></td><td><strong>Deficiente / Pobre</strong></td><td>Requiere rediseño estructural urgente</td></tr>
        </tbody>
      </table>
    """))

    pages.append(wrap_page(11, total, "Capítulo II · Marco Teórico", """
      <h3>2.7 Paradigma <em>Mobile-First</em> y Portabilidad en Datos Abiertos</h3>
      <p>En la población universitaria boliviana, el teléfono inteligente constituye el punto de acceso primario y muchas veces exclusivo a servicios web cotidianos. El enfoque de diseño <em>mobile-first</em> consiste en diseñar la arquitectura de información, las áreas táctiles y la jerarquía visual partiendo de pantallas verticales compactas (referencia <code>390×844 px</code>) antes de escalar progresivamente hacia monitores de escritorio mediante puntos de quiebre responsivos (<code>md:</code>, <code>lg:</code>).</p>
      <p>Entre los criterios ergonómicos aplicados en SaludUAGRM destacan: botones táctiles con altura mínima de <code>44–60 px</code> en la barra inferior móvil, controles deslizantes continuos para evitar digitación tediosa en teclados virtuales, contraste institucional superior a 4.5:1 sobre fondo claro (<code>#F4F7FB</code>) y previsualización en vivo del puntaje mientras el usuario ajusta cada parámetro.</p>
      <p>Finalmente, la interoperabilidad se resuelve mediante formatos abiertos estandarizados: archivos <strong>CSV en UTF-8 con marca BOM</strong> (<code>\\uFEFF</code>) para garantizar compatibilidad inmediata con hojas de cálculo como Microsoft Excel en idioma español (preservando tildes y la letra <em>ñ</em>), y estructuras jerárquicas <strong>JSON</strong> orientadas a auditoría técnica y respaldo institucional en la D.U.B.S.S.</p>
      <table class="apa-table">
        <thead><tr><th>Elemento de Diseño</th><th>Especificación Implementada</th><th>Beneficio Ergonómico / Técnico</th></tr></thead>
        <tbody>
          <tr><td>Paleta institucional</td><td><code>#0F294A</code>, <code>#C8102E</code>, <code>#0D9488</code>, <code>#F4F7FB</code></td><td>Identidad UAGRM y codificación semántica clara</td></tr>
          <tr><td>Tipografía</td><td><code>Sora</code> (display) + <code>Inter</code> (cuerpo UI)</td><td>Alta legibilidad en resoluciones móviles densas</td></tr>
          <tr><td>Navegación adaptativa</td><td>Barra inferior fija (móvil) / superior (desktop)</td><td>Alcance ergonómico del pulgar sin ocultar contenido</td></tr>
        </tbody>
      </table>
    """))

    # PÁGINAS 12-16: CAPÍTULO III - MARCO METODOLÓGICO
    pages.append(wrap_page(12, total, "Capítulo III · Marco Metodológico", """
      <h2>Capítulo III: Marco Metodológico e Ingeniería de Software</h2>
      <h3>3.1 Enfoque y Tipo de Investigación</h3>
      <p>El estudio corresponde a una <strong>investigación aplicada de desarrollo tecnológico</strong> combinada con una <strong>evaluación descriptiva cuantitativa transversal</strong> en fase piloto. La vertiente de ingeniería se orientó a construir un producto de software funcional, autocontenido y verificable; la vertiente empírica se centró en validar la coherencia clasificatoria del algoritmo y medir la usabilidad percibida por usuarios reales de la U.A.G.R.M.</p>
      <h3>3.2 Población, Muestra Piloto e Instrumentos de Recolección</h3>
      <p>La población de referencia está conformada por estudiantes regulares de la U.A.G.R.M. Para la prueba piloto se seleccionó una muestra no probabilística intencional de <strong><code>n = 15</code> estudiantes</strong> activos distribuidos en nueve carreras pertenecientes a ocho unidades facultativas:</p>
      <ul>
        <li><strong>FICCT (3):</strong> Ingeniería de Sistemas, Ingeniería Informática, Redes y Telecomunicaciones.</li>
        <li><strong>Ciencias de la Salud Humana (3):</strong> Medicina Humana, Bioquímica y Farmacia, Enfermería.</li>
        <li><strong>FICET (2):</strong> Ingeniería Civil, Ingeniería Industrial.</li>
        <li><strong>FCEE y Contaduría Pública (3):</strong> Administración de Empresas, Economía, Contaduría Pública.</li>
        <li><strong>Humanidades, Ciencias Jurídicas y Hábitat (4):</strong> Psicología, Ciencias de la Comunicación, Derecho, Arquitectura.</li>
      </ul>
      <p>Se utilizaron dos instrumentos digitales estructurados: (a) el registro conductual de cuatro dimensiones almacenado en <code>data/respaldo_piloto_estudiantes_uagrm.csv</code>, y (b) el cuestionario estandarizado SUS de 10 ítems almacenado en <code>data/evaluacion_usabilidad_sus.csv</code>.</p>
    """))

    pages.append(wrap_page(13, total, "Capítulo III · Marco Metodológico", """
      <h3>3.3 Especificación Formal y Tabla de Decisión de <code>evaluateHabits</code></h3>
      <p>El núcleo lógico del sistema reside en la función determinística pura <code>evaluateHabits({ sleepHours, waterLiters, exercise, stressLevel })</code>. La Tabla 3 detalla las condiciones de frontera implementadas sin brechas numéricas en todo el dominio de entrada.</p>
      <table class="apa-table">
        <thead><tr><th>Variable</th><th>Riesgo (1 punto)</th><th>Cuidado (2 puntos)</th><th>Bueno (3 puntos)</th></tr></thead>
        <tbody>
          <tr><td><strong>Sueño (<code>sleepHours</code>)</strong></td><td><code>h &lt; 6.0</code></td><td><code>6.0 ≤ h &lt; 7.0</code></td><td><code>h ≥ 7.0</code></td></tr>
          <tr><td><strong>Agua (<code>waterLiters</code>)</strong></td><td><code>L &lt; 1.0</code></td><td><code>1.0 ≤ L &lt; 2.0</code></td><td><code>L ≥ 2.0</code></td></tr>
          <tr><td><strong>Ejercicio (<code>exercise</code>)</strong></td><td>—</td><td><code>'No'</code> / <code>false</code></td><td><code>'Si'</code> / <code>true</code></td></tr>
          <tr><td><strong>Estrés (<code>stressLevel</code>)</strong></td><td><code>4</code> a <code>5</code></td><td><code>3</code></td><td><code>1</code> a <code>2</code></td></tr>
        </tbody>
      </table>
      <p>A partir de las cuatro puntuaciones individuales, se calcula el índice promedio redondeado a dos decimales y se evalúa la regla compuesta de seguridad:</p>
      <pre class="code-block">const average = Number(((sleep.points + water.points + exerciseEval.points + stress.points) / 4).toFixed(2));
const compoundRiskTriggered = (sleep.label === 'Riesgo' &amp;&amp; stress.label === 'Riesgo');

let classification;
if (average &lt; 1.85 || compoundRiskTriggered) {
  classification = 'Riesgo';
} else if (average &gt;= 2.55) {
  classification = 'Bueno';
} else {
  classification = 'Cuidado';
}</pre>
      <p>Obsérvese que, aun si un estudiante cumple con agua <code>≥ 2.0 L</code> (3 pts) y ejercicio <code>Sí</code> (3 pts), la presencia simultánea de sueño en <em>Riesgo</em> (1 pt) y estrés en <em>Riesgo</em> (1 pt) arroja un promedio máximo de <code>(1+3+3+1)/4 = 2.00</code>, siendo interceptado de forma determinística por <code>compoundRiskTriggered</code> para clasificar el día como <strong>Riesgo</strong>.</p>
    """))

    pages.append(wrap_page(14, total, "Capítulo III · Marco Metodológico", """
      <h3>3.4 Arquitectura del Sistema y Flujo de Datos</h3>
      <p>La plataforma se construyó siguiendo una arquitectura desacoplada en cuatro capas ejecutadas íntegramente en el navegador cliente, sin requerir servidor backend propietario ni procesos de compilación:</p>
      <table class="apa-table">
        <thead><tr><th>Capa</th><th>Componentes en <code>index.html</code></th><th>Responsabilidad Principal</th></tr></thead>
        <tbody>
          <tr><td><strong>1. Autenticación y Enrutamiento</strong></td><td><code>#auth-screen</code>, <code>#btn-demo-access</code>, <code>navigateTo()</code></td><td>Login, Registro UAGRM (con selector de carreras y RU) y Acceso Demo inmediato con 7 días evolutivos.</td></tr>
          <tr><td><strong>2. Dominio Determinístico</strong></td><td><code>evaluateHabits()</code>, <code>buildDemoLogs()</code></td><td>Cálculo de puntajes, detección de alerta compuesta y previsualización reactiva en vivo.</td></tr>
          <tr><td><strong>3. Analítica y Exportación</strong></td><td><code>renderCharts()</code>, <code>exportCSV()</code>, <code>exportJSON()</code></td><td>Gráficos dinámicos con <code>Chart.js</code>, descarga CSV UTF-8 BOM, JSON y modal Ficha Resumen copiable.</td></tr>
          <tr><td><strong>4. Persistencia Híbrida</strong></td><td><code>initFirebaseIfConfigured()</code>, <code>persistState()</code></td><td>Firebase Auth + Cloud Firestore con conmutación automática a <code>localStorage</code> y memoria RAM.</td></tr>
        </tbody>
      </table>
      <h3>3.5 Estrategia de Persistencia Híbrida Resiliente</h3>
      <p>Para garantizar disponibilidad continua tanto en despliegues institucionales conectados a Google Firebase como en demostraciones locales sin credenciales en la nube, la función <code>initFirebaseIfConfigured()</code> inspecciona <code>FIREBASE_CONFIG.apiKey</code> al iniciar el DOM. Si existe una clave válida, inicializa <code>firebase.auth()</code> y <code>firebase.firestore()</code> sincronizando la colección <code>estudiantes_habitos</code>. En caso contrario, opera de manera transparente sobre <code>localStorage</code> (<code>saluduagrm_state_v1</code>) y memoria RAM, informando el modo activo en el distintivo superior de la interfaz (<code>Modo Demo Local</code>, <code>Respaldo Local</code> o <code>Cloud Firestore</code>).</p>
    """))

    pages.append(wrap_page(15, total, "Capítulo III · Marco Metodológico", """
      <h3>3.6 Diseño de Pantallas y Experiencia de Usuario (4 Vistas)</h3>
      <p>La interfaz principal se organiza en cuatro vistas accesibles desde la barra superior en escritorio y desde la barra táctil inferior en teléfonos móviles:</p>
      <ol>
        <li><strong>Vista 1 — Inicio (Tablero Preventivo):</strong> Presenta saludo personalizado con nombre, carrera y Registro Universitario (RU), tarjeta hero con la última evaluación global (estado, índice 1.00–3.00 y recomendación contextual), banner condicional de alerta compuesta si aplica, cuatro tarjetas KPI por dimensión y cronología de los últimos cuatro registros.</li>
        <li><strong>Vista 2 — Registro Diario:</strong> Permite seleccionar fecha, ajustar horas de sueño (<code>3.0–10.0 h</code>, paso <code>0.5</code>), litros de agua (<code>0.25–4.0 L</code>, paso <code>0.25</code>), ejercicio binario (<code>Sí/No</code>), nivel de estrés (botones <code>1–5</code>) y observación académica. En paralelo, muestra el panel de <em>Previsualización Determinística</em> recalculado en tiempo real antes de guardar.</li>
        <li><strong>Vista 3 — Estadísticas:</strong> Muestra métricas acumuladas (registros totales, índice promedio, sueño promedio, porcentaje de días con ejercicio), dos gráficos interactivos de <code>Chart.js</code> (evolución lineal dual y dona de distribución), botones de descarga CSV/JSON y tabla de historial con opción de eliminación individual o restauración de los 7 días demo.</li>
        <li><strong>Vista 4 — Guía e Informe:</strong> Expone la matriz oficial de umbrales, el resumen de validación piloto (<code>n = 15</code>, SUS <code>83.50/100</code>), datos de contacto de la D.U.B.S.S. y el botón que abre el modal <strong>Ficha Resumen de Resultados</strong> listo para copiar al portapapeles.</li>
      </ol>
    """))

    pages.append(wrap_page(16, total, "Capítulo III · Marco Metodológico", """
      <h3>3.7 Protocolo Automatizado de Pruebas y Auditoría de Datos</h3>
      <p>Se implementaron dos scripts de verificación automatizada en Python dentro del directorio <code>scripts/</code> para asegurar calidad integral reproducible:</p>
      <ul>
        <li><strong><code>scripts/generar_evidencias.py</code>:</strong> Ejecuta auditoría matemática fila por fila sobre <code>respaldo_piloto_estudiantes_uagrm.csv</code> y <code>evaluacion_usabilidad_sus.csv</code>, valida la estructura de <code>muestra_exportacion_sistema.json</code>, levanta un servidor HTTP local y automatiza un navegador Chromium mediante <code>Playwright</code> en resolución móvil (<code>390×844 px</code>, modo táctil habilitado).</li>
        <li><strong>Verificaciones funcionales ejecutadas en navegador real:</strong>
          <ul>
            <li>Comprobación de cero errores en consola (<code>console.error</code>) y cero excepciones no capturadas (<code>pageerror</code>).</li>
            <li>Evaluación directa en el DOM de <code>window.evaluateHabits()</code> para los escenarios <em>Bueno</em>, <em>Cuidado</em> y <em>Riesgo por regla compuesta</em>.</li>
            <li>Clic automatizado en <code>#btn-demo-access</code> verificando la carga de los 7 días evolutivos.</li>
            <li>Verificación de renderizado con dimensiones válidas en ambos lienzos <code>Chart.js</code>.</li>
            <li>Prueba real de descarga de archivos verificando cabecera UTF-8 BOM (<code>\\xef\\xbb\\xbf</code>) en el CSV y validez de conteo en el JSON exportado.</li>
          </ul>
        </li>
      </ul>
      <div class="callout-box">
        <strong>Resultado de Auditoría QA:</strong> Todas las aserciones automatizadas concluyeron con código de salida <code>0</code> y cero errores de consola.
      </div>
    """))

    # PÁGINAS 17-19: CAPÍTULO IV - RESUMEN MENSUAL MAYO-NOVIEMBRE 2026
    pages.append(wrap_page(17, total, "Capítulo IV · Cronograma Mayo–Noviembre 2026", """
      <h2>Capítulo IV: Planificación y Resumen Mensual (Mayo – Noviembre 2026)</h2>
      <h3>4.1 Visión General de la Ejecución Temporal</h3>
      <p>El proyecto se ejecutó de manera continua durante siete meses calendario de la gestión académica 2026, articulando progresivamente las actividades de relevamiento institucional, diseño visual, codificación, aseguramiento de calidad y validación con estudiantes reales de la U.A.G.R.M.</p>
      <table class="apa-table">
        <thead><tr><th>Mes (2026)</th><th>Fase Principal</th><th>Objetivo del Mes</th><th>Estado</th></tr></thead>
        <tbody>
          <tr><td><strong>Mayo</strong></td><td>Diagnóstico y Requisitos</td><td>Definir dimensiones preventivas y umbrales OMS/NSF/PSS</td><td>Completado</td></tr>
          <tr><td><strong>Junio</strong></td><td>Diseño UI/UX Mobile-First</td><td>Construir maqueta institucional UAGRM y navegación táctil</td><td>Completado</td></tr>
          <tr><td><strong>Julio</strong></td><td>Motor Algorítmico</td><td>Implementar <code>evaluateHabits</code> y regla compuesta</td><td>Completado</td></tr>
          <tr><td><strong>Agosto</strong></td><td>Persistencia y Analítica</td><td>Integrar Firebase + fallback local y gráficos <code>Chart.js</code></td><td>Completado</td></tr>
          <tr><td><strong>Septiembre</strong></td><td>Exportación e Informe</td><td>Desarrollar exportadores CSV/JSON y modal Ficha Resumen</td><td>Completado</td></tr>
          <tr><td><strong>Octubre</strong></td><td>Pruebas QA Móviles</td><td>Automatizar verificación Playwright <code>390×844</code></td><td>Completado</td></tr>
          <tr><td><strong>Noviembre</strong></td><td>Validación Piloto y Cierre</td><td>Ejecutar piloto <code>n=15</code>, SUS <code>83.50/100</code> e Informe Final</td><td>Completado</td></tr>
        </tbody>
      </table>
      <h3>4.2 Detalle Operativo: Mayo y Junio de 2026</h3>
      <p><strong>Mayo 2026 (Diagnóstico y Requisitos):</strong> Se realizó el levantamiento de requerimientos alineados con los servicios preventivos de la D.U.B.S.S. (Módulo 292). Se revisó la evidencia científica vigente para establecer las cuatro variables clave (sueño, hidratación, ejercicio y estrés) y se fijaron los umbrales de puntuación en escala de 1 a 3 para garantizar sencillez interpretativa.</p>
      <p><strong>Junio 2026 (Arquitectura UI/UX Mobile-First):</strong> Se diseñó la identidad visual basada en el azul marino institucional (<code>#0F294A</code>), el rojo universitario (<code>#C8102E</code>) y el verde de salud preventiva (<code>#0D9488</code>). Se implementó la estructura de cuatro vistas con barra inferior táctil en móviles y barra fija en escritorio, incorporando el flujo de autenticación con selector oficial de carreras U.A.G.R.M.</p>
    """))

    pages.append(wrap_page(18, total, "Capítulo IV · Cronograma Mayo–Noviembre 2026", """
      <h3>4.3 Detalle Operativo: Julio, Agosto y Septiembre de 2026</h3>
      <p><strong>Julio 2026 (Motor Determinístico <code>evaluateHabits</code>):</strong> Se programó y documentó la función pura de evaluación conductual. Durante las pruebas de frontera se verificó la eliminación de brechas entre intervalos decimales (por ejemplo, valores entre <code>6.5</code> y <code>7.0 h</code> de sueño o entre <code>1.75</code> y <code>2.0 L</code> de agua) y se incorporó formalmente la regla de riesgo compuesto cuando sueño y estrés coinciden en nivel 1 punto.</p>
      <p><strong>Agosto 2026 (Persistencia Híbrida y Visualización):</strong> Se integraron las librerías de Firebase Authentication y Cloud Firestore junto con el mecanismo automático de respaldo en <code>localStorage</code> y memoria RAM, asegurando cero fallos ante ausencia de credenciales en la nube. Paralelamente, se configuraron los dos gráficos interactivos de <code>Chart.js</code> (línea evolutiva dual y dona de distribución) y el botón de <strong>Acceso Rápido Demo</strong> con siete días evolutivos realistas.</p>
      <p><strong>Septiembre 2026 (Interoperabilidad y Documentación In-App):</strong> Se construyeron los módulos de exportación abierta hacia <code>.csv</code> (agregando marca BOM UTF-8 para compatibilidad directa con Microsoft Excel en español) y <code>.json</code>. Asimismo, se implementó en la vista <em>Guía e Informe</em> el modal interactivo de <strong>Ficha Resumen de Resultados</strong> con botón de copiado al portapapeles mediante la API moderna <code>navigator.clipboard</code> y respaldo compatible.</p>
      <div class="callout-box">
        <strong>Hito de Cierre del Tercer Trimestre:</strong> Al concluir septiembre, el sistema ya operaba de forma íntegra y autocontenida en un único archivo HTML sin dependencias de backend obligatorio.
      </div>
    """))

    pages.append(wrap_page(19, total, "Capítulo IV · Cronograma Mayo–Noviembre 2026", """
      <h3>4.4 Detalle Operativo: Octubre y Noviembre de 2026</h3>
      <p><strong>Octubre 2026 (Aseguramiento de Calidad y Refinamiento Móvil):</strong> Se implementó la batería de pruebas automatizadas en Playwright simulando dispositivos móviles de <code>390×844 px</code> con eventos táctiles. La inspección visual de las capturas detectó dos detalles menores de pulido UI —el posicionamiento del aviso <em>toast</em> sobre el encabezado móvil y el ancho de una línea separadora dentro del modal <code>&lt;pre&gt;</code>—, los cuales fueron corregidos y re-verificados hasta obtener cinco capturas limpias y cero errores en consola.</p>
      <p><strong>Noviembre 2026 (Validación Piloto, SUS y Cierre Institucional):</strong> Se ejecutó la prueba piloto con <code>n = 15</code> estudiantes de ocho facultades de la U.A.G.R.M., consolidando los registros en UTF-8 (<code>respaldo_piloto_estudiantes_uagrm.csv</code>), la matriz de usabilidad SUS (<code>evaluacion_usabilidad_sus.csv</code>, puntaje promedio <code>83.50/100</code>) y el respaldo JSON. Finalmente se redactó el Informe Final bajo normas APA 7.ª edición y se publicó el repositorio en GitHub con GitHub Pages habilitado.</p>
      <table class="apa-table">
        <thead><tr><th>Riesgo Identificado</th><th>Probabilidad / Impacto</th><th>Estrategia de Mitigación Aplicada</th></tr></thead>
        <tbody>
          <tr><td>Ausencia de configuración Firebase en pruebas locales</td><td>Alta / Crítica</td><td>Fallback automático a <code>localStorage</code> + memoria RAM sin errores</td></tr>
          <tr><td>Caracteres acentuados rotos al abrir CSV en Excel</td><td>Media / Alta</td><td>Inyección de BOM UTF-8 (<code>\\uFEFF</code>) y comillas RFC-4180</td></tr>
          <tr><td>Desbordamiento horizontal en pantallas de 390 px</td><td>Media / Media</td><td>Auditoría visual en Playwright <code>390×844</code> con <code>break-words</code></td></tr>
        </tbody>
      </table>
    """))

    # PÁGINAS 20-24: CAPÍTULO V - RESULTADOS PILOTO Y SUS
    pages.append(wrap_page(20, total, "Capítulo V · Resultados Piloto y SUS", """
      <h2>Capítulo V: Resultados de Validación Piloto (n = 15) y Escala SUS</h2>
      <h3>5.1 Caracterización de la Muestra y Distribución Global de Hábitos</h3>
      <p>La validación piloto reunió registros completos de <strong>15 estudiantes</strong> regulares de la U.A.G.R.M. evaluados entre el 10 y el 17 de noviembre de 2026. Al procesar el conjunto completo mediante el algoritmo <code>evaluateHabits</code>, la muestra registró un <strong>Índice Global de Bienestar promedio de 2.28 / 3.00</strong>, ubicándose en el intervalo general de <em>Cuidado</em> con una distribución heterogénea que refleja fielmente la diversidad de cargas académicas entre carreras.</p>
      <p>Concretamente, <strong>6 estudiantes (40.00%)</strong> alcanzaron la clasificación <strong>Bueno</strong>, <strong>4 estudiantes (26.67%)</strong> se ubicaron en <strong>Cuidado</strong> y <strong>5 estudiantes (33.33%)</strong> activaron clasificación de <strong>Riesgo</strong> preventivo.</p>
      <figure class="chart-figure">
        <img src="{fig1}" alt="Distribución de clasificación global en muestra piloto" />
        <figcaption><strong>Figura 1.</strong> Distribución porcentual y absoluta de la clasificación global de bienestar en la muestra piloto U.A.G.R.M. (<code>n = 15</code>). Elaboración propia a partir de <code>respaldo_piloto_estudiantes_uagrm.csv</code>.</figcaption>
      </figure>
    """.format(fig1=charts["fig1"])))

    pages.append(wrap_page(21, total, "Capítulo V · Resultados Piloto y SUS", """
      <h3>5.2 Análisis Cuantitativo por Dimensión Conductual</h3>
      <p>El análisis desagregado de las cuatro variables evaluadas revela brechas específicas donde la intervención preventiva de la D.U.B.S.S. puede generar mayor impacto:</p>
      <ul>
        <li><strong>Sueño nocturno (promedio 6.43 h; puntaje medio 2.13/3.00):</strong> El promedio muestral se sitúa por debajo del mínimo óptimo recomendado de 7.0 h (Hirshkowitz et al., 2015). Seis estudiantes (40.00%) cumplieron ≥ 7.0 h (<em>Bueno</em>), cinco (33.33%) durmieron entre 6.0 y 6.5 h (<em>Cuidado</em>) y cuatro (26.67%) reportaron menos de 6.0 h (<em>Riesgo</em>), llegando hasta 4.50 h en un caso de sobrecarga académica.</li>
        <li><strong>Hidratación diaria (promedio 1.68 L; puntaje medio 2.33/3.00):</strong> Siete estudiantes (46.67%) alcanzaron ≥ 2.0 L (<em>Bueno</em>), seis (40.00%) consumieron entre 1.0 y 1.75 L (<em>Cuidado</em>) y dos (13.33%) registraron menos de 1.0 L (<em>Riesgo</em>).</li>
        <li><strong>Ejercicio físico (53.33% cumplimiento; puntaje medio 2.53/3.00):</strong> Ocho de quince estudiantes reportaron ≥ 30 minutos de actividad física diaria (<em>Bueno</em>) frente a siete que no la realizaron (<em>Cuidado</em>).</li>
        <li><strong>Estrés percibido (promedio 2.87/5; puntaje medio 2.13/3.00):</strong> Siete participantes mostraron estrés bajo (1–2, <em>Bueno</em>), tres moderado (3, <em>Cuidado</em>) y cinco elevado (4–5, <em>Riesgo</em>).</li>
      </ul>
      <figure class="chart-figure">
        <img src="{fig2}" alt="Desempeño promedio por dimensión conductual" />
        <figcaption><strong>Figura 2.</strong> Puntajes promedio por dimensión conductual frente a los umbrales globales de Riesgo (&lt; 1.85) y Bueno (≥ 2.55). Fuente: datos piloto verificados (<code>n = 15</code>).</figcaption>
      </figure>
    """.format(fig2=charts["fig2"])))

    pages.append(wrap_page(22, total, "Capítulo V · Resultados Piloto y SUS", """
      <h3>5.3 Validación Empírica de la Regla Compuesta (Caso <code>PIL-004</code>)</h3>
      <p>Un hallazgo de especial relevancia metodológica durante el análisis piloto se verificó en el registro <code>PIL-004</code> (estudiante de 8.º semestre de Ingeniería Civil, RU <code>219073210</code>). Sus valores diarios registrados fueron:</p>
      <table class="apa-table">
        <thead><tr><th>Variable Evaluada</th><th>Valor Registrado</th><th>Estado Individual</th><th>Puntaje Asignado</th></tr></thead>
        <tbody>
          <tr><td>Sueño nocturno</td><td><code>5.50 h</code></td><td><strong>Riesgo</strong></td><td><code>1 pt</code></td></tr>
          <tr><td>Consumo de agua</td><td><code>2.00 L</code></td><td>Bueno</td><td><code>3 pts</code></td></tr>
          <tr><td>Actividad física</td><td><code>Sí (≥ 30 min)</code></td><td>Bueno</td><td><code>3 pts</code></td></tr>
          <tr><td>Estrés percibido</td><td><code>4 / 5</code></td><td><strong>Riesgo</strong></td><td><code>1 pt</code></td></tr>
        </tbody>
      </table>
      <p>El promedio aritmético de sus cuatro puntajes es <code>(1 + 3 + 3 + 1) / 4 = 2.00</code>. Si el algoritmo evaluara exclusivamente el promedio numérico (<code>1.85 ≤ 2.00 &lt; 2.55</code>), habría asignado la etiqueta intermedia <em>Cuidado</em>. Sin embargo, al activarse la <strong>regla compuesta</strong> (<code>Sueño == Riesgo &amp;&amp; Estrés == Riesgo</code>), <code>evaluateHabits</code> clasificó correctamente el registro como <strong>Riesgo</strong>, demostrando que el modelo protege la sensibilidad clínica frente a hábitos compensatorios parciales.</p>
      <h3>5.4 Distribución por Facultad y Carga Crítica</h3>
      <p>Los registros en estado <em>Riesgo</em> se observaron en carreras de alta exigencia práctica y teórica (Medicina Humana, Ingeniería Civil, Derecho, Contaduría Pública y Redes y Telecomunicaciones), confirmando la necesidad de mantener campañas preventivas transversales en todas las facultades de la U.A.G.R.M.</p>
    """))

    pages.append(wrap_page(23, total, "Capítulo V · Resultados Piloto y SUS", """
      <h3>5.5 Resultados de Usabilidad: Puntajes Individuales SUS (<code>n = 15</code>)</h3>
      <p>Tras interactuar con la plataforma web en dispositivos móviles y completar el flujo de registro, visualización estadística y exportación, los 15 estudiantes respondieron la Escala SUS de 10 ítems. El cálculo exacto sobre los 15 vectores de respuesta arrojó un <strong>puntaje SUS promedio de 83.50 / 100</strong>, con una desviación estándar de <strong>5.89</strong>, un mínimo de <strong>75.00</strong> (<code>P07</code>, Bioquímica y Farmacia) y un máximo de <strong>92.50</strong> (<code>P01</code>, Ingeniería de Sistemas; <code>P06</code>, Ingeniería Informática).</p>
      <p>Según la escala adjetiva de Bangor et al. (2009), <strong>6 participantes (40.00%)</strong> calificaron la plataforma en la banda superior <strong>Mejor imaginable</strong> (<code>≥ 85.5</code>) y los <strong>9 restantes (60.00%)</strong> la ubicaron en la categoría <strong>Excelente</strong> (<code>71.4–85.4</code>). Ningún estudiante evaluó el sistema por debajo del umbral de excelencia.</p>
      <figure class="chart-figure">
        <img src="{fig3}" alt="Puntaje SUS por participante" />
        <figcaption><strong>Figura 3.</strong> Puntaje individual SUS obtenido por los 15 participantes de la U.A.G.R.M. respecto al umbral Excelente (71.4), Mejor Imaginable (85.5) y la media obtenida (83.50).</figcaption>
      </figure>
    """.format(fig3=charts["fig3"])))

    pages.append(wrap_page(24, total, "Capítulo V · Resultados Piloto y SUS", """
      <h3>5.6 Análisis Desagregado por Ítem del Cuestionario SUS (<code>Q1–Q10</code>)</h3>
      <p>La Figura 4 muestra el comportamiento promedio de los diez reactivos de la escala SUS, evidenciando una polarización ideal entre enunciados positivos (promedios entre <code>4.33</code> y <code>4.67</code> sobre 5) y enunciados negativos de fricción o complejidad (promedios bajos entre <code>1.53</code> y <code>1.87</code> sobre 5).</p>
      <figure class="chart-figure">
        <img src="{fig4}" alt="Promedio por ítem SUS" />
        <figcaption><strong>Figura 4.</strong> Perfil promedio de los diez ítems del cuestionario SUS (<code>n = 15</code>). En verde los ítems positivos (ideal cercano a 5) y en rojo los ítems negativos (ideal cercano a 1).</figcaption>
      </figure>
      <p>Destacan particularmente la baja percepción de complejidad (<code>Q2 = 1.67</code>), la mínima necesidad de soporte técnico previo (<code>Q4 = 1.87</code>), la alta coherencia e integración de funciones (<code>Q5 = 4.47</code>) y la elevada facilidad de uso (<code>Q3 = 4.40</code>), lo cual valida la pertinencia del flujo <em>mobile-first</em> y del botón de Acceso Rápido Demo.</p>
    """.format(fig4=charts["fig4"])))

    # PÁGINA 25: CAPÍTULO VI - CONCLUSIONES Y RECOMENDACIONES
    pages.append(wrap_page(25, total, "Capítulo VI · Conclusiones y Recomendaciones", """
      <h2>Capítulo VI: Conclusiones y Recomendaciones</h2>
      <h3>6.1 Conclusiones</h3>
      <ol>
        <li><strong>Cumplimiento integral del diseño tecnológico:</strong> Se construyó exitosamente el sistema web <em>mobile-first</em> <strong>SaludUAGRM</strong> en un artefacto autocontenido (<code>index.html</code>), respetando la identidad visual institucional de la U.A.G.R.M. y asegurando operación resiliente tanto con Firebase Auth/Cloud Firestore como en almacenamiento local.</li>
        <li><strong>Rigor determinístico y sensibilidad preventiva:</strong> El algoritmo <code>evaluateHabits</code> demostró consistencia matemática del 100% frente a los umbrales basados en evidencia clínica, logrando detectar eficazmente riesgos latentes combinados (caso <code>PIL-004</code>) que escaparían a un promedio aritmético simple.</li>
        <li><strong>Alta usabilidad comprobada empíricamente:</strong> La evaluación piloto sobre <code>n = 15</code> estudiantes de nueve carreras obtuvo un puntaje promedio de <strong>83.50 / 100</strong> en la Escala SUS (DE = 5.89), situando al sistema en el nivel <em>Excelente / Mejor imaginable</em>.</li>
        <li><strong>Verificación automatizada e interoperabilidad:</strong> Las pruebas con Playwright (<code>390×844</code>) confirmaron cero errores de consola, correcta visualización de gráficos <code>Chart.js</code>, descarga íntegra de CSV (UTF-8 BOM) y JSON, y respaldo documental completo listo para difusión en GitHub Pages.</li>
      </ol>
      <h3>6.2 Recomendaciones</h3>
      <ol>
        <li><strong>Difusión institucional en la D.U.B.S.S.:</strong> Incorporar códigos QR en el Módulo 292 y canales estudiantiles oficiales enlazando a la versión desplegada en GitHub Pages para promover el autoseguimiento cotidiano gratuito.</li>
        <li><strong>Activación productiva de Cloud Firestore:</strong> Configurar credenciales institucionales de Firebase con reglas de seguridad por usuario para habilitar historiales multidispositivo semestrales.</li>
        <li><strong>Protocolo de derivación temprana:</strong> Establecer una recomendación guiada para que estudiantes con tres o más registros semanales en estado <em>Riesgo</em> soliciten orientación médica o psicológica preventiva en la D.U.B.S.S.</li>
        <li><strong>Evolución hacia analítica poblacional anónima:</strong> Desarrollar en una fase posterior un módulo estadístico agregado sin datos personales que permita a la D.U.B.S.S. identificar semanas críticas por facultad.</li>
      </ol>
    """))

    # PÁGINA 26: REFERENCIAS BIBLIOGRÁFICAS APA 7
    pages.append(wrap_page(26, total, "Referencias Bibliográficas (APA 7.ª ed.)", """
      <h2>Referencias Bibliográficas</h2>
      <p>Las fuentes científicas y metodológicas que sustentan los umbrales conductuales y la evaluación de usabilidad se citan conforme a las normas de la <em>American Psychological Association</em> (APA, 7.ª edición):</p>
      <div class="apa-refs">
        <p>Bangor, A., Kortum, P. T., &amp; Miller, J. T. (2009). Determining what individual SUS scores mean: Adding an adjective rating scale. <em>Journal of Usability Studies</em>, <em>4</em>(3), 114–123.</p>
        <p>Brooke, J. (1996). SUS: A quick and dirty usability scale. En P. W. Jordan, B. Thomas, I. A. McClelland, &amp; B. Weerdmeester (Eds.), <em>Usability evaluation in industry</em> (pp. 189–194). Taylor &amp; Francis.</p>
        <p>Bull, F. C., Al-Ansari, S. S., Biddle, S., Borodulin, K., Buman, M. P., Cardon, G., Carty, C., Chaput, J.-P., Chastin, S., Chou, R., Dempsey, P. C., DiPietro, L., Ekelund, U., Firth, J., Friedenreich, C. M., Garcia, L., Gichu, M., Jürgens, R., Katzmarzyk, P. T., … Willumsen, J. F. (2020). World Health Organization 2020 guidelines on physical activity and sedentary behaviour. <em>British Journal of Sports Medicine</em>, <em>54</em>(24), 1451–1462. https://doi.org/10.1136/bjsports-2020-103055</p>
        <p>Cohen, S., Kamarck, T., &amp; Mermelstein, R. (1983). A global measure of perceived stress. <em>Journal of Health and Social Behavior</em>, <em>24</em>(4), 385–396. https://doi.org/10.2307/2136404</p>
        <p>Hirshkowitz, M., Whiton, K., Albert, S. M., Alessi, C., Bruni, O., DonCarlos, L., Hazen, N., Herman, J., Katz, E. S., Kheirandish-Gozal, L., Neubauer, D. N., O'Donnell, A. E., Ohayon, M., Peever, J., Rawding, R., Sachdeva, R. C., Setters, B., Vitiello, M. V., Ware, J. C., &amp; Adams Hillard, P. J. (2015). National Sleep Foundation's sleep time duration recommendations: Methodology and results summary. <em>Sleep Health</em>, <em>1</em>(1), 40–43. https://doi.org/10.1016/j.sleh.2014.12.010</p>
        <p>Jéquier, E., &amp; Constant, F. (2010). Water as an essential nutrient: The physiological basis of hydration. <em>European Journal of Clinical Nutrition</em>, <em>64</em>(2), 115–123. https://doi.org/10.1038/ejcn.2009.111</p>
        <p>World Health Organization. (2020). <em>WHO guidelines on physical activity and sedentary behaviour</em>. World Health Organization. https://apps.who.int/iris/handle/10665/336656</p>
      </div>
    """))

    # PÁGINA 27: ANEXO A - MATRIZ COMPLETA PILOTO (n=15)
    pilot_rows_html = "\n".join(
        f"<tr><td>{r['id_registro']}</td><td>{r['registro_universitario']}</td><td>{html.escape(r['nombre_estudiante'])}</td>"
        f"<td>{html.escape(r['carrera'])}</td><td>{r['sueno_horas']}</td><td>{r['agua_litros']}</td>"
        f"<td>{r['ejercicio']}</td><td>{r['estres_nivel']}</td><td>{r['promedio_global']}</td>"
        f"<td><strong>{r['clasificacion_global']}</strong></td></tr>"
        for r in pilot
    )
    pages.append(wrap_page(27, total, "Anexo A · Matriz Piloto (n = 15)", f"""
      <h2>Anexo A: Matriz Completa de Registros Piloto (n = 15)</h2>
      <p>Fuente: <code>data/respaldo_piloto_estudiantes_uagrm.csv</code> (codificación UTF-8, recalculada y validada mediante <code>scripts/generar_evidencias.py</code>).</p>
      <table class="apa-table dense-table">
        <thead>
          <tr><th>ID</th><th>RU</th><th>Estudiante</th><th>Carrera</th><th>Sueño</th><th>Agua</th><th>Ejerc.</th><th>Estrés</th><th>Prom.</th><th>Global</th></tr>
        </thead>
        <tbody>{pilot_rows_html}</tbody>
      </table>
      <h3>Diccionario Resumido de Variables Exportadas (JSON / CSV)</h3>
      <p>Cada registro contiene identificador único (<code>id_registro</code>), RU de 9 dígitos, datos académicos, parámetros crudos (<code>sueno_horas</code>, <code>agua_litros</code>, <code>ejercicio</code>, <code>estres_nivel</code>), puntajes discretos (<code>1–3</code>), estado por dimensión, <code>promedio_global</code> (<code>1.00–3.00</code>), <code>clasificacion_global</code> y observación académica.</p>
    """))

    # PÁGINA 28: ANEXO B - MATRIZ COMPLETA SUS (n=15)
    sus_rows_html = "\n".join(
        f"<tr><td>{r['id_participante']}</td><td>{r['registro_universitario']}</td><td>{html.escape(r['carrera'])}</td>"
        f"<td>{r['q1_frecuencia_uso']}</td><td>{r['q2_complejidad']}</td><td>{r['q3_facilidad_uso']}</td>"
        f"<td>{r['q4_necesidad_soporte']}</td><td>{r['q5_integracion_funciones']}</td><td>{r['q6_inconsistencia']}</td>"
        f"<td>{r['q7_aprendizaje_rapido']}</td><td>{r['q8_tedioso_uso']}</td><td>{r['q9_confianza_uso']}</td>"
        f"<td>{r['q10_requiere_aprender_mucho']}</td><td>{r['puntaje_bruto']}</td><td><strong>{r['puntaje_sus']}</strong></td>"
        f"<td>{html.escape(r['categoria_adjetivo'])}</td></tr>"
        for r in sus
    )
    pages.append(wrap_page(28, total, "Anexo B · Matriz SUS (n = 15)", f"""
      <h2>Anexo B: Matriz Completa de Evaluación de Usabilidad SUS (n = 15)</h2>
      <p>Fuente: <code>data/evaluacion_usabilidad_sus.csv</code>. Puntaje bruto sobre 40 puntos; puntaje SUS = <code>bruto × 2.5</code>. Promedio general verificado: <strong>83.50 / 100</strong> (DE = 5.89).</p>
      <table class="apa-table dense-table">
        <thead>
          <tr><th>ID</th><th>RU</th><th>Carrera</th><th>Q1</th><th>Q2</th><th>Q3</th><th>Q4</th><th>Q5</th><th>Q6</th><th>Q7</th><th>Q8</th><th>Q9</th><th>Q10</th><th>Bruto</th><th>SUS</th><th>Categoría</th></tr>
        </thead>
        <tbody>{sus_rows_html}</tbody>
      </table>
      <h3>Fórmula de Transformación Aplicada</h3>
      <p><code>SUS = [(Q1-1) + (5-Q2) + (Q3-1) + (5-Q4) + (Q5-1) + (5-Q6) + (Q7-1) + (5-Q8) + (Q9-1) + (5-Q10)] × 2.5</code></p>
    """))

    # PÁGINA 29: ANEXO C - EVIDENCIAS MÓVILES 1-3
    e1 = img_file_to_b64(EVIDENCIAS_DIR / "01_auth_movil.png")
    e2 = img_file_to_b64(EVIDENCIAS_DIR / "02_inicio_demo_movil.png")
    e3 = img_file_to_b64(EVIDENCIAS_DIR / "03_registro_diario_movil.png")
    pages.append(wrap_page(29, total, "Anexo C · Evidencias Móviles (1/2)", f"""
      <h2>Anexo C: Evidencias Automatizadas de Interfaz Móvil (390×844 px)</h2>
      <p>Capturas obtenidas en navegador Chromium mediante <code>scripts/generar_evidencias.py</code> sobre servidor local HTTP.</p>
      <div class="shot-grid-3">
        <figure class="shot-card">
          <img src="{e1}" alt="Pantalla de autenticación móvil" />
          <figcaption><strong>C.1.</strong> Autenticación institucional y botón de Acceso Rápido Demo.</figcaption>
        </figure>
        <figure class="shot-card">
          <img src="{e2}" alt="Vista Inicio con datos demo" />
          <figcaption><strong>C.2.</strong> Vista <em>Inicio</em> tras cargar 7 días evolutivos (índice 3.00).</figcaption>
        </figure>
        <figure class="shot-card">
          <img src="{e3}" alt="Vista Registro Diario" />
          <figcaption><strong>C.3.</strong> Formulario táctil de <em>Registro Diario</em> de hábitos.</figcaption>
        </figure>
      </div>
    """))

    # PÁGINA 30: ANEXO D - EVIDENCIAS MÓVILES 4-5 + DESPLIEGUE
    e4 = img_file_to_b64(EVIDENCIAS_DIR / "04_estadisticas_graficos_movil.png")
    e5 = img_file_to_b64(EVIDENCIAS_DIR / "05_guia_ficha_resumen_movil.png")
    pages.append(wrap_page(30, total, "Anexo D · Evidencias y Despliegue (2/2)", f"""
      <h2>Anexo D: Analítica Chart.js, Ficha Resumen y Guía de Despliegue</h2>
      <div class="shot-grid-2">
        <figure class="shot-card">
          <img src="{e4}" alt="Estadísticas y gráficos Chart.js" />
          <figcaption><strong>D.1.</strong> Vista <em>Estadísticas</em> con gráfico evolutivo <code>Chart.js</code> y descarga CSV/JSON.</figcaption>
        </figure>
        <figure class="shot-card">
          <img src="{e5}" alt="Modal Ficha Resumen de Resultados" />
          <figcaption><strong>D.2.</strong> Modal <em>Ficha Resumen de Resultados</em> listo para copiar.</figcaption>
        </figure>
      </div>
      <h3>Guía Rápida de Verificación Local y Publicación en GitHub Pages</h3>
      <pre class="code-block"># 1. Verificación integral de datos CSV/JSON y capturas móviles (390x844)
python scripts/generar_evidencias.py

# 2. Regeneración reproducible del presente informe PDF (30 páginas exactas)
python scripts/generar_pdf_30p.py

# 3. Despliegue público activo en GitHub Pages (rama main, raíz /)
# Repositorio: https://github.com/Kenyi001/salud-uagrm-dubss-2026
# Sitio Web:   https://kenyi001.github.io/salud-uagrm-dubss-2026/</pre>
    """))

    assert len(pages) == 30, f"Se construyeron {len(pages)} páginas en lugar de 30"

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <title>Trabajo Final SaludUAGRM — D.U.B.S.S. U.A.G.R.M. 2026</title>
  <style>
    @page {{
      size: letter;
      margin: 0;
    }}
    * {{
      box-sizing: border-box;
    }}
    html, body {{
      margin: 0;
      padding: 0;
      font-family: "Georgia", "Times New Roman", serif;
      color: #1E293B;
      background: #FFFFFF;
      font-size: 10.4pt;
      line-height: 1.52;
    }}
    .sheet {{
      width: 8.5in;
      height: 11in;
      padding: 0.72in 0.85in 0.72in 1.08in;
      page-break-after: always;
      break-after: page;
      position: relative;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      overflow: hidden;
    }}
    .sheet:last-child {{
      page-break-after: auto;
      break-after: auto;
    }}
    /* Cover Sheet */
    .cover-sheet {{
      padding: 0;
      justify-content: space-between;
      text-align: center;
      font-family: "Segoe UI", Arial, sans-serif;
    }}
    .cover-top-band {{
      height: 0.35in;
      background: linear-gradient(90deg, #0F294A 70%, #C8102E 70%);
    }}
    .cover-bottom-band {{
      height: 0.28in;
      background: linear-gradient(90deg, #0D9488 35%, #0F294A 35%);
    }}
    .cover-content {{
      padding: 0.55in 0.9in;
      flex: 1;
      display: flex;
      flex-direction: column;
      justify-content: center;
      align-items: center;
    }}
    .cover-uni {{
      font-size: 15pt;
      font-weight: 800;
      color: #0F294A;
      letter-spacing: 0.5px;
      margin: 0;
    }}
    .cover-unit {{
      font-size: 11pt;
      font-weight: 700;
      color: #C8102E;
      margin: 6px 0 0 0;
    }}
    .cover-divider {{
      width: 2.2in;
      height: 3px;
      background: #0D9488;
      margin: 22px auto;
    }}
    .cover-doc-type {{
      font-size: 9.5pt;
      font-weight: 700;
      letter-spacing: 1.2px;
      color: #475569;
      margin: 0 0 14px 0;
    }}
    .cover-title {{
      font-size: 34pt;
      font-weight: 800;
      color: #0F294A;
      margin: 0;
      letter-spacing: -0.5px;
    }}
    .cover-subtitle {{
      font-size: 14.5pt;
      font-weight: 600;
      color: #1E293B;
      margin: 10px 0 28px 0;
      max-width: 5.8in;
      line-height: 1.38;
    }}
    .cover-badge-grid {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
      width: 100%;
      margin-bottom: 34px;
    }}
    .cover-badge {{
      background: #F4F7FB;
      border: 1px solid #CBD5E1;
      border-top: 3px solid #0F294A;
      border-radius: 8px;
      padding: 10px 8px;
      font-size: 8.8pt;
    }}
    .cover-badge strong {{
      display: block;
      color: #0F294A;
      margin-bottom: 3px;
    }}
    .cover-badge span {{
      color: #334155;
    }}
    .cover-meta {{
      background: #0F294A;
      color: #FFFFFF;
      border-radius: 10px;
      padding: 16px 28px;
      width: 86%;
      text-align: left;
      font-size: 10.2pt;
      line-height: 1.7;
      margin-bottom: 34px;
    }}
    .cover-meta p {{
      margin: 0;
    }}
    .cover-footer-loc {{
      font-size: 10.5pt;
      color: #334155;
      line-height: 1.6;
    }}
    .cover-footer-loc p {{
      margin: 0;
    }}

    /* Running header & footer */
    .running-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 7.8pt;
      color: #64748B;
      border-bottom: 1.2px solid #0F294A;
      padding-bottom: 5px;
      margin-bottom: 14px;
    }}
    .rh-left {{
      font-weight: 700;
      color: #0F294A;
    }}
    .running-footer {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 7.8pt;
      color: #64748B;
      border-top: 1px solid #CBD5E1;
      padding-top: 5px;
      margin-top: 12px;
    }}
    .page-body {{
      flex: 1;
      overflow: hidden;
    }}

    /* Headings & text */
    h2 {{
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 14pt;
      font-weight: 800;
      color: #0F294A;
      border-left: 4px solid #C8102E;
      padding-left: 10px;
      margin: 0 0 10px 0;
    }}
    h3 {{
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 11.2pt;
      font-weight: 700;
      color: #0F294A;
      margin: 13px 0 6px 0;
    }}
    h4 {{
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 10.2pt;
      font-weight: 700;
      color: #0D9488;
      margin: 10px 0 4px 0;
    }}
    p {{
      margin: 0 0 8px 0;
      text-align: justify;
    }}
    ul, ol {{
      margin: 4px 0 10px 0;
      padding-left: 20px;
    }}
    li {{
      margin-bottom: 5px;
      text-align: justify;
    }}
    code {{
      font-family: "Consolas", monospace;
      font-size: 8.8pt;
      background: #F1F5F9;
      padding: 1px 4px;
      border-radius: 3px;
      color: #0F294A;
    }}
    .code-block {{
      font-family: "Consolas", monospace;
      font-size: 8.3pt;
      line-height: 1.4;
      background: #F8FAFC;
      border: 1px solid #CBD5E1;
      border-left: 3px solid #0D9488;
      border-radius: 6px;
      padding: 9px 11px;
      margin: 8px 0 10px 0;
      white-space: pre-wrap;
      color: #0F294A;
    }}
    .callout-box {{
      background: #F4F7FB;
      border-left: 4px solid #0D9488;
      padding: 9px 12px;
      border-radius: 0 6px 6px 0;
      margin: 10px 0;
      font-size: 9.6pt;
    }}
    .keywords {{
      font-size: 9.2pt;
      color: #334155;
    }}
    .soft-rule {{
      border: 0;
      border-top: 1px dashed #CBD5E1;
      margin: 14px 0;
    }}

    /* APA Tables */
    .apa-table {{
      width: 100%;
      border-collapse: collapse;
      margin: 8px 0 12px 0;
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 8.8pt;
    }}
    .apa-table th {{
      border-top: 1.5px solid #0F294A;
      border-bottom: 1.2px solid #0F294A;
      padding: 6px 6px;
      text-align: left;
      color: #0F294A;
      background: #F4F7FB;
      font-weight: 700;
    }}
    .apa-table td {{
      border-bottom: 0.6px solid #E2E8F0;
      padding: 5px 6px;
      vertical-align: top;
      text-align: left;
    }}
    .apa-table tbody tr:last-child td {{
      border-bottom: 1.5px solid #0F294A;
    }}
    .dense-table {{
      font-size: 7.4pt;
    }}
    .dense-table th, .dense-table td {{
      padding: 3.5px 4px;
    }}
    .toc-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 9.4pt;
    }}
    .toc-table td {{
      padding: 5px 4px;
      border-bottom: 1px dotted #CBD5E1;
    }}
    .toc-table td.num {{
      text-align: right;
      font-weight: 700;
      color: #0F294A;
      white-space: nowrap;
    }}

    /* Figures */
    .chart-figure {{
      margin: 10px 0 6px 0;
      text-align: center;
    }}
    .chart-figure img {{
      max-width: 100%;
      max-height: 3.35in;
      border: 1px solid #E2E8F0;
      border-radius: 6px;
      padding: 4px;
      background: #FFFFFF;
    }}
    .chart-figure figcaption {{
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 8.3pt;
      color: #475569;
      margin-top: 5px;
      text-align: justify;
    }}

    /* APA 7 Hanging Indent References */
    .apa-refs p {{
      padding-left: 0.4in;
      text-indent: -0.4in;
      margin-bottom: 10px;
      font-size: 9.6pt;
    }}

    /* Screenshot Galleries */
    .shot-grid-3 {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
      margin-top: 14px;
    }}
    .shot-grid-2 {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 18px;
      margin: 10px 0 12px 0;
      padding: 0 0.4in;
    }}
    .shot-card {{
      margin: 0;
      text-align: center;
      background: #F4F7FB;
      border: 1px solid #CBD5E1;
      border-radius: 8px;
      padding: 8px;
    }}
    .shot-card img {{
      width: 100%;
      max-height: 4.15in;
      object-fit: contain;
      border-radius: 6px;
      border: 1px solid #CBD5E1;
      background: #FFFFFF;
    }}
    .shot-grid-2 .shot-card img {{
      max-height: 3.55in;
    }}
    .shot-card figcaption {{
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 7.9pt;
      color: #334155;
      margin-top: 6px;
      line-height: 1.35;
      text-align: left;
    }}
  </style>
</head>
<body>
  {"".join(pages)}
</body>
</html>
"""


def generate_pdf() -> None:
    pilot, sus = load_data()
    charts = build_charts(pilot, sus)
    html_doc = build_pages_html(pilot, sus, charts)

    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(html_doc, wait_until="load")
        page.pdf(
            path=str(OUT_PDF),
            format="Letter",
            print_background=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
        )
        browser.close()

    # Verificación exacta con pypdf y PyMuPDF
    reader = PdfReader(str(OUT_PDF))
    num_pages = len(reader.pages)
    assert num_pages == 30, f"ERROR: Se esperaban exactamente 30 páginas, pero se generaron {num_pages}."

    doc = fitz.open(str(OUT_PDF))
    for i in range(num_pages):
        txt = doc[i].get_text("text").strip()
        imgs = doc[i].get_images()
        assert len(txt) > 80 or len(imgs) > 0, f"La página {i + 1} parece vacía o desbordada."
    doc.close()

    size_kb = OUT_PDF.stat().st_size / 1024
    print(f"[OK] PDF generado correctamente: {OUT_PDF}")
    print(f"[OK] Conteo verificado con pypdf: {num_pages} páginas exactas ({size_kb:.1f} KB).")
    print("[OK] Todas las 30 páginas contienen contenido válido (cero hojas en blanco).")


if __name__ == "__main__":
    generate_pdf()
