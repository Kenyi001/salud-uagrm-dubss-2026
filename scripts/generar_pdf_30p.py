"""
Generador oficial del Informe Final DICIT-UAGRM 2026 en PDF:
  docs/TRABAJO_FINAL_DUBSS_UAGRM_2026.pdf

Cumple estrictamente el "FORMATO DE INFORME FINAL DE TRABAJO DE INVESTIGACIÓN 2026"
de la Dirección de Investigación, Ciencia, Innovación y Tecnología (DICIT - UAGRM):
  - PORTADA oficial con escudo UAGRM, unidad de investigación, facultad/carrera,
    título, categoría, área de conocimiento, autora en orden alfabético, supervisión y fecha.
  - ÍNDICE dinámico de contenido, de cuadros/tablas y de figuras/ilustraciones con
    numeración exacta calculada mediante renderizado en dos pasadas (two-pass layout).
  - CUERPO DEL TEXTO: Resumen (150-250 palabras, 1 párrafo continuo), Abstract,
    1. Introducción, 2. Marco Teórico, 3. Marco Metodológico, 4. Resultados Obtenidos
    y Análisis, 5. Conclusiones y Recomendaciones, 6. Propuestas.
  - MATERIAL DE REFERENCIA: 26 Referencias Bibliográficas verificadas en formato APA 7.ª ed.
    (todas citadas explícitamente en el texto) + Anexos 1 al 4 numerados y citados.
  - FORMATO: Hoja Carta, márgenes 2,5 cm en los cuatro lados, fuente Arial 12 pt texto
    general (10 pt notas/fuentes y tablas), interlineado 1,5 (sencillo en tablas),
    sangría de primera línea 1,27 cm, alineación a la izquierda (bandera, sin justificar),
    y nota ética institucional.
"""

import base64
import csv
import html
import io
import os
import re
import statistics
import tempfile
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
LOGO_PATH = ROOT / "docs" / "assets" / "uagrm_logo.png"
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


def img_to_b64(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_charts(pilot: list, sus: list) -> dict:
    plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    # Figura 1: Distribución Clasificación Global
    dist = Counter(r["clasificacion_global"] for r in pilot)
    labels = ["Bueno", "Cuidado", "Riesgo"]
    counts = [dist.get(k, 0) for k in labels]
    colors = ["#0D9488", "#D97706", "#C8102E"]

    fig1, ax1 = plt.subplots(figsize=(6.2, 3.1))
    bars = ax1.bar(labels, counts, color=colors, width=0.50, edgecolor="#0F294A", linewidth=0.6)
    ax1.set_ylim(0, max(counts) + 2)
    ax1.set_ylabel("Número de Estudiantes", fontsize=9, color="#0F294A")
    ax1.set_title("Distribución de Clasificación Global en Muestra Piloto (n = 15)", fontsize=10, fontweight="bold", color="#0F294A", pad=8)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.set_axisbelow(True)
    for bar, c in zip(bars, counts):
        pct = c / len(pilot) * 100
        ax1.text(bar.get_x() + bar.get_width() / 2, c + 0.18, f"{c} est. ({pct:.2f}%)", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0F294A")
    fig1_b64 = fig_to_b64(fig1)

    # Figura 2: Puntajes promedio por dimensión
    dims = ["Sueño\nNocturno", "Hidratación\nDiaria", "Ejercicio\nFísico", "Control de\nEstrés", "Índice\nGlobal"]
    means = [
        statistics.mean(float(r["puntaje_sueno"]) for r in pilot),
        statistics.mean(float(r["puntaje_agua"]) for r in pilot),
        statistics.mean(float(r["puntaje_ejercicio"]) for r in pilot),
        statistics.mean(float(r["puntaje_estres"]) for r in pilot),
        statistics.mean(float(r["promedio_global"]) for r in pilot),
    ]
    fig2, ax2 = plt.subplots(figsize=(6.2, 3.1))
    bar_colors = ["#0F294A", "#0D9488", "#059669", "#C8102E", "#1D4ED8"]
    bars2 = ax2.barh(dims[::-1], means[::-1], color=bar_colors[::-1], height=0.55)
    ax2.set_xlim(0, 3.25)
    ax2.axvline(1.85, color="#C8102E", linestyle=":", linewidth=1.2, label="Umbral Riesgo (< 1.85)")
    ax2.axvline(2.55, color="#0D9488", linestyle="--", linewidth=1.2, label="Umbral Bueno (>= 2.55)")
    ax2.set_xlabel("Puntaje Promedio (Escala 1.00 - 3.00)", fontsize=9, color="#0F294A")
    ax2.grid(axis="x", linestyle="--", alpha=0.4)
    ax2.set_axisbelow(True)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2, fontsize=8, frameon=True)
    ax2.set_title("Desempeño Promedio por Dimensión Conductual (n = 15)", fontsize=10, fontweight="bold", color="#0F294A", pad=10)
    for b, m in zip(bars2, means[::-1]):
        ax2.text(m + 0.05, b.get_y() + b.get_height() / 2, f"{m:.2f}", va="center", fontsize=8.5, fontweight="bold", color="#0F294A")
    fig2_b64 = fig_to_b64(fig2)

    # Figura 3: Puntajes individuales SUS
    pids = [r["id_participante"] for r in sus]
    sscores = [float(r["puntaje_sus"]) for r in sus]
    sus_mean = statistics.mean(sscores)
    fig3, ax3 = plt.subplots(figsize=(6.3, 3.1))
    c_sus = ["#0D9488" if s >= 85.5 else "#0F294A" for s in sscores]
    ax3.bar(pids, sscores, color=c_sus, width=0.60)
    ax3.axhline(sus_mean, color="#C8102E", linestyle="-", linewidth=1.5, label=f"Media Piloto = {sus_mean:.2f}/100")
    ax3.axhline(85.5, color="#0D9488", linestyle="--", linewidth=1.1, label="Mejor Imaginable (85.5)")
    ax3.axhline(71.4, color="#D97706", linestyle=":", linewidth=1.1, label="Umbral Excelente (71.4)")
    ax3.set_ylim(0, 106)
    ax3.set_ylabel("Puntaje SUS (0 - 100)", fontsize=9, color="#0F294A")
    ax3.set_title("Puntaje de Usabilidad SUS por Participante (n = 15)", fontsize=10, fontweight="bold", color="#0F294A", pad=8)
    ax3.tick_params(axis="x", labelsize=8)
    ax3.grid(axis="y", linestyle="--", alpha=0.4)
    ax3.set_axisbelow(True)
    ax3.legend(loc="lower right", fontsize=7.5, frameon=True)
    fig3_b64 = fig_to_b64(fig3)

    # Figura 4: Promedio por ítem SUS (Q1-Q10)
    q_cols = [
        ("q1_frecuencia_uso", "Q1 Uso (+)"),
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

    fig4, ax4 = plt.subplots(figsize=(6.3, 3.1))
    bars4 = ax4.bar(range(10), q_means, color=q_colors, width=0.56)
    ax4.set_xticks(range(10))
    ax4.set_xticklabels(q_labels, rotation=26, ha="right", fontsize=7.5)
    ax4.set_ylim(0, 5.5)
    ax4.set_ylabel("Promedio Likert (1 - 5)", fontsize=9, color="#0F294A")
    ax4.set_title("Perfil Promedio por Ítem SUS: Positivos (+) vs. Negativos (-)", fontsize=10, fontweight="bold", color="#0F294A", pad=8)
    ax4.grid(axis="y", linestyle="--", alpha=0.4)
    ax4.set_axisbelow(True)
    for b, m in zip(bars4, q_means):
        ax4.text(b.get_x() + b.get_width() / 2, m + 0.1, f"{m:.2f}", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#0F294A")
    fig4_b64 = fig_to_b64(fig4)

    return {"fig1": fig1_b64, "fig2": fig2_b64, "fig3": fig3_b64, "fig4": fig4_b64}


# 26 referencias verificadas en formato APA 7.ª edición (19 de 2022-2026 + 7 clásicos/manuales)
REFERENCES = [
    ("American Psychological Association", "2020", "American Psychological Association. (2020). <i>Publication manual of the American Psychological Association</i> (7th ed.). https://doi.org/10.1037/0000165-000"),
    ("Amú-Ruiz", "2024", "Amú-Ruiz, F., Coronado-Amaya, J. A., Afanador-Restrepo, D. F., &amp; Revelo-Cano, J. A. (2024). Efectos de la actividad física en estudiantes universitarios con trastornos de salud mental: una revisión sistemática con metaanálisis. <i>Retos</i>, <i>59</i>, 982–1002. https://doi.org/10.47197/retos.v59.108367"),
    ("Bangor", "2009", "Bangor, A., Kortum, P. T., &amp; Miller, J. T. (2009). Determining what individual SUS scores mean: Adding an adjective rating scale. <i>Journal of Usability Studies</i>, <i>4</i>(3), 114–123."),
    ("Bi", "2024", "Bi, S., Yuan, J., Wang, Y., Zhang, W., Zhang, L., Zhang, Y., Zhu, R., &amp; Luo, L. (2024). Effectiveness of digital health interventions in promoting physical activity among college students: Systematic review and meta-analysis. <i>Journal of Medical Internet Research</i>, <i>26</i>, e51714. https://doi.org/10.2196/51714"),
    ("Brooke", "1996", "Brooke, J. (1996). SUS: A quick and dirty usability scale. En P. W. Jordan, B. Thomas, I. A. McClelland, &amp; B. Weerdmeester (Eds.), <i>Usability evaluation in industry</i> (pp. 189–194). Taylor &amp; Francis."),
    ("Bull", "2020", "Bull, F. C., Al-Ansari, S. S., Biddle, S., Borodulin, K., Buman, M. P., Cardon, G., Carty, C., Chaput, J.-P., Chastin, S., Chou, R., Dempsey, P. C., DiPietro, L., Ekelund, U., Firth, J., Friedenreich, C. M., Garcia, L., Gichu, M., Jürgens, R., Katzmarzyk, P. T., … Willumsen, J. F. (2020). World Health Organization 2020 guidelines on physical activity and sedentary behaviour. <i>British Journal of Sports Medicine</i>, <i>54</i>(24), 1451–1462. https://doi.org/10.1136/bjsports-2020-103055"),
    ("Chust-Hernández", "2023", "Chust-Hernández, P., &amp; López-González, E. (2023). Efficacy of non-pharmacological interventions to reduce academic stress in higher education students: A systematic review. <i>Ansiedad y Estrés</i>, <i>29</i>(1), 45–62. https://doi.org/10.5093/anyes2023a6"),
    ("Cohen", "1983", "Cohen, S., Kamarck, T., &amp; Mermelstein, R. (1983). A global measure of perceived stress. <i>Journal of Health and Social Behavior</i>, <i>24</i>(4), 385–396. https://doi.org/10.2307/2136404"),
    ("De la Hoz", "2023", "De la Hoz, A., Melo, L., Álvarez, A., Cañada, F., &amp; Cubero, J. (2023). The promotion of healthy hydration habits through educational robotics in university students. <i>Healthcare</i>, <i>11</i>(15), 2160. https://doi.org/10.3390/healthcare11152160"),
    ("Doolin", "2018", "Doolin, J., Vilches, J. E., Cooper, C. M., Gipson, C. S., &amp; Sorensen, W. (2018). Perceived stress and worldview influence sleep quality in Bolivian and United States university students. <i>Sleep Health</i>, <i>4</i>(6), 537–543. https://doi.org/10.1016/j.sleh.2018.08.006"),
    ("Dube", "2022", "Dube, A., Gouws, C., &amp; Breukelman, G. (2022). Effects of hypohydration and fluid balance in athletes' cognitive performance: A systematic review. <i>African Health Sciences</i>, <i>22</i>(1), 367–376. https://doi.org/10.4314/ahs.v22i1.45"),
    ("Gao", "2023", "Gao, X., Li, C., Han, B., Xu, P., &amp; Qu, C. (2023). The relationship between health belief and sleep quality of Chinese college students: The mediating role of physical activity and moderating effect of mobile phone addiction. <i>Frontiers in Public Health</i>, <i>11</i>, 1108911. https://doi.org/10.3389/fpubh.2023.1108911"),
    ("Gardani", "2022", "Gardani, M., Bradford, D. R. R., Russell, K., Allan, S., Beattie, L., Ellis, J. G., &amp; Kyle, S. D. (2022). A systematic review and meta-analysis of poor sleep, insomnia symptoms and stress in undergraduate students. <i>Sleep Medicine Reviews</i>, <i>61</i>, 101565. https://doi.org/10.1016/j.smrv.2021.101565"),
    ("Hirshkowitz", "2015", "Hirshkowitz, M., Whiton, K., Albert, S. M., Alessi, C., Bruni, O., DonCarlos, L., Hazen, N., Herman, J., Katz, E. S., Kheirandish-Gozal, L., Neubauer, D. N., O'Donnell, A. E., Ohayon, M., Peever, J., Rawding, R., Sachdeva, R. C., Setters, B., Vitiello, M. V., Ware, J. C., &amp; Adams Hillard, P. J. (2015). National Sleep Foundation's sleep time duration recommendations: Methodology and results summary. <i>Sleep Health</i>, <i>1</i>(1), 40–43. https://doi.org/10.1016/j.sleh.2014.12.010"),
    ("Hyzy", "2022", "Hyzy, M., Bond, R., Mulvenna, M., Bai, L., Dix, A., Leigh, S., &amp; Hunt, S. (2022). System Usability Scale benchmarking for digital health apps: Meta-analysis. <i>JMIR mHealth and uHealth</i>, <i>10</i>(8), e37290. https://doi.org/10.2196/37290"),
    ("Jéquier", "2010", "Jéquier, E., &amp; Constant, F. (2010). Water as an essential nutrient: The physiological basis of hydration. <i>European Journal of Clinical Nutrition</i>, <i>64</i>(2), 115–123. https://doi.org/10.1038/ejcn.2009.111"),
    ("Lu", "2025", "Lu, Y.-A., Lin, H.-C., &amp; Tsai, P.-S. (2025). Effects of digital sleep interventions on sleep among college students and young adults: Systematic review and meta-analysis. <i>Journal of Medical Internet Research</i>, <i>27</i>, e69657. https://doi.org/10.2196/69657"),
    ("Muñoz-Donoso", "2023", "Muñoz-Donoso, D., Soto-Sánchez, J., Leyton, B., Carrasco-Beltrán, H., &amp; Valdés Cabezas, E. (2023). Nivel de actividad física y estrés académico percibido por estudiantes universitarios del área de salud durante el periodo de exámenes. <i>Retos</i>, <i>49</i>, 22–28. https://doi.org/10.47197/retos.v49.98037"),
    ("Nishi", "2023", "Nishi, S. K., Babio, N., Paz-Graniel, I., Serra-Majem, L., Vioque, J., Fitó, M., Corella, D., Pintó, X., Bueno-Cavanillas, A., Tur, J. A., Diez-Ricote, L., Martínez, J. A., Gómez-Martínez, C., González-Botella, A., Castañer, O., Alvarez-Sala, A., Montesdeoca-Mendoza, C., Fanlo-Maresma, M., Cano-Ibáñez, N., … Salas-Salvadó, J. (2023). Water intake, hydration status and 2-year changes in cognitive performance: A prospective cohort study. <i>BMC Medicine</i>, <i>21</i>, 82. https://doi.org/10.1186/s12916-023-02771-4"),
    ("Paricahua-Peralta", "2024", "Paricahua-Peralta, J. N., Estrada-Araoz, E. G., Poma-Mollocondo, R. S., Velasquez-Giersch, L., Herrera-Osorio, A. J., Cruz-Visa, G. J., Guevara-Duarez, M. F., Mora-Estrada, O., &amp; Cruz-Laricano, E. O. (2024). Calidad de sueño, salud mental y actividad física en estudiantes universitarios de la Amazonía peruana. <i>Retos</i>, <i>61</i>, 59–68. https://doi.org/10.47197/retos.v61.109649"),
    ("Park", "2022", "Park, S. H., Petrunoff, N. A., Wang, N. X., van Dam, R. M., Sia, A., Tan, C. S., &amp; Müller-Riemenschneider, F. (2022). Daily park use, physical activity, and psychological stress: A study using smartphone-based ecological momentary assessment amongst a multi-ethnic Asian cohort. <i>Mental Health and Physical Activity</i>, <i>22</i>, 100440. https://doi.org/10.1016/j.mhpa.2022.100440"),
    ("Salamanca-Sanabria", "2025", "Salamanca-Sanabria, A., Fogel, A., Padmapriya, N., Meenushree, C., Rodriguez, A., &amp; Eriksson, J. G. (2025). Active components in digital health interventions for sleep among adolescents: A systematic review and meta-analysis of randomized controlled trials. <i>npj Digital Medicine</i>, <i>8</i>(1), Article 743. https://doi.org/10.1038/s41746-025-02152-6"),
    ("Santos", "2023", "Santos, M., Sirtoli, R., Rodrigues, R., López-Gil, J. F., Martínez-Vizcaíno, V., Molino Guidoni, C., &amp; García-Hermoso, A. (2023). Relationship between free-time physical activity and sleep quality in Brazilian university students. <i>Scientific Reports</i>, <i>13</i>(1), Article 6652. https://doi.org/10.1038/s41598-023-33851-3"),
    ("World Health Organization", "2020", "World Health Organization. (2020). <i>WHO guidelines on physical activity and sedentary behaviour</i>. World Health Organization. https://apps.who.int/iris/handle/10665/336656"),
    ("Zapata-López", "2024", "Zapata-López, J. S., Gutierrez-Arce, K., Bojórquez-Castro, L., &amp; Betancourt-Peña, J. (2024). Estrés académico y calidad del sueño en estudiantes universitarios en dos países de Latinoamérica. <i>Ansiedad y Estrés</i>, <i>30</i>(2), 94–101. https://doi.org/10.5093/anyes2024a12"),
    ("Zhou", "2026", "Zhou, J., Liu, Y., Yue, C., Wang, M., Chen, K., &amp; Rosales, K. P. (2026). The effect of sleep quality on academic performance: A systematic review and meta-analysis study. <i>Behavioral Sciences</i>, <i>16</i>(5), 634. https://doi.org/10.3390/bs16050634"),
]


RESUMEN_TEXT = (
    "El presente trabajo tuvo como objetivo diseñar, implementar y validar el sistema web mobile-first "
    "SaludUAGRM para el seguimiento preventivo de hábitos de salud en estudiantes de la Universidad Autónoma "
    "\"Gabriel René Moreno\" (U.A.G.R.M.), en articulación con la Dirección Universitaria de Bienestar Social y "
    "Salud (D.U.B.S.S.) durante la gestión 2026. Frente a la carencia de herramientas digitales livianas capaces de "
    "alertar oportunamente sobre privación de sueño, deshidratación, sedentarismo y sobrecarga de estrés académico, "
    "se aplicó una metodología de desarrollo tecnológico iterativo con validación cuantitativa transversal sobre una "
    "muestra piloto de quince estudiantes pertenecientes a nueve carreras universitarias. La plataforma fue construida "
    "como una aplicación web autocontenida con persistencia híbrida e incorpora el algoritmo determinístico "
    "evaluateHabits, que evalúa cuatro variables conductuales y activa alertas compuestas ante la concurrencia de "
    "sueño insuficiente y estrés elevado. Los resultados del piloto arrojaron un índice global promedio de bienestar de "
    "2,28 sobre 3,00 puntos (40,00% Bueno, 26,67% Cuidado y 33,33% Riesgo), validándose además la sensibilidad "
    "preventiva de la regla compuesta. La usabilidad medida mediante la Escala SUS alcanzó un promedio de 83,50 sobre "
    "100 puntos (desviación estándar de 5,89). Se concluye que SaludUAGRM posee rigor técnico, alta aceptación "
    "estudiantil y viabilidad operativa para su adopción institucional preventiva."
)

ABSTRACT_TEXT = (
    "This study aimed to design, implement, and validate SaludUAGRM, a mobile-first web system for preventive "
    "health habit tracking among students at the Universidad Autónoma \"Gabriel René Moreno\" (U.A.G.R.M.), in "
    "coordination with the University Directorate of Social Welfare and Health (D.U.B.S.S.) during the 2026 academic "
    "term. Addressing the lack of lightweight institutional digital tools capable of detecting sleep deprivation, "
    "inadequate hydration, physical inactivity, and elevated academic stress, an applied iterative software "
    "engineering methodology combined with a cross-sectional quantitative pilot evaluation across fifteen students "
    "from nine undergraduate programs was conducted. The platform was built as a self-contained web application "
    "with hybrid persistence and embeds the deterministic evaluateHabits algorithm, scoring four behavioral "
    "dimensions and triggering compound risk alerts whenever insufficient sleep and high stress co-occur. Pilot "
    "findings revealed a mean global wellness index of 2.28 out of 3.00 (40.00% Good, 26.67% Caution, and 33.33% "
    "Risk), confirming the preventive sensitivity of the compound rule. System usability assessed through the System "
    "Usability Scale (SUS) achieved a mean score of 83.50 out of 100 (standard deviation of 5.89). It is concluded "
    "that SaludUAGRM demonstrates technical rigor, strong student acceptance, and operational feasibility for "
    "preventive institutional adoption."
)


def build_html(pilot: list, sus: list, charts: dict, page_map: dict = None) -> str:
    if page_map is None:
        page_map = {}

    def pg(key: str) -> str:
        return str(page_map.get(key, "00"))

    logo_b64 = img_to_b64(LOGO_PATH)
    e1 = img_to_b64(EVIDENCIAS_DIR / "01_auth_movil.png")
    e2 = img_to_b64(EVIDENCIAS_DIR / "02_inicio_demo_movil.png")
    e3 = img_to_b64(EVIDENCIAS_DIR / "03_registro_diario_movil.png")
    e4 = img_to_b64(EVIDENCIAS_DIR / "04_estadisticas_graficos_movil.png")
    e5 = img_to_b64(EVIDENCIAS_DIR / "05_guia_ficha_resumen_movil.png")

    pilot_rows_html = "\n".join(
        f"<tr><td>{r['id_registro']}</td><td>{r['registro_universitario']}</td><td>{html.escape(r['nombre_estudiante'])}</td>"
        f"<td>{html.escape(r['carrera'])}</td><td>{r['sueno_horas']}</td><td>{r['agua_litros']}</td>"
        f"<td>{r['ejercicio']}</td><td>{r['estres_nivel']}</td><td>{r['promedio_global']}</td>"
        f"<td><strong>{r['clasificacion_global']}</strong></td></tr>"
        for r in pilot
    )

    sus_rows_html = "\n".join(
        f"<tr><td>{r['id_participante']}</td><td>{r['registro_universitario']}</td><td>{html.escape(r['carrera'])}</td>"
        f"<td>{r['q1_frecuencia_uso']}</td><td>{r['q2_complejidad']}</td><td>{r['q3_facilidad_uso']}</td>"
        f"<td>{r['q4_necesidad_soporte']}</td><td>{r['q5_integracion_funciones']}</td><td>{r['q6_inconsistencia']}</td>"
        f"<td>{r['q7_aprendizaje_rapido']}</td><td>{r['q8_tedioso_uso']}</td><td>{r['q9_confianza_uso']}</td>"
        f"<td>{r['q10_requiere_aprender_mucho']}</td><td>{r['puntaje_bruto']}</td><td><strong>{r['puntaje_sus']}</strong></td>"
        f"<td>{html.escape(r['categoria_adjetivo'])}</td></tr>"
        for r in sus
    )

    refs_html = "\n".join(f"<p class='apa-ref'>{ref_html}</p>" for _, _, ref_html in REFERENCES)

    toc_items = [
        ("RESUMEN Y PALABRAS CLAVE", "sec-resumen", False),
        ("ABSTRACT Y KEY WORDS", "sec-abstract", False),
        ("1. INTRODUCCIÓN", "sec-1", False),
        ("1.1 Antecedentes del tema y estudios relacionados", "sec-1-1", True),
        ("1.2 Descripción de la problemática", "sec-1-2", True),
        ("1.3 Justificación, importancia y relevancia del estudio", "sec-1-3", True),
        ("1.4 Objetivo general, objetivos específicos y propósito", "sec-1-4", True),
        ("1.5 Estrategia metodológica y organización del documento", "sec-1-5", True),
        ("2. MARCO TEÓRICO", "sec-2", False),
        ("2.1 Salud digital preventiva y bienestar estudiantil universitario", "sec-2-1", True),
        ("2.2 Sueño nocturno, arquitectura circadiana y rendimiento académico", "sec-2-2", True),
        ("2.3 Hidratación fisiológica, clima regional y desempeño cognitivo", "sec-2-3", True),
        ("2.4 Actividad física preventiva en jóvenes adultos", "sec-2-4", True),
        ("2.5 Estrés académico percibido y sinergia con privación de sueño", "sec-2-5", True),
        ("2.6 Diseño web mobile-first y Escala de Usabilidad del Sistema (SUS)", "sec-2-6", True),
        ("3. MARCO METODOLÓGICO", "sec-3", False),
        ("3.1 Enfoque, tipo y diseño de investigación", "sec-3-1", True),
        ("3.2 Población y muestra piloto multifacultativa", "sec-3-2", True),
        ("3.3 Técnicas, instrumentos y algoritmo determinístico evaluateHabits", "sec-3-3", True),
        ("3.4 Procedimientos aplicados, cronograma 2026 y arquitectura técnica", "sec-3-4", True),
        ("3.5 Métodos de análisis de datos y aseguramiento de calidad (QA)", "sec-3-5", True),
        ("4. RESULTADOS OBTENIDOS Y ANÁLISIS", "sec-4", False),
        ("4.1 Distribución global y perfil dimensional de la muestra piloto", "sec-4-1", True),
        ("4.2 Análisis de la regla compuesta (caso PIL-004) y contraste teórico", "sec-4-2", True),
        ("4.3 Resultados de usabilidad mediante Escala SUS (n = 15)", "sec-4-3", True),
        ("4.4 Resultados de verificación automatizada móvil e interoperabilidad", "sec-4-4", True),
        ("5. CONCLUSIONES Y RECOMENDACIONES", "sec-5", False),
        ("5.1 Conclusiones", "sec-5-1", True),
        ("5.2 Recomendaciones", "sec-5-2", True),
        ("6. PROPUESTAS", "sec-6", False),
        ("6.1 Protocolo Institucional de Tamizaje y Derivación SaludUAGRM–D.U.B.S.S.", "sec-6-1", True),
        ("REFERENCIAS BIBLIOGRÁFICAS", "sec-refs", False),
        ("ANEXO 1: Matriz completa de registros piloto (n = 15)", "anexo-1", False),
        ("ANEXO 2: Matriz completa de evaluación de usabilidad SUS (n = 15)", "anexo-2", False),
        ("ANEXO 3: Instrumento SUS, diccionario de datos y verificación QA", "anexo-3", False),
        ("ANEXO 4: Evidencias visuales de interfaz móvil (390 × 844 px)", "anexo-4", False),
    ]

    toc_rows = "\n".join(
        f"<tr class=\"{'toc-sub' if sub else 'toc-main'}\"><td>{html.escape(label)}</td><td class='toc-pg'>{pg(key)}</td></tr>"
        for label, key, sub in toc_items
    )

    table_items = [
        ("Tabla 1. Distribución muestral de participantes piloto por unidad facultativa (n = 15)", "tbl-1"),
        ("Tabla 2. Ponderación determinística de variables del algoritmo evaluateHabits", "tbl-2"),
        ("Tabla 3. Cronograma de ejecución mensual y entregables verificados (Mayo–Noviembre 2026)", "tbl-3"),
        ("Tabla 4. Arquitectura de cuatro capas y persistencia híbrida de SaludUAGRM", "tbl-4"),
        ("Tabla 5. Indicadores descriptivos de hábitos conductuales en muestra piloto (n = 15)", "tbl-5"),
        ("Tabla 6. Desglose evaluativo del caso de riesgo compuesto PIL-004", "tbl-6"),
        ("Tabla 7. Estadísticos globales de usabilidad SUS y clasificación adjetiva (n = 15)", "tbl-7"),
        ("Tabla 8. Flujo operativo propuesto de derivación preventiva SaludUAGRM–D.U.B.S.S.", "tbl-8"),
        ("Tabla 9. Matriz completa de registros piloto en estudiantes de la U.A.G.R.M. (n = 15)", "tbl-9"),
        ("Tabla 10. Matriz completa de respuestas a los diez ítems de la Escala SUS (n = 15)", "tbl-10"),
    ]
    tables_idx_rows = "\n".join(
        f"<tr><td>{html.escape(lbl)}</td><td class='toc-pg'>{pg(key)}</td></tr>"
        for lbl, key in table_items
    )

    fig_items = [
        ("Figura 1. Distribución porcentual y absoluta de la clasificación global de bienestar (n = 15)", "fig-1"),
        ("Figura 2. Desempeño promedio por dimensión conductual frente a los umbrales de riesgo", "fig-2"),
        ("Figura 3. Puntaje individual de usabilidad SUS por participante (n = 15)", "fig-3"),
        ("Figura 4. Perfil promedio por ítem del cuestionario SUS: enunciados positivos y negativos", "fig-4"),
        ("Figura 5. Capturas automatizadas en vista móvil (390 × 844 px): Autenticación, Inicio y Registro", "fig-5"),
        ("Figura 6. Capturas automatizadas en vista móvil (390 × 844 px): Estadísticas Chart.js y Ficha Resumen", "fig-6"),
    ]
    figs_idx_rows = "\n".join(
        f"<tr><td>{html.escape(lbl)}</td><td class='toc-pg'>{pg(key)}</td></tr>"
        for lbl, key in fig_items
    )

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <title>Informe Final DICIT-UAGRM 2026 — SaludUAGRM</title>
  <style>
    @page {{
      size: letter;
      margin: 2.5cm 2.5cm 2.5cm 2.5cm;
    }}
    * {{
      box-sizing: border-box;
    }}
    html, body {{
      margin: 0;
      padding: 0;
      font-family: Arial, Helvetica, sans-serif;
      font-size: 12pt;
      line-height: 1.5;
      color: #111827;
      text-align: left;
    }}
    /* Portada */
    .portada {{
      text-align: center;
      page-break-after: always;
      break-after: page;
      padding-top: 0.2cm;
    }}
    .portada p {{
      text-indent: 0;
      text-align: center;
      margin: 0 0 6pt 0;
    }}
    .p-uni {{
      font-size: 15pt;
      font-weight: bold;
      color: #0F294A;
      text-transform: uppercase;
    }}
    .p-dicit {{
      font-size: 11.5pt;
      font-weight: bold;
      color: #C8102E;
      text-transform: uppercase;
    }}
    .p-unidad {{
      font-size: 11pt;
      font-weight: bold;
      color: #1E293B;
    }}
    .p-logo {{
      margin: 14pt auto 14pt auto;
      height: 2.1cm;
      width: auto;
      display: block;
    }}
    .p-conv {{
      font-size: 10.5pt;
      font-weight: bold;
      letter-spacing: 0.5pt;
      color: #334155;
      margin-top: 10pt;
      text-transform: uppercase;
    }}
    .p-titulo-box {{
      border-top: 2px solid #0F294A;
      border-bottom: 2px solid #C8102E;
      padding: 14pt 10pt;
      margin: 14pt 0 18pt 0;
      background-color: #F8FAFC;
    }}
    .p-titulo {{
      font-size: 14.5pt;
      font-weight: bold;
      color: #0F294A;
      line-height: 1.35;
      margin: 0;
    }}
    .portada-meta {{
      width: 92%;
      margin: 16pt auto 24pt auto;
      border-collapse: collapse;
      font-size: 11pt;
      line-height: 1.35;
      text-align: left;
    }}
    .portada-meta td {{
      padding: 6pt 8pt;
      border-bottom: 0.6pt solid #CBD5E1;
      vertical-align: top;
      text-align: left;
    }}
    .portada-meta td.lbl {{
      width: 36%;
      font-weight: bold;
      color: #0F294A;
    }}
    .p-fecha {{
      margin-top: 28pt;
      font-size: 12pt;
      font-weight: bold;
      color: #0F294A;
    }}

    /* Secciones e índices */
    .page-break {{
      page-break-before: always;
      break-before: page;
    }}
    h1.sec-title {{
      font-size: 14pt;
      font-weight: bold;
      color: #0F294A;
      text-align: left;
      margin: 0 0 10pt 0;
      padding-bottom: 4pt;
      border-bottom: 1.5pt solid #0F294A;
      text-transform: uppercase;
      page-break-after: avoid;
      break-after: avoid;
    }}
    h2.sub-title {{
      font-size: 12pt;
      font-weight: bold;
      color: #0F294A;
      text-align: left;
      margin: 14pt 0 6pt 0;
      page-break-after: avoid;
      break-after: avoid;
    }}
    h3.sub2-title {{
      font-size: 12pt;
      font-weight: bold;
      font-style: italic;
      color: #1E293B;
      text-align: left;
      margin: 10pt 0 4pt 0;
      page-break-after: avoid;
      break-after: avoid;
    }}

    /* Regla estricta DICIT: Arial 12pt, interlineado 1.5, sangría 1.27cm, bandera izquierda */
    p.body-p {{
      font-size: 12pt;
      line-height: 1.5;
      text-indent: 1.27cm;
      text-align: left;
      margin: 0 0 8pt 0;
    }}
    p.no-indent {{
      font-size: 12pt;
      line-height: 1.5;
      text-indent: 0;
      text-align: left;
      margin: 0 0 8pt 0;
    }}
    p.keywords-p {{
      font-size: 12pt;
      line-height: 1.5;
      text-indent: 0;
      text-align: left;
      margin: 8pt 0 12pt 0;
    }}
    ul.body-list, ol.body-list {{
      font-size: 12pt;
      line-height: 1.5;
      text-align: left;
      margin: 4pt 0 10pt 0;
      padding-left: 1.27cm;
    }}
    ul.body-list li, ol.body-list li {{
      margin-bottom: 4pt;
    }}

    /* Índices */
    table.toc-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 9.5pt;
      line-height: 1.18;
      margin-bottom: 10pt;
    }}
    table.toc-table td {{
      padding: 2.2pt 4pt;
      border-bottom: 0.5pt dotted #CBD5E1;
      text-align: left;
      vertical-align: top;
    }}
    table.toc-table tr.toc-main td:first-child {{
      font-weight: bold;
      color: #0F294A;
    }}
    table.toc-table tr.toc-sub td:first-child {{
      padding-left: 14pt;
    }}
    table.toc-table td.toc-pg {{
      width: 36pt;
      text-align: right;
      font-weight: bold;
      color: #0F294A;
      white-space: nowrap;
    }}

    /* Tablas internas (10 pt e interlineado sencillo según DICIT) */
    .table-caption {{
      font-size: 10pt;
      line-height: 1.25;
      text-align: left;
      margin: 10pt 0 4pt 0;
      page-break-inside: avoid;
      break-inside: avoid;
      page-break-after: avoid;
      break-after: avoid;
    }}
    .table-caption strong {{
      display: block;
      color: #0F294A;
    }}
    table.data-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 10pt;
      line-height: 1.15;
      margin: 0 0 4pt 0;
    }}
    table.data-table th {{
      border-top: 1.5pt solid #0F294A;
      border-bottom: 1pt solid #0F294A;
      background-color: #F4F7FB;
      color: #0F294A;
      font-weight: bold;
      padding: 5pt 5pt;
      text-align: left;
    }}
    table.data-table td {{
      border-bottom: 0.5pt solid #E2E8F0;
      padding: 4.5pt 5pt;
      text-align: left;
      vertical-align: top;
    }}
    table.data-table tbody tr:last-child td {{
      border-bottom: 1.5pt solid #0F294A;
    }}
    table.dense-table {{
      font-size: 8.5pt;
      line-height: 1.12;
    }}
    table.dense-table th, table.dense-table td {{
      padding: 3.5pt 3pt;
    }}
    .source-note {{
      font-size: 10pt;
      line-height: 1.15;
      color: #334155;
      text-align: left;
      text-indent: 0;
      margin: 3pt 0 12pt 0;
    }}

    /* Figuras */
    figure.apa-fig {{
      margin: 10pt 0 12pt 0;
      text-align: left;
      page-break-inside: avoid;
      break-inside: avoid;
    }}
    figure.apa-fig img {{
      max-width: 100%;
      max-height: 3.0in;
      display: block;
      margin: 4pt auto;
      border: 0.5pt solid #CBD5E1;
      padding: 3pt;
      background: #FFFFFF;
    }}
    .fig-caption {{
      font-size: 10pt;
      line-height: 1.25;
      margin-bottom: 4pt;
      color: #111827;
    }}

    /* Bloques de código técnico */
    pre.code-box {{
      font-family: "Consolas", "Courier New", monospace;
      font-size: 9pt;
      line-height: 1.25;
      background: #F8FAFC;
      border: 0.6pt solid #CBD5E1;
      border-left: 3pt solid #0F294A;
      padding: 8pt 10pt;
      margin: 6pt 0 10pt 0;
      white-space: pre-wrap;
      text-align: left;
    }}
    code {{
      font-family: "Consolas", "Courier New", monospace;
      font-size: 10.5pt;
      background: #F1F5F9;
      padding: 0.5pt 3pt;
    }}

    /* Referencias APA 7 */
    p.apa-ref {{
      font-size: 12pt;
      line-height: 1.5;
      padding-left: 1.27cm;
      text-indent: -1.27cm;
      text-align: left;
      margin: 0 0 8pt 0;
    }}

    /* Nota ética */
    .ethics-note {{
      margin-top: 14pt;
      padding: 10pt 12pt;
      border: 1pt solid #0F294A;
      background: #F4F7FB;
      font-size: 10pt;
      line-height: 1.35;
      text-align: left;
    }}

    /* Galería de capturas en Anexo 4 */
    .shot-grid-3 {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 10pt;
      margin: 8pt 0 10pt 0;
    }}
    .shot-grid-2 {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 14pt;
      margin: 8pt 0 10pt 0;
      padding: 0 0.8cm;
    }}
    .shot-item {{
      border: 0.6pt solid #CBD5E1;
      background: #F8FAFC;
      padding: 6pt;
      text-align: center;
    }}
    .shot-item img {{
      width: 100%;
      max-height: 3.6in;
      object-fit: contain;
      background: #FFFFFF;
      border: 0.5pt solid #CBD5E1;
    }}
    .shot-item p {{
      font-size: 9pt;
      line-height: 1.2;
      margin: 5pt 0 0 0;
      text-align: left;
      text-indent: 0;
    }}
  </style>
</head>
<body>

  <!-- =================================================================== -->
  <!-- PORTADA OFICIAL DICIT - UAGRM 2026                                  -->
  <!-- =================================================================== -->
  <section class="portada">
    <p class="p-uni">UNIVERSIDAD AUTÓNOMA "GABRIEL RENÉ MORENO"</p>
    <p class="p-dicit">DIRECCIÓN DE INVESTIGACIÓN, CIENCIA, INNOVACIÓN Y TECNOLOGÍA - DICIT</p>
    <p class="p-unidad">Unidad de Cooperación Institucional: Dirección Universitaria de Bienestar Social y Salud (D.U.B.S.S.)</p>
    <p class="p-unidad">Ámbito Académico: Facultad de Ingeniería en Ciencias de la Computación y Telecomunicaciones / Ciencias de la Salud (Articulación Multifacultativa)</p>

    <img class="p-logo" src="{logo_b64}" alt="Logotipo oficial U.A.G.R.M." />

    <p class="p-conv">INFORME FINAL DE TRABAJO DE INVESTIGACIÓN — GESTIÓN 2026</p>

    <div class="p-titulo-box">
      <p class="p-titulo">SaludUAGRM: Sistema Web Mobile-First de Seguimiento Preventivo de Hábitos de Salud Estudiantil para la Dirección Universitaria de Bienestar Social y Salud (D.U.B.S.S.)</p>
    </div>

    <table class="portada-meta">
      <tbody>
        <tr><td class="lbl">Categoría de Postulación:</td><td>Desarrollo Tecnológico e Innovación Universitaria (Convocatoria D.I.C.I.T. 2026)</td></tr>
        <tr><td class="lbl">Área de Conocimiento:</td><td>Área de Tecnología y Área de Ciencias de la Salud (Salud Digital Preventiva)</td></tr>
        <tr><td class="lbl">Autora (Orden alfabético):</td><td>Somoza, Ariane</td></tr>
        <tr><td class="lbl">Supervisión / Guía Institucional:</td><td>Supervisión Técnica D.U.B.S.S. — U.A.G.R.M. (Campus Central, Módulo 292)</td></tr>
        <tr><td class="lbl">Muestra de Validación Piloto:</td><td>15 estudiantes regulares de 9 carreras y 8 facultades de la U.A.G.R.M.</td></tr>
        <tr><td class="lbl">Repositorio y Despliegue:</td><td>https://github.com/Kenyi001/salud-uagrm-dubss-2026</td></tr>
      </tbody>
    </table>

    <p class="p-fecha">Santa Cruz de la Sierra, noviembre de 2026</p>
  </section>

  <!-- =================================================================== -->
  <!-- ÍNDICES DINÁMICOS                                                   -->
  <!-- =================================================================== -->
  <section class="indices">
    <h1 class="sec-title">ÍNDICE DE CONTENIDO</h1>
    <table class="toc-table">
      <tbody>{toc_rows}</tbody>
    </table>

    <h1 class="sec-title page-break">ÍNDICE DE CUADROS Y TABLAS</h1>
    <table class="toc-table">
      <tbody>{tables_idx_rows}</tbody>
    </table>

    <h1 class="sec-title" style="margin-top: 18pt;">ÍNDICE DE FIGURAS E ILUSTRACIONES</h1>
    <table class="toc-table">
      <tbody>{figs_idx_rows}</tbody>
    </table>
  </section>

  <!-- =================================================================== -->
  <!-- CUERPO DEL TEXTO                                                    -->
  <!-- =================================================================== -->

  <!-- RESUMEN Y PALABRAS CLAVE -->
  <section id="sec-resumen" class="page-break">
    <h1 class="sec-title">RESUMEN Y PALABRAS CLAVE</h1>
    <p class="body-p" id="resumen-paragraph">{RESUMEN_TEXT}</p>
    <p class="keywords-p"><strong>Palabras clave:</strong> bienestar estudiantil, hábitos de salud, salud digital preventiva, Escala SUS, U.A.G.R.M.</p>

    <h1 id="sec-abstract" class="sec-title" style="margin-top: 22pt;">ABSTRACT Y KEY WORDS</h1>
    <p class="body-p" id="abstract-paragraph">{ABSTRACT_TEXT}</p>
    <p class="keywords-p"><strong>Key words:</strong> student wellness, health habits, preventive digital health, System Usability Scale, U.A.G.R.M.</p>
  </section>

  <!-- 1. INTRODUCCIÓN -->
  <section id="sec-1" class="page-break">
    <h1 class="sec-title">1. INTRODUCCIÓN</h1>

    <h2 id="sec-1-1" class="sub-title">1.1 Antecedentes del tema y estudios relacionados</h2>
    <p class="body-p">La etapa universitaria conlleva transformaciones profundas en los horarios de descanso, alimentación, movilidad y exigencia cognitiva de los jóvenes adultos. Diversas investigaciones internacionales y latinoamericanas han documentado que la transición hacia la educación superior incrementa la prevalencia de privación crónica de sueño, sedentarismo y estrés académico sostenido, afectando de forma directa el rendimiento estudiantil y la salud mental (Gardani et al., 2022; Zhou et al., 2026).</p>
    <p class="body-p">En el contexto sudamericano, estudios recientes desarrollados en cohortes universitarias de Brasil, Perú, Colombia y México confirman una estrecha interrelación entre calidad de sueño, práctica de actividad física y niveles elevados de estrés durante periodos evaluativos (Muñoz-Donoso et al., 2023; Paricahua-Peralta et al., 2024; Santos et al., 2023; Zapata-López et al., 2024). De manera particular, el estudio transcultural realizado directamente con estudiantes de la Universidad Autónoma "Gabriel René Moreno" (U.A.G.R.M.) en Santa Cruz de la Sierra por Doolin et al. (2018) evidenció que el estudiantado boliviano reporta niveles significativamente elevados de estrés percibido, lo que exige estrategias preventivas contextualizadas a la realidad regional.</p>
    <p class="body-p">Paralelamente, la consolidación de intervenciones digitales en salud universitaria (<em>mHealth</em> y aplicaciones web responsivas) ha demostrado eficacia para promover la actividad física, mejorar los hábitos de descanso y fortalecer la alfabetización en hidratación cuando se diseñan con baja fricción de uso y retroalimentación inmediata (Bi et al., 2024; De la Hoz et al., 2023; Lu et al., 2025; Salamanca-Sanabria et al., 2025).</p>

    <h2 id="sec-1-2" class="sub-title">1.2 Descripción de la problemática</h2>
    <p class="body-p">Dentro de la U.A.G.R.M., la Dirección Universitaria de Bienestar Social y Salud (D.U.B.S.S.), situada en el Módulo 292 del Campus Central, brinda servicios médicos, orientación psicológica, comedores y becas socioeconómicas. No obstante, la dinámica asistencial continúa siendo predominantemente reactiva: los estudiantes suelen acudir a consulta cuando ya manifiestan fatiga crónica, cefaleas tensionales, deshidratación sintomática o cuadros agudos de ansiedad ante exámenes parciales.</p>
    <p class="body-p">Esta situación obedece en gran medida a la inexistencia de una plataforma web institucional ligera que permita al estudiante registrar en menos de un minuto sus hábitos cotidianos —horas de sueño, ingesta diaria de agua, ejercicio físico y estrés percibido—, visualizar su evolución longitudinal y recibir alertas preventivas objetivas antes de alcanzar niveles críticos.</p>

    <h2 id="sec-1-3" class="sub-title">1.3 Justificación, importancia y relevancia del estudio</h2>
    <p class="body-p">El proyecto se justifica en tres dimensiones complementarias. Desde la perspectiva sanitaria y social, fomenta el autocuidado preventivo y ofrece un canal temprano de sensibilización alineado con los servicios presenciales de la D.U.B.S.S. Desde el punto de vista metodológico, reemplaza evaluaciones subjetivas dispersas por un algoritmo determinístico auditable (<code>evaluateHabits</code>), cuyos umbrales se sustentan en recomendaciones internacionales vigentes (Bull et al., 2020; Hirshkowitz et al., 2015; Jéquier &amp; Constant, 2010).</p>
    <p class="body-p">Desde el enfoque tecnológico, la adopción de una aplicación web <em>mobile-first</em> autocontenida elimina barreras de instalación en tiendas móviles, funciona en teléfonos de gama media o baja y admite despliegue abierto y gratuito mediante GitHub Pages, garantizando además la portabilidad clínica mediante archivos CSV (UTF-8 con BOM) y JSON.</p>

    <h2 id="sec-1-4" class="sub-title">1.4 Objetivo general, objetivos específicos y propósito</h2>
    <p class="body-p">El objetivo general de la investigación consiste en diseñar, implementar y validar mediante prueba piloto y evaluación de usabilidad el sistema web <em>mobile-first</em> <strong>SaludUAGRM</strong> para el seguimiento diario y la clasificación preventiva de hábitos de sueño, hidratación, ejercicio físico y estrés percibido en estudiantes de la U.A.G.R.M., con el propósito de dotar a la D.U.B.S.S. de una herramienta digital reproducible de tamizaje temprano durante la gestión 2026.</p>
    <p class="body-p">Los objetivos específicos establecidos fueron: (a) desarrollar una interfaz web responsiva <em>mobile-first</em> con identidad visual institucional U.A.G.R.M. y cuatro vistas navegables; (b) formalizar e implementar el motor determinístico <code>evaluateHabits</code> con regla de alerta compuesta sueño–estrés; (c) integrar autenticación por Registro Universitario, modo demostración inmediato, gráficos evolutivos y exportación abierta CSV/JSON; y (d) validar la integridad técnica y usabilidad percibida sobre una muestra piloto de 15 estudiantes utilizando la Escala SUS.</p>

    <h2 id="sec-1-5" class="sub-title">1.5 Estrategia metodológica y organización del documento</h2>
    <p class="body-p">La investigación adoptó un diseño tecnológico aplicado complementado con un estudio cuantitativo descriptivo transversal sobre <code>n = 15</code> estudiantes de nueve carreras, empleando pruebas automatizadas en navegador móvil y estadística descriptiva para el análisis de resultados. El documento se organiza en seis capítulos principales: Introducción, Marco Teórico, Marco Metodológico, Resultados Obtenidos y Análisis, Conclusiones y Recomendaciones, y Propuestas, seguidos por las Referencias Bibliográficas en formato APA (séptima edición) y los Anexos 1 al 4.</p>
  </section>

  <!-- 2. MARCO TEÓRICO -->
  <section id="sec-2" class="page-break">
    <h1 class="sec-title">2. MARCO TEÓRICO</h1>

    <h2 id="sec-2-1" class="sub-title">2.1 Salud digital preventiva y bienestar estudiantil universitario</h2>
    <p class="body-p">El bienestar estudiantil en la educación superior comprende un equilibrio dinámico entre dimensiones físicas, psicológicas y conductuales que condicionan la permanencia y el rendimiento académico. En los últimos años, la salud digital universitaria ha priorizado intervenciones ligeras basadas en evaluación ecológica momentánea (<em>Ecological Momentary Assessment</em>, EMA) a través de teléfonos inteligentes, demostrando capacidad para capturar variaciones diarias de actividad física y estrés psicológico con mínima carga para el participante (Park et al., 2022).</p>
    <p class="body-p">De acuerdo con los metaanálisis recientes sobre intervenciones digitales dirigidas a universitarios, la combinación de autorregistro cotidiano, retroalimentación visual inmediata y reglas comprensibles mejora la adherencia a conductas saludables frente a campañas informativas estáticas (Bi et al., 2024; Lu et al., 2025). En este sentido, la arquitectura de SaludUAGRM traslada el enfoque de seguimiento conductual hacia una aplicación web accesible directamente desde cualquier navegador móvil.</p>

    <h2 id="sec-2-2" class="sub-title">2.2 Sueño nocturno, arquitectura circadiana y rendimiento académico</h2>
    <p class="body-p">El sueño constituye un proceso neurofisiológico esencial para la consolidación de la memoria declarativa, la depuración metabólica cerebral y la regulación emocional. El consenso científico de la <em>National Sleep Foundation</em> formulado por Hirshkowitz et al. (2015) determinó que tanto adultos jóvenes (18–25 años) como adultos (26–64 años) requieren entre <strong>7 y 9 horas</strong> diarias de descanso nocturno, clasificando duraciones inferiores a 6 horas como inadecuadas para el mantenimiento cognitivo.</p>
    <p class="body-p">Estudios contemporáneos corroboran la magnitud de este determinante en la educación superior. En un metaanálisis que integró 59 investigaciones y más de 163 000 estudiantes, Zhou et al. (2026) confirmaron una correlación positiva estadísticamente significativa entre calidad del sueño y rendimiento académico, modulada por el desfase circadiano (<em>social jetlag</em>) y las demandas disciplinares. De forma concordante, Gardani et al. (2022) evidenciaron en su revisión sistemática que la mala calidad del sueño y los síntomas de insomnio afectan mayoritariamente a estudiantes universitarios expuestos a alta carga estresora, mientras que Gao et al. (2023) identificaron que la actividad física actúa como mediadora positiva entre creencias de salud y calidad del descanso.</p>
    <p class="body-p">Con base en este diálogo científico, SaludUAGRM adopta umbrales determinísticos claros para el sueño nocturno: <code>≥ 7,0 horas</code> corresponde a estado <em>Bueno</em> (3 puntos), <code>6,0 a &lt; 7,0 horas</code> a <em>Cuidado</em> (2 puntos) y <code>&lt; 6,0 horas</code> a <em>Riesgo</em> (1 punto).</p>

    <h2 id="sec-2-3" class="sub-title">2.3 Hidratación fisiológica, clima regional y desempeño cognitivo</h2>
    <p class="body-p">El agua desempeña funciones estructurales y termorreguladoras críticas sin contar con depósitos corporales de reserva prolongada (Jéquier &amp; Constant, 2010). La evidencia experimental y de cohortes demuestra que estados incluso leves de hipohidratación deterioran la velocidad psicomotora, la memoria de trabajo y el estado de ánimo en jóvenes adultos y estudiantes (Dube et al., 2022; Nishi et al., 2023). En su estudio prospectivo de dos años, Nishi et al. (2023) observaron que patrones insuficientes de ingesta hídrica se asocian con descensos medibles en pruebas de desempeño cognitivo global.</p>
    <p class="body-p">En el ámbito universitario, De la Hoz et al. (2023) constataron un déficit generalizado de conocimientos y prácticas adecuadas de hidratación en estudiantes de grado, demostrando que las intervenciones tecnológicas educativas elevan significativamente la alfabetización en salud hídrica. En el clima subtropical cálido de Santa Cruz de la Sierra, las pérdidas insensibles de líquido durante traslados en el Campus Central acentúan la necesidad de monitorear este hábito. SaludUAGRM parametriza el consumo diario de agua pura en <code>≥ 2,0 L</code> (<em>Bueno</em>, 3 pts), <code>1,0 a &lt; 2,0 L</code> (<em>Cuidado</em>, 2 pts) y <code>&lt; 1,0 L</code> (<em>Riesgo</em>, 1 pt).</p>

    <h2 id="sec-2-4" class="sub-title">2.4 Actividad física preventiva en jóvenes adultos</h2>
    <p class="body-p">Las directrices globales publicadas por la Organización Mundial de la Salud (World Health Organization, 2020) y sintetizadas por Bull et al. (2020) recomiendan acumular entre 150 y 300 minutos semanales de actividad física aeróbica moderada para reducir el riesgo cardiometabólico y fortalecer la salud mental. En poblaciones universitarias latinoamericanas, el metaanálisis de Amú-Ruiz et al. (2024) y el estudio empírico de Santos et al. (2023) demuestran que el ejercicio físico en tiempo libre disminuye significativamente los síntomas de ansiedad, depresión y trastornos del sueño.</p>
    <p class="body-p">Durante semanas de exámenes finales, Muñoz-Donoso et al. (2023) observaron en estudiantes del área de la salud una caída acentuada de la actividad física acompañada de repuntes en el estrés académico percibido. Asimismo, Chust-Hernández y López-González (2023) destacaron la eficacia de las intervenciones no farmacológicas basadas en ejercicio físico para amortiguar el estrés universitario. Para favorecer la constancia cotidiana sin penalizaciones excesivas en días de reposo, SaludUAGRM evalúa el ejercicio de al menos 30 minutos mediante indicador binario positivo: <code>Sí</code> aporta 3 puntos (<em>Bueno</em>) y <code>No</code> aporta 2 puntos (<em>Cuidado</em>).</p>

    <h2 id="sec-2-5" class="sub-title">2.5 Estrés académico percibido y sinergia con privación de sueño</h2>
    <p class="body-p">El estrés percibido fue conceptualizado clásicamente por Cohen et al. (1983) como la valoración subjetiva de las demandas externas en relación con la capacidad percibida de afrontamiento. En contextos universitarios hispanoamericanos, investigaciones recientes confirman que niveles moderados y altos de estrés académico coexisten con alteraciones severas del sueño en porcentajes superiores al 60% de las muestras estudiadas (Paricahua-Peralta et al., 2024; Zapata-López et al., 2024).</p>
    <p class="body-p">Específicamente en Santa Cruz de la Sierra, Doolin et al. (2018) aplicaron escalas estandarizadas de estrés percibido y calidad de sueño en estudiantes de la U.A.G.R.M., resaltando la necesidad de vigilar la interacción entre sobrecarga psicosocial y descanso. Cuando un estrés percibido alto (niveles <code>4</code> o <code>5</code> en escala 1–5) coincide con privación de sueño (<code>&lt; 6,0 h</code>), se activa una sinergia neuroendocrina adversa. Por ello, SaludUAGRM incorpora una regla compuesta de seguridad que clasifica automáticamente al estudiante en <strong>Riesgo</strong> si ambas variables se ubican simultáneamente en nivel 1 punto.</p>

    <h2 id="sec-2-6" class="sub-title">2.6 Diseño web <em>mobile-first</em> y Escala de Usabilidad del Sistema (SUS)</h2>
    <p class="body-p">La efectividad de una herramienta de salud digital depende críticamente de su usabilidad percibida. Para cuantificar este atributo se emplea la <em>System Usability Scale</em> (SUS) de diez reactivos desarrollada por Brooke (1996), cuyas respuestas alternadas en escala Likert (1–5) se transforman en un puntaje normalizado entre 0 y 100. Bangor et al. (2009) establecieron la escala adjetiva de referencia que clasifica puntajes de <code>71,4 a 85,4</code> como <em>Excelente</em> y superiores a <code>85,5</code> como <em>Mejor imaginable</em>.</p>
    <p class="body-p">En el ámbito específico de aplicaciones digitales de salud, el metaanálisis de benchmarking realizado por Hyzy et al. (2022) analizó más de un decenio de evaluaciones SUS, confirmando un promedio referencial cercano a 68–76 puntos para aplicaciones sanitarias convencionales y destacando que puntajes superiores a 80 puntos reflejan excelencia de diseño centrada en el usuario. Adicionalmente, Salamanca-Sanabria et al. (2025) enfatizaron que el diseño participativo y las interfaces limpias maximizan la retención en usuarios jóvenes. La redacción y citación formal del presente informe siguen rigurosamente las convenciones de la séptima edición del manual editorial de la American Psychological Association (2020).</p>
  </section>

  <!-- 3. MARCO METODOLÓGICO -->
  <section id="sec-3" class="page-break">
    <h1 class="sec-title">3. MARCO METODOLÓGICO</h1>

    <h2 id="sec-3-1" class="sub-title">3.1 Enfoque, tipo y diseño de investigación</h2>
    <p class="body-p">El estudio se enmarca en un enfoque <strong>cuantitativo</strong> de tipo <strong>aplicado y tecnológico</strong>, estructurado bajo un diseño de desarrollo iterativo incremental en ingeniería de software web combinado con un diseño descriptivo observacional de corte transversal para la fase de validación piloto. Durante siete meses (mayo a noviembre de 2026) se construyó el artefacto tecnológico y, posteriormente, se evaluaron sus métricas de clasificación conductual, usabilidad percibida e integridad técnica automatizada.</p>

    <h2 id="sec-3-2" class="sub-title">3.2 Población y muestra piloto multifacultativa</h2>
    <p class="body-p">La población universo comprende al estudiantado regular matriculado en la Universidad Autónoma "Gabriel René Moreno" durante la gestión 2026. Mediante muestreo no probabilístico intencional por conveniencia, se conformó una muestra piloto de <strong><code>n = 15</code> estudiantes regulares</strong> pertenecientes a nueve carreras y ocho unidades facultativas (véase Tabla 1), abarcando desde el tercer hasta el octavo semestre para reflejar distintos perfiles de exigencia académica.</p>

    <p id="tbl-1" class="table-caption"><strong>Tabla 1</strong><i>Distribución muestral de participantes piloto por unidad facultativa de la U.A.G.R.M. (n = 15)</i></p>
    <table class="data-table">
      <thead><tr><th>Unidad Facultativa U.A.G.R.M.</th><th>Carreras Representadas</th><th>Semestres</th><th>n</th><th>%</th></tr></thead>
      <tbody>
        <tr><td>Facultad de Ciencias de la Computación y Telecomunicaciones (F.I.C.C.T.)</td><td>Ing. de Sistemas, Ing. Informática, Redes y Telecomunicaciones</td><td>5.º – 6.º</td><td>3</td><td>20,00%</td></tr>
        <tr><td>Facultad de Ciencias de la Salud Humana</td><td>Medicina Humana, Bioquímica y Farmacia, Enfermería</td><td>6.º – 7.º</td><td>3</td><td>20,00%</td></tr>
        <tr><td>Facultad de Ciencias Exactas y Tecnología (F.I.C.E.T.)</td><td>Ingeniería Civil, Ingeniería Industrial</td><td>4.º – 8.º</td><td>2</td><td>13,33%</td></tr>
        <tr><td>Facultad de Ciencias Económicas y Empresariales (F.C.E.E.)</td><td>Administración de Empresas, Economía</td><td>4.º – 6.º</td><td>2</td><td>13,33%</td></tr>
        <tr><td>Facultad de Humanidades</td><td>Psicología, Ciencias de la Comunicación</td><td>5.º – 7.º</td><td>2</td><td>13,33%</td></tr>
        <tr><td>Facultad de Contaduría Pública</td><td>Contaduría Pública</td><td>8.º</td><td>1</td><td>6,67%</td></tr>
        <tr><td>Facultad de Ciencias Jurídicas, Políticas y Sociales</td><td>Derecho</td><td>5.º</td><td>1</td><td>6,67%</td></tr>
        <tr><td>Facultad de Ciencias del Hábitat, Diseño y Arte</td><td>Arquitectura</td><td>3.º</td><td>1</td><td>6,67%</td></tr>
        <tr><td><strong>Total Muestra Piloto</strong></td><td><strong>9 carreras / 8 facultades</strong></td><td><strong>3.º – 8.º</strong></td><td><strong>15</strong></td><td><strong>100,00%</strong></td></tr>
      </tbody>
    </table>
    <p class="source-note">Fuente: Elaboración propia con base en los registros del piloto institucional (Anexo 1).</p>

    <h2 id="sec-3-3" class="sub-title">3.3 Técnicas, instrumentos y algoritmo determinístico <code>evaluateHabits</code></h2>
    <p class="body-p">Para la recolección de datos empíricos se emplearon dos instrumentos digitales estandarizados: (a) el formulario de autoseguimiento diario integrado en SaludUAGRM (consolidado en <code>data/respaldo_piloto_estudiantes_uagrm.csv</code>, véase Anexo 1), y (b) el cuestionario psicométrico SUS de 10 ítems en escala Likert de 1 a 5 (consolidado en <code>data/evaluacion_usabilidad_sus.csv</code>, véase Anexo 2 y Anexo 3).</p>
    <p class="body-p">El procesamiento de las cuatro variables conductuales se realiza mediante el algoritmo determinístico puro <code>evaluateHabits</code>, cuyos criterios de puntuación parcial en escala de 1 a 3 puntos se especifican en la Tabla 2.</p>

    <p id="tbl-2" class="table-caption"><strong>Tabla 2</strong><i>Ponderación determinística de variables del algoritmo evaluateHabits en SaludUAGRM</i></p>
    <table class="data-table">
      <thead><tr><th>Dimensión Conductual</th><th>Variable / Unidad</th><th>Riesgo (1 punto)</th><th>Cuidado (2 puntos)</th><th>Bueno (3 puntos)</th></tr></thead>
      <tbody>
        <tr><td>Sueño nocturno</td><td><code>sleepHours</code> (horas)</td><td><code>&lt; 6,0 h</code></td><td><code>6,0 a &lt; 7,0 h</code></td><td><code>&gt;= 7,0 h</code></td></tr>
        <tr><td>Consumo de agua</td><td><code>waterLiters</code> (litros)</td><td><code>&lt; 1,0 L</code></td><td><code>1,0 a &lt; 2,0 L</code></td><td><code>&gt;= 2,0 L</code></td></tr>
        <tr><td>Actividad física (&gt;= 30 min)</td><td><code>exercise</code> (Sí / No)</td><td>—</td><td><code>No</code></td><td><code>Sí</code></td></tr>
        <tr><td>Estrés percibido</td><td><code>stressLevel</code> (1–5)</td><td><code>4 a 5</code></td><td><code>3</code></td><td><code>1 a 2</code></td></tr>
      </tbody>
    </table>
    <p class="source-note">Fuente: Elaboración propia basada en Bull et al. (2020), Cohen et al. (1983), Hirshkowitz et al. (2015) y Jéquier &amp; Constant (2010).</p>

    <p class="body-p">A partir de las cuatro puntuaciones individuales, el sistema calcula el promedio aritmético global <code>P</code> en el rango <code>[1,00; 3,00]</code> redondeado a dos cifras decimales, aplicando estrictamente la siguiente regla jerárquica de clasificación:</p>
    <pre class="code-box">const average = Number(((sleep.points + water.points + exerciseEval.points + stress.points) / 4).toFixed(2));
const compoundRiskTriggered = (sleep.label === 'Riesgo' &amp;&amp; stress.label === 'Riesgo');

let classification;
if (average &lt; 1.85 || compoundRiskTriggered) {{
  classification = 'Riesgo';
}} else if (average &gt;= 2.55) {{
  classification = 'Bueno';
}} else {{
  classification = 'Cuidado';
}}</pre>

    <h2 id="sec-3-4" class="sub-title">3.4 Procedimientos aplicados, cronograma 2026 y arquitectura técnica</h2>
    <p class="body-p">El proyecto se desarrolló entre mayo y noviembre de 2026 en siete ciclos mensuales consecutivos (Tabla 3). La plataforma web se diseñó como una aplicación autocontenida en <code>index.html</code> utilizando Tailwind CSS con la paleta institucional U.A.G.R.M. (<code>#0F294A</code> azul marino, <code>#C8102E</code> rojo institucional, <code>#0D9488</code> verde salud preventiva y <code>#F4F7FB</code> fondo claro), tipografías <code>Sora</code> e <code>Inter</code>, iconos vectoriales <code>Lucide</code> y gráficos dinámicos mediante <code>Chart.js</code>.</p>

    <p id="tbl-3" class="table-caption"><strong>Tabla 3</strong><i>Cronograma de ejecución mensual y entregables verificados (Mayo–Noviembre 2026)</i></p>
    <table class="data-table">
      <thead><tr><th>Mes (2026)</th><th>Etapa Ejecutada</th><th>Actividades Principales</th><th>Entregable Verificado</th></tr></thead>
      <tbody>
        <tr><td>Mayo</td><td>Diagnóstico y Requisitos</td><td>Relevamiento en D.U.B.S.S.; definición de 4 variables y umbrales OMS/NSF.</td><td>Especificación funcional y matriz clínica inicial</td></tr>
        <tr><td>Junio</td><td>Diseño UI/UX Mobile-First</td><td>Diseño de 4 vistas, barra inferior táctil y flujo de autenticación/demo.</td><td>Prototipo responsivo con identidad U.A.G.R.M.</td></tr>
        <tr><td>Julio</td><td>Motor Algorítmico</td><td>Codificación de <code>evaluateHabits</code> y regla compuesta sueño–estrés.</td><td>Módulo lógico sin brechas numéricas</td></tr>
        <tr><td>Agosto</td><td>Persistencia y Gráficos</td><td>Integración Firebase Auth/Firestore + fallback local; gráficos <code>Chart.js</code>.</td><td>Tablero analítico y modo demo de 7 días</td></tr>
        <tr><td>Septiembre</td><td>Exportación e Informe</td><td>Descargas CSV (UTF-8 BOM), JSON y modal de Ficha Resumen copiable.</td><td>Módulos de portabilidad y respaldo abiertos</td></tr>
        <tr><td>Octubre</td><td>Pruebas QA Móviles</td><td>Automatización con Playwright a <code>390×844 px</code> y corrección visual de modales.</td><td>Build candidato con 0 errores de consola</td></tr>
        <tr><td>Noviembre</td><td>Piloto, SUS y Cierre</td><td>Validación piloto <code>n = 15</code>, encuesta SUS (<code>83,50/100</code>) e Informe Final.</td><td>Repositorio GitHub, GitHub Pages e Informe PDF</td></tr>
      </tbody>
    </table>
    <p class="source-note">Fuente: Registro de seguimiento técnico de gestión del proyecto (2026).</p>

    <p class="body-p">La arquitectura interna se organizó en cuatro capas desacopladas (Tabla 4), destacando su esquema de persistencia híbrida: cuando se configuran credenciales en <code>FIREBASE_CONFIG</code>, la aplicación opera contra Firebase Authentication y Cloud Firestore; en despliegues abiertos o demostrativos sin claves en la nube, conmuta de forma transparente hacia almacenamiento local (<code>localStorage</code>) y memoria RAM sin generar excepciones.</p>

    <p id="tbl-4" class="table-caption"><strong>Tabla 4</strong><i>Arquitectura de cuatro capas y persistencia híbrida implementada en SaludUAGRM</i></p>
    <table class="data-table">
      <thead><tr><th>Capa Arquitectónica</th><th>Módulos en <code>index.html</code></th><th>Función Operativa</th></tr></thead>
      <tbody>
        <tr><td>Presentación Mobile-First</td><td><code>#auth-screen</code>, <code>#app-shell</code>, 4 vistas, barra táctil móvil</td><td>Interacción responsiva móvil/escritorio, Acceso Demo y modal Ficha Resumen.</td></tr>
        <tr><td>Dominio Determinístico</td><td><code>evaluateHabits()</code>, <code>buildDemoLogs()</code></td><td>Evaluación instantánea de hábitos y generación de serie evolutiva de 7 días.</td></tr>
        <tr><td>Analítica y Exportación</td><td><code>renderCharts()</code>, <code>exportCSV()</code>, <code>exportJSON()</code></td><td>Gráficos lineales/dona en <code>Chart.js</code> y descarga CSV (UTF-8 BOM) / JSON.</td></tr>
        <tr><td>Persistencia Híbrida</td><td><code>initFirebaseIfConfigured()</code>, <code>persistState()</code></td><td>Firebase Auth + Cloud Firestore con respaldo resiliente en <code>localStorage</code>/RAM.</td></tr>
      </tbody>
    </table>
    <p class="source-note">Fuente: Documentación técnica del código fuente (<code>index.html</code>).</p>

    <h2 id="sec-3-5" class="sub-title">3.5 Métodos de análisis de datos y aseguramiento de calidad (QA)</h2>
    <p class="body-p">Los datos del piloto fueron auditados mediante cálculo estadístico descriptivo (frecuencias absolutas, porcentajes, medias y desviaciones estándar) ejecutado en Python y contrastado contra el motor JavaScript del navegador. El script automatizado <code>scripts/generar_evidencias.py</code> validó la integridad de los archivos CSV y JSON, levantó un servidor HTTP local y ejecutó pruebas end-to-end en Playwright sobre viewport móvil (<code>390×844 px</code>, Anexo 3 y Anexo 4).</p>
  </section>

  <!-- 4. RESULTADOS OBTENIDOS Y ANÁLISIS -->
  <section id="sec-4" class="page-break">
    <h1 class="sec-title">4. RESULTADOS OBTENIDOS Y ANÁLISIS</h1>

    <h2 id="sec-4-1" class="sub-title">4.1 Distribución global y perfil dimensional de la muestra piloto</h2>
    <p class="body-p">El procesamiento completo de los quince registros recolectados en el piloto institucional (Anexo 1) reveló un <strong>Índice Global de Bienestar promedio de 2,28 sobre 3,00 puntos</strong>, ubicando al conjunto muestral en la zona de atención preventiva <em>Cuidado</em>. Tal como ilustra la Figura 1, <strong>6 estudiantes (40,00%)</strong> alcanzaron el estado saludable <strong>Bueno</strong>, <strong>4 estudiantes (26,67%)</strong> se situaron en <strong>Cuidado</strong> y <strong>5 estudiantes (33,33%)</strong> fueron clasificados en estado de <strong>Riesgo</strong>.</p>

    <figure id="fig-1" class="apa-fig">
      <div class="fig-caption"><strong>Figura 1.</strong> <i>Distribución porcentual y absoluta de la clasificación global de bienestar en la muestra piloto U.A.G.R.M. (n = 15)</i></div>
      <img src="{charts['fig1']}" alt="Distribución clasificación global" />
      <p class="source-note">Nota: Elaboración propia a partir de <code>data/respaldo_piloto_estudiantes_uagrm.csv</code>.</p>
    </figure>

    <p class="body-p">Al desagregar los resultados por cada dimensión conductual (Tabla 5 y Figura 2), se observa que el promedio de sueño nocturno de la muestra fue de <strong>6,43 horas</strong>, por debajo del mínimo saludable de 7,0 horas recomendado por Hirshkowitz et al. (2015) y coherente con la alta prevalencia de alteraciones del sueño documentada en universitarios latinoamericanos por Gardani et al. (2022) y Zapata-López et al. (2024).</p>

    <p id="tbl-5" class="table-caption"><strong>Tabla 5</strong><i>Indicadores descriptivos de hábitos conductuales en muestra piloto (n = 15)</i></p>
    <table class="data-table">
      <thead><tr><th>Dimensión Evaluada</th><th>Valor Promedio</th><th>Puntaje Medio (1–3)</th><th>Distribución por Estado</th></tr></thead>
      <tbody>
        <tr><td>Sueño nocturno</td><td><code>6,43 h</code></td><td><code>2,13</code></td><td>6 Bueno (40,00%) · 5 Cuidado (33,33%) · 4 Riesgo (26,67%)</td></tr>
        <tr><td>Hidratación diaria</td><td><code>1,68 L</code></td><td><code>2,33</code></td><td>7 Bueno (46,67%) · 6 Cuidado (40,00%) · 2 Riesgo (13,33%)</td></tr>
        <tr><td>Actividad física (&gt;= 30 min)</td><td><code>53,33%</code> Sí</td><td><code>2,53</code></td><td>8 Bueno (53,33%) · 7 Cuidado (46,67%)</td></tr>
        <tr><td>Estrés percibido (1–5)</td><td><code>2,87 / 5</code></td><td><code>2,13</code></td><td>7 Bueno (46,67%) · 3 Cuidado (20,00%) · 5 Riesgo (33,33%)</td></tr>
        <tr><td><strong>Índice Global SaludUAGRM</strong></td><td>—</td><td><strong><code>2,28 / 3,00</code></strong></td><td><strong>6 Bueno · 4 Cuidado · 5 Riesgo</strong></td></tr>
      </tbody>
    </table>
    <p class="source-note">Fuente: Cálculos verificados sobre <code>data/respaldo_piloto_estudiantes_uagrm.csv</code>.</p>

    <p class="body-p">De forma análoga, el consumo medio de agua se situó en <strong>1,68 litros diarios</strong>, evidenciando que un 53,33% de los participantes aún no alcanza los 2,0 litros recomendados para preservar el rendimiento atencional en climas cálidos (Dube et al., 2022; Jéquier &amp; Constant, 2010; Nishi et al., 2023). Respecto a la actividad física, el 53,33% cumplió al menos 30 minutos diarios, lo cual coincide con las fluctuaciones de adherencia física observadas en época académica por Muñoz-Donoso et al. (2023) y Santos et al. (2023).</p>

    <figure id="fig-2" class="apa-fig">
      <div class="fig-caption"><strong>Figura 2.</strong> <i>Desempeño promedio por dimensión conductual frente a los umbrales de clasificación global (n = 15)</i></div>
      <img src="{charts['fig2']}" alt="Desempeño promedio por dimensión" />
      <p class="source-note">Nota: Las líneas verticales punteadas señalan el límite de Riesgo (&lt; 1,85) y el umbral Bueno (&gt;= 2,55).</p>
    </figure>

    <h2 id="sec-4-2" class="sub-title">4.2 Análisis de la regla compuesta (caso <code>PIL-004</code>) y contraste teórico</h2>
    <p class="body-p">El análisis individual de los cinco casos clasificados en <strong>Riesgo</strong> permitió verificar empíricamente el valor preventivo de la regla compuesta incorporada en <code>evaluateHabits</code>. En el registro <code>PIL-004</code> (estudiante de 8.º semestre de Ingeniería Civil, Tabla 6), la hidratación óptima (2,00 L) y la práctica de ejercicio físico elevaron la media aritmética a <code>2,00</code>, valor que habría producido una etiqueta benigna de <em>Cuidado</em> bajo un promedio simple.</p>

    <p id="tbl-6" class="table-caption"><strong>Tabla 6</strong><i>Desglose evaluativo del caso de riesgo compuesto PIL-004 (Ingeniería Civil)</i></p>
    <table class="data-table">
      <thead><tr><th>Dimensión</th><th>Registro Capturado</th><th>Estado Individual</th><th>Puntaje</th><th>Impacto en Clasificación</th></tr></thead>
      <tbody>
        <tr><td>Sueño nocturno</td><td><code>5,50 h</code></td><td><strong>Riesgo</strong></td><td><code>1</code></td><td>Activa condición 1 de regla compuesta</td></tr>
        <tr><td>Consumo de agua</td><td><code>2,00 L</code></td><td>Bueno</td><td><code>3</code></td><td>Eleva promedio numérico hacia 2,00</td></tr>
        <tr><td>Ejercicio físico</td><td><code>Sí</code></td><td>Bueno</td><td><code>3</code></td><td>Eleva promedio numérico hacia 2,00</td></tr>
        <tr><td>Estrés percibido</td><td><code>4 / 5</code></td><td><strong>Riesgo</strong></td><td><code>1</code></td><td>Activa condición 2 de regla compuesta</td></tr>
        <tr><td><strong>Resultado Global</strong></td><td>Promedio: <code>2,00</code></td><td><strong>Riesgo</strong></td><td>—</td><td><strong>Regla compuesta activada correctamente</strong></td></tr>
      </tbody>
    </table>
    <p class="source-note">Fuente: Registro <code>PIL-004</code> extraído de <code>data/respaldo_piloto_estudiantes_uagrm.csv</code>.</p>

    <p class="body-p">Sin embargo, al detectar simultáneamente déficit de sueño y estrés percibido alto, el algoritmo clasificó el registro como <strong>Riesgo</strong>. Este comportamiento concuerda plenamente con la evidencia neuroconductual que vincula la concurrencia de estrés académico y restricción de sueño con agotamiento agudo y deterioro cognitivo en estudiantes de la U.A.G.R.M. y la región (Doolin et al., 2018; Paricahua-Peralta et al., 2024; Zhou et al., 2026).</p>

    <h2 id="sec-4-3" class="sub-title">4.3 Resultados de usabilidad mediante Escala SUS (<code>n = 15</code>)</h2>
    <p class="body-p">La evaluación psicométrica de usabilidad aplicada sobre los mismos quince participantes (Anexo 2) obtuvo un <strong>puntaje SUS promedio de 83,50 sobre 100</strong>, con una desviación estándar de <strong>5,89</strong>, un mínimo de <strong>75,00</strong> y un máximo de <strong>92,50</strong> (Tabla 7 y Figura 3). Contrastando con el metaanálisis referencial de aplicaciones de salud digital publicado por Hyzy et al. (2022), donde el promedio general de herramientas mHealth ronda entre 68 y 76 puntos, SaludUAGRM supera ampliamente el estándar de la industria.</p>

    <p id="tbl-7" class="table-caption"><strong>Tabla 7</strong><i>Estadísticos globales de usabilidad SUS y clasificación adjetiva según Bangor et al. (2009) (n = 15)</i></p>
    <table class="data-table">
      <thead><tr><th>Indicador Estadístico SUS</th><th>Valor Verificado</th><th>Interpretación Empírica</th></tr></thead>
      <tbody>
        <tr><td>Tamaño muestral (<code>n</code>)</td><td><code>15 participantes</code></td><td>Cobertura en 9 carreras de la U.A.G.R.M.</td></tr>
        <tr><td>Puntaje SUS promedio</td><td><strong><code>83,50 / 100</code></strong></td><td><strong>Excelente</strong> (próximo al umbral 85,5 de Mejor imaginable)</td></tr>
        <tr><td>Desviación estándar (DE)</td><td><code>5,89</code></td><td>Alta consistencia de experiencia entre facultades</td></tr>
        <tr><td>Rango observado (Mín – Máx)</td><td><code>75,00 – 92,50</code></td><td>100% de los usuarios superó el umbral de excelencia (71,4)</td></tr>
        <tr><td>Distribución adjetiva</td><td>6 Mejor imaginable (40,00%) · 9 Excelente (60,00%)</td><td>Cero calificaciones en categorías marginales o deficientes</td></tr>
      </tbody>
    </table>
    <p class="source-note">Fuente: Cálculos verificados sobre <code>data/evaluacion_usabilidad_sus.csv</code>.</p>

    <figure id="fig-3" class="apa-fig">
      <div class="fig-caption"><strong>Figura 3.</strong> <i>Puntaje individual de usabilidad SUS obtenido por participante (P01–P15) frente a los puntos de corte de Bangor et al. (2009)</i></div>
      <img src="{charts['fig3']}" alt="Puntaje individual SUS" />
      <p class="source-note">Nota: En verde se destacan los puntajes iguales o superiores a 85,5 (categoría Mejor imaginable).</p>
    </figure>

    <p class="body-p">La desagregación por ítem (Figura 4) muestra puntuaciones muy altas en facilidad de uso (<code>Q3 = 4,40</code>), integración armónica de funciones (<code>Q5 = 4,47</code>), confianza operativa (<code>Q9 = 4,47</code>) y velocidad de aprendizaje (<code>Q7 = 4,33</code>), acompañadas por valores mínimos en percepción de complejidad (<code>Q2 = 1,67</code>), necesidad de soporte técnico (<code>Q4 = 1,87</code>) e inconsistencias de interfaz (<code>Q6 = 1,53</code>). Estos hallazgos confirman que el diseño participativo y la simplificación visual favorecen la adopción inmediata sin manuales extensos (Brooke, 1996; Salamanca-Sanabria et al., 2025).</p>

    <figure id="fig-4" class="apa-fig">
      <div class="fig-caption"><strong>Figura 4.</strong> <i>Perfil promedio por ítem del cuestionario SUS: enunciados positivos (+) vs. negativos (-) (n = 15)</i></div>
      <img src="{charts['fig4']}" alt="Perfil promedio por ítem SUS" />
      <p class="source-note">Nota: En enunciados positivos el valor óptimo tiende a 5,00; en negativos tiende a 1,00.</p>
    </figure>

    <h2 id="sec-4-4" class="sub-title">4.4 Resultados de verificación automatizada móvil e interoperabilidad</h2>
    <p class="body-p">La ejecución del conjunto de pruebas automatizadas en Playwright sobre emulación móvil (<code>390×844 px</code>, Anexo 4) validó que la interfaz opera con cero errores en consola y cero excepciones de JavaScript. El botón de <strong>Acceso Rápido Demo</strong> cargó instantáneamente los siete días evolutivos, los gráficos de <code>Chart.js</code> se renderizaron con dimensiones responsivas válidas, las descargas <code>.csv</code> incluyeron la marca UTF-8 BOM para preservación de caracteres en Excel y el modal de Ficha Resumen copió correctamente los resultados consolidados al portapapeles.</p>
  </section>

  <!-- 5. CONCLUSIONES Y RECOMENDACIONES -->
  <section id="sec-5" class="page-break">
    <h1 class="sec-title">5. CONCLUSIONES Y RECOMENDACIONES</h1>

    <h2 id="sec-5-1" class="sub-title">5.1 Conclusiones</h2>
    <ol class="body-list">
      <li><strong>Cumplimiento del objetivo tecnológico institucional:</strong> Se diseñó, implementó y desplegó exitosamente la plataforma web <em>mobile-first</em> <strong>SaludUAGRM</strong> en formato autocontenido (<code>index.html</code>), satisfaciendo los requerimientos de identidad visual U.A.G.R.M., navegación táctil de cuatro vistas y persistencia híbrida resiliente (Firebase Auth/Cloud Firestore con respaldo local automático).</li>
      <li><strong>Precisión determinística y detección de riesgo compuesto:</strong> El motor <code>evaluateHabits</code> demostró consistencia matemática absoluta entre la ejecución en navegador y la auditoría independiente en Python sobre los 15 casos del piloto (índice global promedio de <code>2,28/3,00</code>). La validación del caso <code>PIL-004</code> comprobó que la regla compuesta sueño–estrés previene falsas sensaciones de bienestar cuando coexisten privación de descanso y sobrecarga emocional.</li>
      <li><strong>Alta usabilidad y aceptación estudiantil:</strong> La evaluación mediante la Escala SUS alcanzó una media de <strong>83,50 / 100</strong> (DE = 5,89), ubicando al 100% de la muestra piloto en las categorías <em>Excelente</em> y <em>Mejor imaginable</em>, superando los promedios de referencia reportados para aplicaciones digitales de salud.</li>
      <li><strong>Aseguramiento de calidad e interoperabilidad abierta:</strong> La verificación automatizada en Playwright confirmó estabilidad total en dispositivos móviles (<code>390×844 px</code>), exportación íntegra en CSV (UTF-8 BOM) y JSON, y trazabilidad completa en repositorio público con despliegue activo en GitHub Pages.</li>
    </ol>

    <h2 id="sec-5-2" class="sub-title">5.2 Recomendaciones</h2>
    <ol class="body-list">
      <li><strong>Adopción progresiva en la D.U.B.S.S.:</strong> Incorporar códigos QR en las salas de espera y ventanillas de atención del Módulo 292 (Campus Central U.A.G.R.M.) enlazando al portal web SaludUAGRM para promover el autoseguimiento diario gratuito durante las campañas preventivas semestrales.</li>
      <li><strong>Activación productiva de Firebase institucional:</strong> Asignar un proyecto Firebase institucional administrado por la D.U.B.S.S. o la DTIC-U.A.G.R.M. y configurar las reglas de seguridad de Cloud Firestore por Registro Universitario para consolidar series longitudinales multicorte.</li>
      <li><strong>Campañas focalizadas en higiene del sueño e hidratación:</strong> Dado que el promedio piloto de sueño (6,43 h) y de hidratación (1,68 L) se ubicó por debajo de las metas óptimas, se recomienda priorizar talleres preventivos sobre descanso reparador y pausas de hidratación en periodos previos a evaluaciones parciales.</li>
      <li><strong>Mantenimiento de auditorías automatizadas:</strong> Conservar el uso de los scripts de validación en Python (<code>scripts/generar_evidencias.py</code>) antes de cada actualización de la plataforma para asegurar la integridad de los umbrales y formatos exportados.</li>
    </ol>
  </section>

  <!-- 6. PROPUESTAS -->
  <section id="sec-6" class="page-break">
    <h1 class="sec-title">6. PROPUESTAS</h1>

    <h2 id="sec-6-1" class="sub-title">6.1 Protocolo Institucional de Tamizaje y Derivación Preventiva SaludUAGRM–D.U.B.S.S.</h2>
    <p class="body-p">En coherencia directa con el propósito preventivo del objetivo general y con los hallazgos del piloto —donde un 33,33% de los estudiantes presentó clasificación de <strong>Riesgo</strong>—, se propone la implementación operativa de un <strong>Protocolo de Tamizaje y Derivación Temprana</strong> articulado entre la plataforma SaludUAGRM y los equipos médicos y psicológicos de la D.U.B.S.S. (Tabla 8).</p>
    <p class="body-p">Desde el punto de vista de factibilidad técnica y operativa, la propuesta no requiere inversión en licencias ni hardware adicional: aprovecha el despliegue estático gratuito en GitHub Pages, el respaldo abierto en CSV/JSON que el propio estudiante puede presentar voluntariamente en consulta y los recursos profesionales ya existentes en el Módulo 292.</p>

    <p id="tbl-8" class="table-caption"><strong>Tabla 8</strong><i>Flujo operativo propuesto de derivación preventiva SaludUAGRM–D.U.B.S.S. por nivel de alerta</i></p>
    <table class="data-table">
      <thead><tr><th>Nivel Detectado</th><th>Criterio de Activación</th><th>Acción Preventiva en Plataforma</th><th>Articulación con D.U.B.S.S.</th></tr></thead>
      <tbody>
        <tr><td><strong>Nivel Verde (Bueno)</strong></td><td>Promedio global <code>&gt;= 2,55</code> sin alerta compuesta</td><td>Refuerzo positivo y seguimiento semanal autónomo.</td><td>Promoción general de hábitos saludables en campus.</td></tr>
        <tr><td><strong>Nivel Ámbar (Cuidado)</strong></td><td>Promedio <code>1,85 a &lt; 2,55</code></td><td>Recomendación focalizada en la variable deficitaria (sueño, agua o ejercicio).</td><td>Invitación a material educativo y pausas activas D.U.B.S.S.</td></tr>
        <tr><td><strong>Nivel Rojo (Riesgo)</strong></td><td>Promedio <code>&lt; 1,85</code> o regla compuesta sueño–estrés activa (&gt;= 3 días en 7)</td><td>Banner prioritario de alerta temprana y generación de Ficha Resumen exportable.</td><td>Derivación voluntaria prioritaria a orientación médica o psicológica en Módulo 292 (<code>dubs@uagrm.edu.bo</code>).</td></tr>
      </tbody>
    </table>
    <p class="source-note">Fuente: Propuesta técnica operativa elaborada a partir de los resultados del estudio piloto 2026.</p>

    <p class="body-p">Adicionalmente, se propone incorporar en una segunda fase un tablero estadístico institucional anonimizado por facultad que consolide voluntariamente los promedios semanales sin exponer identidades personales, permitiendo a la D.U.B.S.S. anticipar picos de estrés estudiantil durante calendarios de exámenes y planificar intervenciones grupales oportunas en consonancia con la evidencia de Park et al. (2022) y Chust-Hernández y López-González (2023).</p>
  </section>

  <!-- REFERENCIAS BIBLIOGRÁFICAS -->
  <section id="sec-refs" class="page-break">
    <h1 class="sec-title">REFERENCIAS BIBLIOGRÁFICAS</h1>
    {refs_html}
    <div class="ethics-note">
      <strong>Nota:</strong> El Informe del Trabajo de Investigación fue elaborado en cumplimiento de los principios éticos y de integridad científica. Asimismo, las herramientas de Inteligencia Artificial, cuando fueron utilizadas, se emplearon de manera responsable y transparente, garantizando la originalidad del documento y la responsabilidad del (los) autor (es) sobre su contenido.
    </div>
  </section>

  <!-- =================================================================== -->
  <!-- ANEXOS                                                              -->
  <!-- =================================================================== -->
  <section id="anexo-1" class="page-break">
    <h1 class="sec-title">ANEXO 1: MATRIZ COMPLETA DE REGISTROS PILOTO (n = 15)</h1>
    <p class="no-indent">Conjunto de datos íntegro en UTF-8 correspondiente a la muestra piloto multifacultativa de la U.A.G.R.M. (<code>data/respaldo_piloto_estudiantes_uagrm.csv</code>), citado en las Secciones 3.2, 3.3 y 4.1 del presente informe.</p>
    <p id="tbl-9" class="table-caption"><strong>Tabla 9</strong><i>Matriz completa de registros piloto en estudiantes de la U.A.G.R.M. (n = 15)</i></p>
    <table class="data-table dense-table">
      <thead><tr><th>ID</th><th>RU</th><th>Estudiante</th><th>Carrera</th><th>Sueño</th><th>Agua</th><th>Ejerc.</th><th>Estrés</th><th>Prom.</th><th>Global</th></tr></thead>
      <tbody>{pilot_rows_html}</tbody>
    </table>
    <p class="source-note">Fuente: Archivo verificado <code>data/respaldo_piloto_estudiantes_uagrm.csv</code>.</p>
  </section>

  <section id="anexo-2" class="page-break">
    <h1 class="sec-title">ANEXO 2: MATRIZ COMPLETA DE EVALUACIÓN DE USABILIDAD SUS (n = 15)</h1>
    <p class="no-indent">Matriz consolidada de los diez ítems del cuestionario <em>System Usability Scale</em> respondidos por los quince participantes del piloto (<code>data/evaluacion_usabilidad_sus.csv</code>), citada en las Secciones 3.3 y 4.3.</p>
    <p id="tbl-10" class="table-caption"><strong>Tabla 10</strong><i>Matriz completa de respuestas a los diez ítems de la Escala SUS (n = 15)</i></p>
    <table class="data-table dense-table">
      <thead><tr><th>ID</th><th>RU</th><th>Carrera</th><th>Q1</th><th>Q2</th><th>Q3</th><th>Q4</th><th>Q5</th><th>Q6</th><th>Q7</th><th>Q8</th><th>Q9</th><th>Q10</th><th>Bruto</th><th>SUS</th><th>Categoría</th></tr></thead>
      <tbody>{sus_rows_html}</tbody>
    </table>
    <p class="source-note">Fuente: Archivo verificado <code>data/evaluacion_usabilidad_sus.csv</code>. Puntaje promedio general = 83,50 / 100 (DE = 5,89).</p>
  </section>

  <section id="anexo-3" class="page-break">
    <h1 class="sec-title">ANEXO 3: INSTRUMENTO SUS, DICCIONARIO DE DATOS Y VERIFICACIÓN QA</h1>
    <p class="no-indent">Instrumento estandarizado utilizado para la recolección de usabilidad (Brooke, 1996), citado en la Sección 3.3, junto con el protocolo técnico automatizado de auditoría (Sección 3.5).</p>
    <h2 class="sub-title">Reactivos de la Escala de Usabilidad del Sistema (SUS — Escala Likert 1 a 5)</h2>
    <ol class="body-list" style="font-size: 10pt; line-height: 1.3;">
      <li>Creo que me gustaría utilizar este sistema web con frecuencia.</li>
      <li>Encontré el sistema innecesariamente complejo.</li>
      <li>Pensé que el sistema era fácil de usar.</li>
      <li>Creo que necesitaría el apoyo de un técnico para poder utilizar este sistema.</li>
      <li>Encontré que las diversas funciones de este sistema estaban bien integradas.</li>
      <li>Pensé que había demasiada inconsistencia en el sistema.</li>
      <li>Imagino que la mayoría de las personas aprenderían a usar este sistema muy rápidamente.</li>
      <li>Encontré el sistema muy tedioso o incómodo de usar.</li>
      <li>Me sentí muy seguro al utilizar el sistema.</li>
      <li>Necesité aprender muchas cosas antes de poder empezar a usar este sistema.</li>
    </ol>
    <h2 class="sub-title">Comandos de Verificación Integral y Despliegue</h2>
    <pre class="code-box"># 1. Verificación de CSV/JSON, lógica evaluateHabits(), Chart.js y capturas móviles (390x844)
python scripts/generar_evidencias.py

# 2. Generación reproducible del Informe Final DICIT-UAGRM en PDF con numeración exacta
python scripts/generar_pdf_30p.py

# Repositorio GitHub: https://github.com/Kenyi001/salud-uagrm-dubss-2026
# Sitio GitHub Pages: https://kenyi001.github.io/salud-uagrm-dubss-2026/</pre>
  </section>

  <section id="anexo-4" class="page-break">
    <h1 class="sec-title">ANEXO 4: EVIDENCIAS VISUALES DE INTERFAZ MÓVIL (390 × 844 PX)</h1>
    <p class="no-indent">Capturas automatizadas generadas en Chromium mediante Playwright (<code>scripts/generar_evidencias.py</code>), citadas en la Sección 4.4 como evidencia del funcionamiento móvil sin errores de consola.</p>

    <figure id="fig-5" class="apa-fig">
      <div class="fig-caption"><strong>Figura 5.</strong> <i>Capturas automatizadas en vista móvil (390 × 844 px): Autenticación, Tablero de Inicio y Registro Diario</i></div>
      <div class="shot-grid-3">
        <div class="shot-item"><img src="{e1}" alt="Autenticación móvil" /><p><strong>A.</strong> Autenticación y Acceso Rápido Demo.</p></div>
        <div class="shot-item"><img src="{e2}" alt="Inicio demo móvil" /><p><strong>B.</strong> Tablero Inicio tras cargar 7 días evolutivos.</p></div>
        <div class="shot-item"><img src="{e3}" alt="Registro diario móvil" /><p><strong>C.</strong> Formulario táctil de Registro Diario.</p></div>
      </div>
    </figure>

    <figure id="fig-6" class="apa-fig">
      <div class="fig-caption"><strong>Figura 6.</strong> <i>Capturas automatizadas en vista móvil (390 × 844 px): Estadísticas Chart.js y Modal Ficha Resumen</i></div>
      <div class="shot-grid-2">
        <div class="shot-item"><img src="{e4}" alt="Estadísticas Chart.js móvil" /><p><strong>D.</strong> Gráficos dinámicos Chart.js y descarga CSV/JSON.</p></div>
        <div class="shot-item"><img src="{e5}" alt="Modal Ficha Resumen móvil" /><p><strong>E.</strong> Modal Ficha Resumen listo para copiar.</p></div>
      </div>
    </figure>
  </section>

</body>
</html>
"""


def extract_page_map(pdf_path: Path) -> dict:
    """Escanea el PDF de la primera pasada y localiza la página exacta de cada sección, tabla, figura y anexo."""
    markers = {
        "sec-resumen": "RESUMEN Y PALABRAS CLAVE",
        "sec-abstract": "ABSTRACT Y KEY WORDS",
        "sec-1": "1. INTRODUCCIÓN",
        "sec-1-1": "1.1 Antecedentes del tema",
        "sec-1-2": "1.2 Descripción de la problemática",
        "sec-1-3": "1.3 Justificación, importancia",
        "sec-1-4": "1.4 Objetivo general",
        "sec-1-5": "1.5 Estrategia metodológica",
        "sec-2": "2. MARCO TEÓRICO",
        "sec-2-1": "2.1 Salud digital preventiva",
        "sec-2-2": "2.2 Sueño nocturno",
        "sec-2-3": "2.3 Hidratación fisiológica",
        "sec-2-4": "2.4 Actividad física preventiva",
        "sec-2-5": "2.5 Estrés académico percibido",
        "sec-2-6": "2.6 Diseño web mobile-first",
        "sec-3": "3. MARCO METODOLÓGICO",
        "sec-3-1": "3.1 Enfoque, tipo y diseño",
        "sec-3-2": "3.2 Población y muestra piloto",
        "sec-3-3": "3.3 Técnicas, instrumentos",
        "sec-3-4": "3.4 Procedimientos aplicados",
        "sec-3-5": "3.5 Métodos de análisis",
        "sec-4": "4. RESULTADOS OBTENIDOS Y ANÁLISIS",
        "sec-4-1": "4.1 Distribución global",
        "sec-4-2": "4.2 Análisis de la regla compuesta",
        "sec-4-3": "4.3 Resultados de usabilidad",
        "sec-4-4": "4.4 Resultados de verificación",
        "sec-5": "5. CONCLUSIONES Y RECOMENDACIONES",
        "sec-5-1": "5.1 Conclusiones",
        "sec-5-2": "5.2 Recomendaciones",
        "sec-6": "6. PROPUESTAS",
        "sec-6-1": "6.1 Protocolo Institucional",
        "sec-refs": "REFERENCIAS BIBLIOGRÁFICAS",
        "anexo-1": "ANEXO 1: MATRIZ COMPLETA",
        "anexo-2": "ANEXO 2: MATRIZ COMPLETA",
        "anexo-3": "ANEXO 3: INSTRUMENTO SUS",
        "anexo-4": "ANEXO 4: EVIDENCIAS VISUALES",
        "tbl-1": "Distribución muestral de participantes piloto por unidad",
        "tbl-2": "Ponderación determinística de variables del algoritmo",
        "tbl-3": "Cronograma de ejecución mensual y entregables verificados",
        "tbl-4": "Arquitectura de cuatro capas y persistencia híbrida",
        "tbl-5": "Indicadores descriptivos de hábitos conductuales",
        "tbl-6": "Desglose evaluativo del caso de riesgo compuesto",
        "tbl-7": "Estadísticos globales de usabilidad SUS y clasificación",
        "tbl-8": "Flujo operativo propuesto de derivación preventiva",
        "tbl-9": "Matriz completa de registros piloto en estudiantes",
        "tbl-10": "Matriz completa de respuestas a los diez ítems",
        "fig-1": "Figura 1. Distribución porcentual y absoluta",
        "fig-2": "Figura 2. Desempeño promedio por dimensión",
        "fig-3": "Figura 3. Puntaje individual de usabilidad SUS",
        "fig-4": "Figura 4. Perfil promedio por ítem del cuestionario SUS",
        "fig-5": "Figura 5. Capturas automatizadas en vista móvil (390 × 844 px): Autenticación",
        "fig-6": "Figura 6. Capturas automatizadas en vista móvil (390 × 844 px): Estadísticas",
    }
    doc = fitz.open(str(pdf_path))
    # Localizar exactamente dónde empieza el cuerpo (página donde RESUMEN Y PALABRAS CLAVE aparece como título H1 con el texto real, después de los índices)
    body_start_idx = 3
    for pno in range(1, len(doc)):
        txt_norm = " ".join(doc[pno].get_text("text").split())
        if "RESUMEN Y PALABRAS CLAVE" in txt_norm and "El presente trabajo tuvo como objetivo" in txt_norm:
            body_start_idx = pno
            break

    found = {}
    for key, needle in markers.items():
        for pno in range(body_start_idx, len(doc)):
            text_norm = " ".join(doc[pno].get_text("text").split())
            if needle in text_norm:
                found[key] = pno + 1
                break
    doc.close()
    return found


def render_pdf(html_content: str, out_path: Path) -> None:
    header_tpl = (
        '<div style="width:100%; font-family:Arial,sans-serif; font-size:8pt; color:#64748B; '
        'padding:0 2.5cm; display:flex; justify-content:space-between; border-bottom:0.5pt solid #CBD5E1; padding-bottom:3pt;">'
        '<span>U.A.G.R.M. · D.I.C.I.T. — Informe Final de Investigación 2026</span>'
        '<span>SaludUAGRM (D.U.B.S.S.)</span>'
        '</div>'
    )
    footer_tpl = (
        '<div style="width:100%; font-family:Arial,sans-serif; font-size:8.5pt; color:#475569; '
        'padding:0 2.5cm; display:flex; justify-content:space-between;">'
        '<span>Somoza, Ariane — Santa Cruz de la Sierra, Bolivia</span>'
        '<span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span>'
        '</div>'
    )
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(html_content, wait_until="load")
        page.pdf(
            path=str(out_path),
            format="Letter",
            print_background=True,
            display_header_footer=True,
            header_template=header_tpl,
            footer_template=footer_tpl,
            margin={"top": "2.5cm", "right": "2.5cm", "bottom": "2.5cm", "left": "2.5cm"},
        )
        browser.close()


def validate_dicit_constraints(html_content: str, pdf_path: Path, page_map: dict) -> None:
    # 1. Validar conteo de palabras de Resumen y Abstract (150-250 palabras)
    resumen_words = len(RESUMEN_TEXT.split())
    abstract_words = len(ABSTRACT_TEXT.split())
    assert 150 <= resumen_words <= 250, f"Resumen fuera de rango DICIT (150-250): {resumen_words} palabras"
    assert 150 <= abstract_words <= 250, f"Abstract fuera de rango DICIT (150-250): {abstract_words} palabras"

    # 2. Validar 20-30 referencias y que TODAS estén citadas en el cuerpo
    assert 20 <= len(REFERENCES) <= 30, f"Referencias fuera de rango DICIT (20-30): {len(REFERENCES)}"
    body_only = html_content.split('<section id="sec-refs"')[0]
    missing_citations = []
    for surname, year, _ in REFERENCES:
        if surname not in body_only or year not in body_only:
            missing_citations.append(f"{surname} ({year})")
    assert not missing_citations, f"Referencias no citadas en el cuerpo: {missing_citations}"

    # 3. Validar que todos los Anexos (1..4) estén mencionados en el cuerpo
    for i in range(1, 5):
        assert f"Anexo {i}" in body_only, f"Anexo {i} no fue mencionado explícitamente en el cuerpo."

    # 4. Validar paginación total y extensión del cuerpo (15-30 páginas sin portada, índices ni anexos)
    reader = PdfReader(str(pdf_path))
    total_pages = len(reader.pages)
    first_body_pg = page_map["sec-resumen"]
    first_annex_pg = page_map["anexo-1"]
    body_pages = first_annex_pg - first_body_pg
    assert 15 <= body_pages <= 30, f"Extensión del cuerpo fuera de rango DICIT (15-30 págs): {body_pages}"

    doc = fitz.open(str(pdf_path))
    for i in range(total_pages):
        txt = doc[i].get_text("text").strip()
        imgs = doc[i].get_images()
        assert len(txt) > 50 or len(imgs) > 0, f"Página {i + 1} vacía."
    doc.close()

    print(f"[OK] Resumen: {resumen_words} palabras | Abstract: {abstract_words} palabras (150-250).")
    print(f"[OK] Referencias APA 7: {len(REFERENCES)} referencias verificadas y 100% citadas en el cuerpo.")
    print(f"[OK] Anexos 1-4 citados explícitamente e indexados dinámicamente.")
    print(f"[OK] Cuerpo del texto (sin portada, índices ni anexos): {body_pages} páginas (rango DICIT 15-30).")
    print(f"[OK] Total del PDF verificado con pypdf: {total_pages} páginas ({pdf_path.stat().st_size / 1024:.1f} KB).")


def main() -> None:
    pilot, sus = load_data()
    charts = build_charts(pilot, sus)

    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpdir:
        pass1_pdf = Path(tmpdir) / "pass1.pdf"
        html_pass1 = build_html(pilot, sus, charts, page_map={})
        render_pdf(html_pass1, pass1_pdf)
        page_map = extract_page_map(pass1_pdf)

    html_pass2 = build_html(pilot, sus, charts, page_map=page_map)
    render_pdf(html_pass2, OUT_PDF)

    # Re-verificar el mapa de páginas final en el PDF definitivo
    final_map = extract_page_map(OUT_PDF)
    assert final_map == page_map, f"Desajuste entre Pasada 1 y Pasada 2: {final_map} vs {page_map}"
    validate_dicit_constraints(html_pass2, OUT_PDF, final_map)


if __name__ == "__main__":
    main()
