<div align="center">

# UNIVERSIDAD AUTÓNOMA "GABRIEL RENÉ MORENO"
## DIRECCIÓN UNIVERSITARIA DE BIENESTAR SOCIAL Y SALUD (D.U.B.S.S.)

---

### INFORME FINAL DE PROYECTO DE DESARROLLO TECNOLÓGICO Y BIENESTAR PREVENTIVO

# **SaludUAGRM — Sistema Web de Seguimiento de Hábitos de Salud Estudiantil**

**Autora:** Ariane Somoza  
**Unidad Receptora:** Dirección Universitaria de Bienestar Social y Salud (D.U.B.S.S.)  
**Sede:** Ciudad Universitaria, Campus Central, Módulo 292, Santa Cruz de la Sierra, Bolivia  
**Gestión:** 2026  

---

</div>

## Ficha Técnica del Proyecto

| Elemento | Descripción Institucional |
| :--- | :--- |
| **Título del Proyecto** | SaludUAGRM — Sistema Web de Seguimiento de Hábitos de Salud Estudiantil |
| **Institución** | Universidad Autónoma "Gabriel René Moreno" (U.A.G.R.M.) |
| **Dependencia Técnica** | Dirección Universitaria de Bienestar Social y Salud (D.U.B.S.S.) |
| **Autoría** | Ariane Somoza |
| **Periodo de Ejecución** | Mayo – Noviembre de 2026 |
| **Arquitectura Tecnológica** | Aplicación Web *Mobile-First* autocontenida (HTML5, Tailwind CSS, JS ES6+, Chart.js, Lucide) con integración Firebase Auth/Cloud Firestore y fallback local resiliente |
| **Muestra de Validación Piloto** | `n = 15` estudiantes regulares de 9 carreras y 8 unidades facultativas de la U.A.G.R.M. |
| **Instrumento de Usabilidad** | System Usability Scale (SUS) — Puntaje promedio: **83.50 / 100** (DE = 5.89) |
| **Repositorio y Despliegue** | `https://github.com/Kenyi001/salud-uagrm-dubss-2026` · GitHub Pages |

---

## Resumen

El presente informe final documenta el diseño, ingeniería de software, validación funcional y estudio piloto del sistema web **SaludUAGRM**, concebido para el seguimiento preventivo de hábitos de salud en estudiantes de la Universidad Autónoma "Gabriel René Moreno" (U.A.G.R.M.), en articulación con los objetivos asistenciales de la Dirección Universitaria de Bienestar Social y Salud (D.U.B.S.S.) durante la gestión 2026. La problemática central identificada radica en la ausencia de una herramienta digital institucional accesible, inmediata y estandarizada que permita al estudiantado monitorear sus rutinas diarias en cuatro dimensiones determinantes del rendimiento y la salud integral: descanso nocturno, consumo hídrico, actividad física y nivel de estrés percibido.

A nivel tecnológico, se construyó una aplicación web de página única (*Single Page Application*) bajo enfoque *mobile-first*, autocontenida en HTML5, Tailwind CSS, JavaScript ES6+, Chart.js y Lucide Icons, con soporte de persistencia híbrida mediante Firebase Authentication y Cloud Firestore acompañado de respaldo resiliente en memoria y almacenamiento local (`localStorage`). El motor analítico incorpora la función determinística `evaluateHabits`, la cual puntúa cada variable entre 1 y 3 puntos, calcula un índice global de bienestar (`1.00` a `3.00`) y ejecuta una regla de seguridad compuesta capaz de emitir alertas tempranas de **Riesgo** cuando coexisten déficit de sueño y estrés académico elevado.

Entre mayo y noviembre de 2026 se completaron siete fases mensuales de ejecución culminando con una validación piloto sobre `n = 15` estudiantes pertenecientes a nueve carreras de la U.A.G.R.M. Los hallazgos cuantitativos registraron un índice global de bienestar de `2.28 / 3.00`, con una distribución del 40.00% en categoría *Bueno* (`6` estudiantes), 26.67% en *Cuidado* (`4` estudiantes) y 33.33% en *Riesgo* (`5` estudiantes). Paralelamente, la evaluación de usabilidad mediante la Escala SUS alcanzó una media de **83.50 / 100** (DE = 5.89; rango `75.00–92.50`), ubicándose en la categoría *Excelente / Mejor imaginable*. Estos resultados confirman la factibilidad técnica, la precisión clasificatoria y la alta aceptación estudiantil de SaludUAGRM como instrumento de prevención temprana para la D.U.B.S.S.

**Palabras clave:** bienestar estudiantil, salud preventiva, hábitos universitarios, sistema web *mobile-first*, Escala SUS, U.A.G.R.M., D.U.B.S.S.

---

## Abstract

This final report documents the design, software engineering, functional verification, and pilot validation of **SaludUAGRM**, a web-based preventive health habit tracking system developed for students at the Universidad Autónoma "Gabriel René Moreno" (U.A.G.R.M.) in alignment with the University Directorate of Social Welfare and Health (D.U.B.S.S.) during the 2026 academic term. University students routinely experience sleep restriction, insufficient water intake, physical inactivity, and acute perceived stress during examination periods, yet lack lightweight digital tools capable of translating daily self-monitoring into standardized preventive feedback.

Implemented under a mobile-first paradigm, SaludUAGRM operates as a self-contained single-page web application built with HTML5, Tailwind CSS, vanilla JavaScript ES6+, Chart.js, and Lucide Icons, integrating Firebase Authentication and Cloud Firestore alongside a resilient local fallback store. At the core of its clinical-preventive logic, the deterministic `evaluateHabits` algorithm scores sleep duration, daily hydration, physical activity, and perceived stress on a 1-to-3 scale and enforces a compound risk rule whenever sleep deficiency and elevated stress co-occur.

Following seven monthly development stages between May and November 2026, a pilot validation study (`n = 15` U.A.G.R.M. students across nine undergraduate programs) was conducted. Quantitative results showed a mean global wellness index of `2.28 / 3.00`, distributed across *Good* (40.00%), *Caution* (26.67%), and *Risk* (33.33%). Usability testing via the 10-item System Usability Scale (SUS) yielded a mean score of **83.50 / 100** (SD = 5.89; range `75.00–92.50`), corresponding to *Excellent / Best Imaginable* usability. Findings demonstrate that SaludUAGRM is technically sound, transparent, and well suited for institutional deployment within the D.U.B.S.S.

**Keywords:** student wellness, preventive health, mobile-first web application, System Usability Scale, U.A.G.R.M.

---

## Capítulo I: Introducción

### 1.1 Antecedentes institucionales

La Universidad Autónoma "Gabriel René Moreno" (U.A.G.R.M.), con sede principal en Santa Cruz de la Sierra, Bolivia, congrega a decenas de miles de estudiantes distribuidos en múltiples facultades científicas, tecnológicas, médicas, jurídicas, económicas y humanísticas. Dentro de su estructura orgánica de apoyo estudiantil, la Dirección Universitaria de Bienestar Social y Salud (D.U.B.S.S.) —ubicada en los Módulos Universitarios del Campus Central, Av. Busch, Módulo 292— cumple el rol estratégico de promover el bienestar físico, psicológico y socioeconómico de los universitarios regulares mediante programas de atención médica, orientación psicológica, becas alimentarias, albergue y prevención sanitaria.

A pesar de la cobertura asistencial presencial ofrecida por la D.U.B.S.S., las dinámicas contemporáneas del estudiantado demandan mecanismos digitales complementarios orientados a la prevención primaria. Gran parte de las consultas estudiantiles por fatiga crónica, cefaleas tensionales, deshidratación leve o cuadros de ansiedad académica llegan a los servicios universitarios en etapas tardías, cuando el deterioro conductual ya ha repercutido en el rendimiento semestral o en la continuidad académica.

### 1.2 Planteamiento y formulación del problema

En la vida universitaria cruceña convergen factores académicos, climáticos y socioeconómicos que tensionan los hábitos cotidianos de autocuidado. La sobrecarga de exámenes parciales, defensas de talleres, prácticas hospitalarias o jornadas laborales paralelas fomenta el trasnoche prolongado, la sustitución del agua por bebidas estimulantes, el sedentarismo y el incremento sostenido del estrés percibido. Sin embargo, los estudiantes carecen de una herramienta institucional ágil que les permita registrar sus hábitos en menos de un minuto desde el teléfono móvil, visualizar su evolución temporal y comprender objetivamente en qué momento sus prácticas diarias ingresan en zona de riesgo preventivo.

A partir de este diagnóstico emerge la interrogante directriz del proyecto: **¿Cómo diseñar, implementar y validar un sistema web *mobile-first* ligero, transparente y usable para la D.U.B.S.S. de la U.A.G.R.M. que permita el seguimiento diario de hábitos estudiantiles y la detección temprana de estados de riesgo preventivo durante la gestión 2026?**

### 1.3 Justificación social, académica y tecnológica

- **Justificación social y sanitaria:** Empodera al estudiante universitario como agente activo de su autocuidado mediante retroalimentación inmediata y comprensible, facilitando la derivación preventiva oportuna hacia los servicios de la D.U.B.S.S. cuando se detectan cuadros combinados de riesgo.
- **Justificación académica y metodológica:** Aporta un modelo de evaluación determinístico y auditable, libre de cajas negras algorítmicas, cuyos umbrales se fundamentan en guías científicas internacionales reconocidas y cuyos registros pueden exportarse en formatos estándar (`.csv` UTF-8 con BOM y `.json`) para análisis estadísticos institucionales.
- **Justificación tecnológica:** La elección de una arquitectura web autocontenida y responsiva elimina barreras de instalación (tiendas de aplicaciones, espacio de almacenamiento limitado o compatibilidad entre sistemas operativos móviles), permitiendo su alojamiento gratuito y seguro en infraestructura estática como GitHub Pages con respaldo en la nube opcional mediante Firebase.

### 1.4 Objetivos

#### Objetivo general
Construir, documentar y validar mediante prueba piloto y evaluación de usabilidad el sistema web *mobile-first* **SaludUAGRM** para el seguimiento de hábitos de sueño, hidratación, ejercicio físico y estrés percibido en estudiantes de la U.A.G.R.M., orientado a fortalecer la gestión preventiva de la D.U.B.S.S. en la gestión 2026.

#### Objetivos específicos
1. Desarrollar una interfaz web responsiva *mobile-first* alineada con la identidad visual de la U.A.G.R.M. y optimizada para navegación táctil en teléfonos inteligentes.
2. Formalizar e implementar el algoritmo determinístico `evaluateHabits` con cuatro dimensiones ponderadas y detección explícita de riesgo compuesto por privación de sueño y estrés elevado.
3. Incorporar autenticación estudiantil por Registro Universitario y carrera, acceso inmediato en modo demostración con 7 días evolutivos, gráficos dinámicos en Chart.js y exportación de datos en CSV y JSON.
4. Evaluar la integridad funcional del sistema y su usabilidad percibida sobre una muestra piloto de `n = 15` estudiantes de la U.A.G.R.M. aplicando la Escala de Usabilidad del Sistema (SUS).

### 1.5 Alcance y delimitación

El alcance del proyecto abarca el diseño e implementación integral de la plataforma web cliente (`index.html`), el conjunto de datos de validación piloto (`n = 15`), la batería de pruebas automatizadas de calidad y capturas móviles, y el informe final institucional para la gestión 2026. El sistema cumple un propósito **educativo, preventivo y de autoseguimiento conductual**; en consecuencia, no sustituye el diagnóstico clínico presencial emitido por profesionales médicos o psicólogos de la D.U.B.S.S., sino que actúa como soporte temprano de sensibilización y derivación.

---

## Capítulo II: Marco Teórico

### 2.1 Bienestar integral y promoción de la salud en la educación superior

La salud universitaria trasciende la mera ausencia de enfermedad para integrarse en un enfoque biopsicosocial preventivo. En el ámbito de la educación superior latinoamericana, las direcciones de bienestar estudiantil desempeñan un papel decisivo en la mitigación de factores de vulnerabilidad que afectan la permanencia académica. La monitorización sistemática de conductas cotidianas modificables —denominada en salud digital como *ecological momentary self-monitoring* o autorregistro cotidiano— favorece la autoconciencia conductual y permite identificar patrones de deterioro antes de que desencadenen ausentismo o deserción.

### 2.2 Duración del sueño nocturno y desempeño cognitivo

El sueño nocturno cumple funciones insustituibles en la consolidación sináptica de la memoria declarativa y procedimental, la depuración metabólica cerebral y la estabilidad afectiva. A partir de una revisión sistemática y método de consenso RAND/UCLA, el panel de expertos de la National Sleep Foundation encabezado por Hirshkowitz et al. (2015) estableció que los adultos jóvenes (18–25 años) y adultos (26–64 años) requieren entre **7 y 9 horas de sueño diario** para un funcionamiento óptimo, desaconsejando sistemáticamente duraciones inferiores a 6 horas por su estrecha asociación con déficit de atención, somnolencia diurna, irritabilidad y deterioro del juicio ejecutivo. En coherencia con esta evidencia empírica, SaludUAGRM clasifica un descanso `≥ 7.0 h` como *Bueno* (3 puntos), el intervalo intermedio `6.0 h a < 7.0 h` como *Cuidado* (2 puntos) y cualquier registro `< 6.0 h` como *Riesgo* (1 punto).

### 2.3 Hidratación diaria y rendimiento fisiológico en clima cálido

El agua representa el componente cuantitativamente más abundante del organismo humano y actúa como medio esencial para las reacciones metabólicas, el transporte de nutrientes y la termorregulación corporal (Jéquier & Constant, 2010). Incluso episodios leves de hipohidratación (pérdida de 1% a 2% de masa corporal hídrica) reducen la velocidad de procesamiento psicomotor, incrementan la percepción de fatiga y favorecen cefaleas. En Santa Cruz de la Sierra, caracterizada por clima subtropical cálido y húmedo durante la mayor parte del año académico, mantener una ingesta hídrica adecuada resulta crítico para el estudiante que se desplaza entre módulos universitarios. Por ello, el sistema establece como meta preventiva saludable una ingesta de líquidos `≥ 2.0 L` diarios (*Bueno*, 3 pts), un rango de atención entre `1.0 L y < 2.0 L` (*Cuidado*, 2 pts) y alerta cuando el consumo es `< 1.0 L` (*Riesgo*, 1 pt).

### 2.4 Actividad física regular y prevención del sedentarismo académico

Las largas horas frente a computadores, aulas y bibliotecas predisponen a la población universitaria al sedentarismo prolongado. Las directrices oficiales de la Organización Mundial de la Salud (World Health Organization, 2020) y su síntesis técnica publicada por Bull et al. (2020) recomiendan que los adultos realicen al menos **150 a 300 minutos semanales de actividad física aeróbica moderada**, lo que equivale operativamente a cumplir sesiones de **30 minutos o más diarios** en la mayoría de los días de la semana. Con el fin de reducir la fricción de registro diario y evitar penalizaciones punitivas en días de recuperación muscular, el algoritmo de SaludUAGRM evalúa la actividad física de manera binaria positiva (`Sí ≥ 30 min` = *Bueno*, 3 puntos; `No` = *Cuidado*, 2 puntos), incentivando la constancia sin generar sesgos negativos extremos.

### 2.5 Estrés académico percibido y sinergia de riesgo con privación de sueño

El estrés psicológico ocurre cuando el individuo percibe que las exigencias del entorno superan sus recursos adaptativos disponibles (Cohen et al., 1983). En el entorno universitario, las evaluaciones sumativas, la presión temporal y la incertidumbre vocacional elevan la carga alostática percibida. Cuando el estrés alto (niveles `4` o `5` en escala de 1 a 5) coincide con restricción del sueño (`< 6.0 h`), se configura un círculo vicioso neuroendocrino en el que la hiperactivación cortical impide el descanso reparador y la falta de sueño amplifica la reactividad emocional al día siguiente. Por esta razón clínica preventiva, SaludUAGRM incorpora una **regla de riesgo compuesto**: si simultáneamente el sueño y el estrés se encuentran en *Riesgo*, el estado global se clasifica automáticamente en **Riesgo**, independientemente de que la hidratación o el ejercicio eleven el promedio aritmético por encima de `1.85`.

### 2.6 Arquitectura web *mobile-first* y evaluación de usabilidad mediante Escala SUS

El diseño *mobile-first* prioriza las restricciones ergonómicas de las pantallas táctiles verticales (como `390x844 px`), empleando barras de navegación inferior al alcance del pulgar, controles deslizantes amplios y retroalimentación visual inmediata. Para medir objetivamente la calidad de interacción humana con la plataforma, se seleccionó la **System Usability Scale (SUS)** introducida por Brooke (1996). Este instrumento psicométrico consta de 10 ítems evaluados en escala Likert de 1 (*Totalmente en desacuerdo*) a 5 (*Totalmente de acuerdo*), alternando enunciados positivos (ítems impares) y negativos (ítems pares) para controlar el sesgo de aquiescencia.

La fórmula estándar de calificación normaliza cada respuesta al rango `[0, 4]` —calculando $(\text{ítem}_{\text{impar}} - 1)$ y $(5 - \text{ítem}_{\text{par}})$— y multiplica la suma total de los 10 ítems por `2.5` para obtener un índice entre `0` y `100`. Para dotar de significado cualitativo a dicho puntaje, Bangor et al. (2009) demostraron mediante análisis de cerca de mil encuestas que puntajes entre **71.4 y 85.4** corresponden a una calificación adjetiva **Excelente**, mientras que puntajes superiores a **85.5** alcanzan la categoría **Mejor imaginable**.

---

## Capítulo III: Marco Metodológico e Ingeniería de Software

### 3.1 Tipo, diseño y enfoque de la investigación

La investigación se enmarca en un **diseño tecnológico aplicado con enfoque cuantitativo descriptivo de corte transversal** para la fase de validación piloto. En la dimensión de ingeniería de software, se aplicó un ciclo iterativo incremental de siete meses (mayo a noviembre de 2026) enfocado en usabilidad, determinismo algorítmico y portabilidad de datos. En la dimensión empírica, se levantaron registros conductuales y métricas de usabilidad estandarizadas sobre una muestra de estudiantes activos de la U.A.G.R.M.

### 3.2 Población y muestra piloto (`n = 15`)

La población objetivo comprende a los estudiantes regulares matriculados en las diversas facultades de la U.A.G.R.M. durante la gestión 2026. Para la validación piloto controlada se conformó una muestra no probabilística intencional de **`n = 15` estudiantes** distribuidos en **nueve carreras** y **ocho unidades facultativas** (FICCT, Ciencias de la Salud Humana, FICET, FCEE, Humanidades, Ciencias Jurídicas, Contaduría Pública y Ciencias del Hábitat, Diseño y Arte), abarcando desde tercer hasta octavo semestre con el propósito de capturar realidades académicas heterogéneas.

### 3.3 Especificación formal del algoritmo `evaluateHabits`

La lógica de evaluación se implementa como una función pura y determinística (`evaluateHabits`), evitando ambigüedades o intervalos sin cobertura numérica. Las reglas de puntuación por variable se detallan en la Tabla 1.

| Dimensión | Entrada | Condición Riesgo (1 pt) | Condición Cuidado (2 pts) | Condición Bueno (3 pts) |
| :--- | :---: | :---: | :---: | :---: |
| **Sueño nocturno** | `sleepHours` (h) | `h < 6.0` | `6.0 <= h < 7.0` | `h >= 7.0` |
| **Consumo de agua** | `waterLiters` (L) | `L < 1.0` | `1.0 <= L < 2.0` | `L >= 2.0` |
| **Ejercicio físico** | `exercise` (`Si`/`No`) | *(No aplica)* | `exercise == 'No'` | `exercise == 'Si'` |
| **Estrés percibido** | `stressLevel` (`1–5`) | `stress >= 4` | `stress == 3` | `stress <= 2` |

El índice global $P$ se obtiene mediante:

$$P = \text{round}_2\left(\frac{p_{\text{sueño}} + p_{\text{agua}} + p_{\text{ejercicio}} + p_{\text{estrés}}}{4}\right), \quad P \in [1.00, 3.00]$$

La decisión de clasificación global sigue una jerarquía estricta de precedencia:

1. **Riesgo:** Si $P < 1.85$ **o** $(\text{estado}_{\text{sueño}} = \text{Riesgo} \land \text{estado}_{\text{estrés}} = \text{Riesgo})$.
2. **Bueno:** Si no se cumple la condición de Riesgo y $P \ge 2.55$.
3. **Cuidado:** Si no aplican las reglas anteriores ($1.85 \le P < 2.55$ sin alerta compuesta).

### 3.4 Arquitectura técnica de cuatro capas y persistencia híbrida

La aplicación `index.html` integra cuatro capas desacopladas lógicamente dentro de un artefacto único desplegable sin paso de compilación:

1. **Capa de Presentación UI/UX:** Construida con Tailwind CSS personalizado (`uagrm.navy = #0F294A`, `uagrm.red = #C8102E`, `uagrm.teal = #0D9488`, `uagrm.bg = #F4F7FB`), tipografías `Sora` (títulos) e `Inter` (cuerpo) e iconografía `Lucide`. Dispone de barra superior fija en escritorio y barra táctil inferior fija (`60px` de alto + *safe area*) en móvil con cuatro vistas: `Inicio`, `Registro Diario`, `Estadísticas` y `Guía e Informe`.
2. **Capa de Dominio Determinístico:** Contiene `evaluateHabits()`, la generación de la serie demostrativa evolutiva de 7 días (`buildDemoLogs()`) y la generación de reportes estructurados.
3. **Capa de Visualización Analítica:** Renderiza dos lienzos responsivos en `Chart.js v4`: un gráfico lineal dual (*Índice Global 1–3* y *Horas de Sueño*) y un gráfico de dona para la distribución porcentual de estados (*Bueno / Cuidado / Riesgo*).
4. **Capa de Persistencia Híbrida Resiliente:** Incorpora el SDK compatible de Firebase (`firebase-app-compat`, `firebase-auth-compat`, `firebase-firestore-compat`). Cuando `FIREBASE_CONFIG.apiKey` está configurado, autentica y sincroniza en Cloud Firestore (`estudiantes_habitos/{uid}`); en ausencia de credenciales en la nube o ante fallos de red, conmuta automáticamente hacia almacenamiento local (`localStorage` bajo clave `saluduagrm_state_v1`) con respaldo en memoria RAM, garantizando operación continua sin errores en consola.

### 3.5 Protocolo de verificación automatizada y aseguramiento de calidad

Para garantizar integridad de extremo a extremo antes de la entrega final, se desarrolló el script `scripts/generar_evidencias.py` con doble responsabilidad:

- **Auditoría matemática y estructural de datos:** Verifica codificación UTF-8, conteo uniforme de columnas en todos los archivos CSV, recálculo independiente en Python de cada registro piloto contra `evaluateHabits_py`, comprobación exacta del promedio SUS (`83.50/100`) y validación sintáctica/semántica del JSON consolidado.
- **Pruebas funcionales en navegador móvil real (`390x844`):** Levanta un servidor HTTP local en puerto efímero y ejecuta Chromium mediante Playwright verificando cero errores de consola o excepciones JS, casos límite de `evaluateHabits` (incluida la regla compuesta), funcionamiento del botón **Acceso Rápido Demo**, renderizado efectivo de los canvas de `Chart.js`, descargas reales `.csv` (validando cabecera BOM `\xef\xbb\xbf`) y `.json`, apertura del modal de Ficha Resumen y captura automática de 5 evidencias visuales en `evidencias/`.

---

## Capítulo IV: Planificación y Resumen Mensual de Ejecución (Mayo – Noviembre 2026)

El desarrollo del proyecto se estructuró en siete ciclos mensuales consecutivos entre mayo y noviembre de 2026. Cada mes cerró con un entregable verificable y acciones concretas de mitigación de riesgos técnicos.

### 4.1 Cronograma ejecutado mes a mes

| Mes (2026) | Etapa | Actividades Técnicas y Académicas Desarrolladas | Entregable / Hito Verificado |
| :--- | :--- | :--- | :--- |
| **Mayo** | Diagnóstico y Requisitos | Relevamiento del contexto asistencial en la D.U.B.S.S.; selección de las 4 variables preventivas basadas en evidencia OMS/NSF/PSS; definición de requerimientos funcionales y no funcionales. | Matriz de requisitos y tabla inicial de umbrales clínicos. |
| **Junio** | Arquitectura y Diseño UI/UX | Definición de la paleta institucional U.A.G.R.M., tipografía (`Sora` + `Inter`), bocetado *mobile-first* de las 4 vistas principales y barra de navegación táctil inferior. | Maqueta estructural responsiva y flujo de autenticación + Acceso Demo. |
| **Julio** | Motor Determinístico | Diseño matemático y codificación de `evaluateHabits`; incorporación de la regla de riesgo compuesto sueño–estrés; validación de casos frontera sin brechas numéricas. | Módulo `evaluateHabits` verificado en pruebas unitarias de consola. |
| **Agosto** | Persistencia y Gráficos | Integración del SDK Firebase Auth + Cloud Firestore; desarrollo del mecanismo de fallback resiliente local; implementación de gráficos temporales y de distribución en `Chart.js`. | Panel estadístico interactivo con sincronización híbrida operativa. |
| **Septiembre** | Exportación e Informe In-App | Programación de exportadores `.csv` (UTF-8 con BOM para correcta lectura de tildes en Excel) y `.json`; construcción del modal de **Ficha Resumen de Resultados** copiable. | Módulos de portabilidad de datos probados en navegador. |
| **Octubre** | Pruebas QA y Optimización | Automatización de pruebas en Playwright a resolución móvil (`390x844`); corrección de desbordamientos en modal móvil y ajuste de posición de notificaciones *toast*. | Build candidato `v1.0` con cero errores en consola y 5 capturas móviles. |
| **Noviembre** | Piloto, SUS e Informe Final | Ejecución de prueba piloto con `n = 15` estudiantes U.A.G.R.M.; aplicación de encuesta SUS (`83.50/100`); consolidación de CSV/JSON, redacción APA 7.ª ed. y publicación en GitHub. | Repositorio completo, datasets validados e Informe Final 2026. |

### 4.2 Gestión de riesgos técnicos mitigados

1. **Riesgo de bloqueo por falta de credenciales Firebase en evaluaciones offline o académicas:** Mitigado mediante el patrón *graceful degradation* con respaldo automático en `localStorage` y memoria RAM, más un botón visible de **Acceso Rápido Demo**.
2. **Riesgo de corrupción de caracteres acentuados al abrir CSV en Microsoft Excel (Windows):** Mitigado anteponiendo explícitamente la marca de orden de bytes UTF-8 BOM (`\uFEFF`) y aplicando comillas RFC-4180 en todos los campos exportados.
3. **Riesgo de desbordamiento visual en pantallas angostas (`390 px`):** Mitigado mediante pruebas automatizadas en Playwright sobre viewport `390x844` y revisión visual directa de cada vista y modal.

---

## Capítulo V: Resultados de Validación Piloto (`n = 15`) y Escala SUS

### 5.1 Resultados descriptivos de hábitos estudiantiles (`n = 15`)

El conjunto de datos consolidado en `data/respaldo_piloto_estudiantes_uagrm.csv` reúne 15 registros válidos correspondientes a estudiantes de Ingeniería de Sistemas, Ingeniería Informática, Redes y Telecomunicaciones, Medicina Humana, Enfermería, Bioquímica y Farmacia, Ingeniería Civil, Ingeniería Industrial, Administración de Empresas, Economía, Contaduría Pública, Psicología, Ciencias de la Comunicación, Derecho y Arquitectura.

Los indicadores estadísticos verificados del grupo piloto son:

- **Clasificación Global:**
  - **Bueno:** `6` estudiantes (**40.00%**)
  - **Cuidado:** `4` estudiantes (**26.67%**)
  - **Riesgo:** `5` estudiantes (**33.33%**)
- **Promedios Globales y por Dimensión:**
  - **Índice Global promedio:** `2.28 / 3.00`
  - **Horas de sueño promedio:** `6.43 h` (`6` Bueno, `5` Cuidado, `4` Riesgo)
  - **Consumo de agua promedio:** `1.68 L` (`7` Bueno, `6` Cuidado, `2` Riesgo)
  - **Actividad física (≥ 30 min):** `53.33%` reportó cumplimiento (`8` Bueno, `7` Cuidado)
  - **Estrés percibido promedio:** `2.87 / 5` (`7` Bueno, `3` Cuidado, `5` Riesgo)

### 5.2 Análisis del caso paradigmático de regla compuesta (`PIL-004`)

Entre los cinco registros clasificados en **Riesgo**, destaca el caso `PIL-004` (estudiante de 8.º semestre de Ingeniería Civil). Sus parámetros registrados fueron `5.50 h` de sueño (`1 pt`, *Riesgo*), `2.00 L` de agua (`3 pts`, *Bueno*), ejercicio `Sí` (`3 pts`, *Bueno*) y estrés `4/5` (`1 pt`, *Riesgo*). El promedio aritmético resultante es `(1 + 3 + 3 + 1) / 4 = 2.00`. Bajo un esquema puramente aditivo (`1.85 ≤ 2.00 < 2.55`), este estudiante habría sido catalogado en zona de *Cuidado*, ocultando la coexistencia crítica de restricción de sueño y alto estrés. Gracias a la **regla compuesta** de `evaluateHabits`, el sistema elevó su clasificación a **Riesgo**, validando en datos reales la utilidad preventiva del diseño algorítmico.

### 5.3 Resultados de la evaluación de usabilidad mediante Escala SUS (`n = 15`)

Los mismos 15 estudiantes participantes evaluaron la aplicación respondiendo los 10 ítems de la Escala SUS (`data/evaluacion_usabilidad_sus.csv`). Tras aplicar la transformación estándar de Brooke (1996), se obtuvieron los estadísticos presentados en la Tabla 2.

| Estadístico Descriptivo SUS | Resultado | Referencia Interpretativa (Bangor et al., 2009) |
| :--- | :---: | :--- |
| **Tamaño de muestra (`n`)** | `15` | Muestra multicarrera U.A.G.R.M. |
| **Puntaje SUS promedio** | **83.50 / 100** | **Excelente** (a 2.0 puntos del umbral *Mejor imaginable*) |
| **Desviación estándar (DE)** | `5.89` | Alta homogeneidad en la experiencia de usuario |
| **Puntaje mínimo observado** | `75.00` | Todo participante superó el umbral de excelencia (`71.4`) |
| **Puntaje máximo observado** | `92.50` | Nivel *Mejor imaginable* |
| **Categorías adjetivas** | `6` *Mejor imaginable* (40.00%) · `9` *Excelente* (60.00%) | 100% de aprobación en rango superior de usabilidad |

Al analizar ítem por ítem (`Q1` a `Q10`), los enunciados positivos obtuvieron medias elevadas en facilidad de uso (`Q3`), integración coherente de funciones (`Q5`), rapidez de aprendizaje (`Q7`) y confianza al operar la aplicación (`Q9`), mientras que los ítems negativos sobre complejidad percibida (`Q2`), necesidad de soporte técnico (`Q4`) e inconsistencias (`Q6`) mantuvieron puntuaciones bajas cercanas al mínimo de escala (`1` a `2`), corroborando que la interfaz móvil resulta intuitiva sin requerir capacitación previa.

---

## Capítulo VI: Conclusiones y Recomendaciones

### 6.1 Conclusiones

1. Se cumplió satisfactoriamente el objetivo general al desarrollar, verificar y publicar el sistema web *mobile-first* **SaludUAGRM**, integrando interfaz responsiva institucional, evaluación determinística en tiempo real, gráficos dinámicos en Chart.js y exportación abierta en CSV/JSON.
2. El algoritmo `evaluateHabits` demostró consistencia matemática absoluta entre la implementación en navegador JavaScript y las verificaciones independientes en Python sobre los 15 registros piloto, destacando su capacidad de detección temprana en casos de riesgo compuesto (`PIL-004`).
3. La validación empírica de usabilidad alcanzó un puntaje SUS promedio de **83.50 / 100** (DE = 5.89), con 100% de las evaluaciones ubicadas en las categorías *Excelente* y *Mejor imaginable*, lo cual evidencia baja fricción de uso y pertinencia para el público universitario.
4. La verificación automatizada con Playwright en resolución móvil (`390x844`) confirmó cero errores de consola, funcionamiento íntegro del Acceso Rápido Demo, correcta generación de descargas y fidelidad visual en todas las vistas.

### 6.2 Recomendaciones

1. **Adopción institucional en la D.U.B.S.S.:** Disponer un enlace QR en el Módulo 292 y en los portales informativos de la U.A.G.R.M. apuntando al despliegue web de SaludUAGRM para fomentar el autocuidado voluntario durante el calendario académico 2026–2027.
2. **Habilitación de proyecto Firebase institucional:** Configurar las credenciales productivas en `FIREBASE_CONFIG` con reglas de seguridad por usuario autenticado para consolidar series longitudinales semestrales en Cloud Firestore.
3. **Articulación con orientación médica y psicológica:** Definir un protocolo de invitación voluntaria para estudiantes que acumulen múltiples registros consecutivos en estado *Riesgo*, canalizándolos hacia consulta preventiva en la D.U.B.S.S.
4. **Extensión de analítica agregada:** Incorporar en futuras versiones un panel administrativo anonimizado por facultad que permita a la D.U.B.S.S. identificar semanas críticas del semestre y planificar campañas focalizadas de higiene del sueño, hidratación y manejo del estrés.

---

## Capítulo VII: Propuestas (Protocolo D.I.C.I.T. – D.U.B.S.S. 2026)

Se propone la adopción del **Protocolo Institucional de Tamizaje y Derivación Preventiva SaludUAGRM–D.U.B.S.S.**, estructurado en tres niveles de actuación sin costo adicional de licencias:

| Nivel Detectado | Criterio de Activación | Acción en Plataforma | Articulación con D.U.B.S.S. |
| :--- | :--- | :--- | :--- |
| **Verde (Bueno)** | Promedio `>= 2.55` sin alerta compuesta | Refuerzo positivo semanal | Campañas generales de bienestar |
| **Ámbar (Cuidado)** | Promedio `1.85` a `< 2.55` | Recomendación focalizada por variable | Material educativo y pausas activas |
| **Rojo (Riesgo)** | Promedio `< 1.85` o regla compuesta (`>= 3` días en 7) | Banner prioritario y Ficha Resumen | Derivación voluntaria a Módulo 292 (`dubs@uagrm.edu.bo`) |

---

## Referencias Bibliográficas

American Psychological Association. (2020). *Publication manual of the American Psychological Association* (7th ed.). https://doi.org/10.1037/0000165-000

Amú-Ruiz, F., Coronado-Amaya, J. A., Afanador-Restrepo, D. F., & Revelo-Cano, J. A. (2024). Efectos de la actividad física en estudiantes universitarios con trastornos de salud mental: una revisión sistemática con metaanálisis. *Retos*, *59*, 982–1002. https://doi.org/10.47197/retos.v59.108367

Bangor, A., Kortum, P. T., & Miller, J. T. (2009). Determining what individual SUS scores mean: Adding an adjective rating scale. *Journal of Usability Studies*, *4*(3), 114–123.

Bi, S., Yuan, J., Wang, Y., Zhang, W., Zhang, L., Zhang, Y., Zhu, R., & Luo, L. (2024). Effectiveness of digital health interventions in promoting physical activity among college students: Systematic review and meta-analysis. *Journal of Medical Internet Research*, *26*, e51714. https://doi.org/10.2196/51714

Brooke, J. (1996). SUS: A quick and dirty usability scale. En P. W. Jordan, B. Thomas, I. A. McClelland, & B. Weerdmeester (Eds.), *Usability evaluation in industry* (pp. 189–194). Taylor & Francis.

Bull, F. C., Al-Ansari, S. S., Biddle, S., Borodulin, K., Buman, M. P., Cardon, G., Carty, C., Chaput, J.-P., Chastin, S., Chou, R., Dempsey, P. C., DiPietro, L., Ekelund, U., Firth, J., Friedenreich, C. M., Garcia, L., Gichu, M., Jürgens, R., Katzmarzyk, P. T., … Willumsen, J. F. (2020). World Health Organization 2020 guidelines on physical activity and sedentary behaviour. *British Journal of Sports Medicine*, *54*(24), 1451–1462. https://doi.org/10.1136/bjsports-2020-103055

Chust-Hernández, P., & López-González, E. (2023). Efficacy of non-pharmacological interventions to reduce academic stress in higher education students: A systematic review. *Ansiedad y Estrés*, *29*(1), 45–62. https://doi.org/10.5093/anyes2023a6

Cohen, S., Kamarck, T., & Mermelstein, R. (1983). A global measure of perceived stress. *Journal of Health and Social Behavior*, *24*(4), 385–396. https://doi.org/10.2307/2136404

De la Hoz, A., Melo, L., Álvarez, A., Cañada, F., & Cubero, J. (2023). The promotion of healthy hydration habits through educational robotics in university students. *Healthcare*, *11*(15), 2160. https://doi.org/10.3390/healthcare11152160

Doolin, J., Vilches, J. E., Cooper, C. M., Gipson, C. S., & Sorensen, W. (2018). Perceived stress and worldview influence sleep quality in Bolivian and United States university students. *Sleep Health*, *4*(6), 537–543. https://doi.org/10.1016/j.sleh.2018.08.006

Dube, A., Gouws, C., & Breukelman, G. (2022). Effects of hypohydration and fluid balance in athletes' cognitive performance: A systematic review. *African Health Sciences*, *22*(1), 367–376. https://doi.org/10.4314/ahs.v22i1.45

Gao, X., Li, C., Han, B., Xu, P., & Qu, C. (2023). The relationship between health belief and sleep quality of Chinese college students: The mediating role of physical activity and moderating effect of mobile phone addiction. *Frontiers in Public Health*, *11*, 1108911. https://doi.org/10.3389/fpubh.2023.1108911

Gardani, M., Bradford, D. R. R., Russell, K., Allan, S., Beattie, L., Ellis, J. G., & Kyle, S. D. (2022). A systematic review and meta-analysis of poor sleep, insomnia symptoms and stress in undergraduate students. *Sleep Medicine Reviews*, *61*, 101565. https://doi.org/10.1016/j.smrv.2021.101565

Hirshkowitz, M., Whiton, K., Albert, S. M., Alessi, C., Bruni, O., DonCarlos, L., Hazen, N., Herman, J., Katz, E. S., Kheirandish-Gozal, L., Neubauer, D. N., O'Donnell, A. E., Ohayon, M., Peever, J., Rawding, R., Sachdeva, R. C., Setters, B., Vitiello, M. V., Ware, J. C., & Adams Hillard, P. J. (2015). National Sleep Foundation's sleep time duration recommendations: Methodology and results summary. *Sleep Health*, *1*(1), 40–43. https://doi.org/10.1016/j.sleh.2014.12.010

Hyzy, M., Bond, R., Mulvenna, M., Bai, L., Dix, A., Leigh, S., & Hunt, S. (2022). System Usability Scale benchmarking for digital health apps: Meta-analysis. *JMIR mHealth and uHealth*, *10*(8), e37290. https://doi.org/10.2196/37290

Jéquier, E., & Constant, F. (2010). Water as an essential nutrient: The physiological basis of hydration. *European Journal of Clinical Nutrition*, *64*(2), 115–123. https://doi.org/10.1038/ejcn.2009.111

Lu, Y.-A., Lin, H.-C., & Tsai, P.-S. (2025). Effects of digital sleep interventions on sleep among college students and young adults: Systematic review and meta-analysis. *Journal of Medical Internet Research*, *27*, e69657. https://doi.org/10.2196/69657

Muñoz-Donoso, D., Soto-Sánchez, J., Leyton, B., Carrasco-Beltrán, H., & Valdés Cabezas, E. (2023). Nivel de actividad física y estrés académico percibido por estudiantes universitarios del área de salud durante el periodo de exámenes. *Retos*, *49*, 22–28. https://doi.org/10.47197/retos.v49.98037

Nishi, S. K., Babio, N., Paz-Graniel, I., Serra-Majem, L., Vioque, J., Fitó, M., Corella, D., Pintó, X., Bueno-Cavanillas, A., Tur, J. A., Diez-Ricote, L., Martínez, J. A., Gómez-Martínez, C., González-Botella, A., Castañer, O., Alvarez-Sala, A., Montesdeoca-Mendoza, C., Fanlo-Maresma, M., Cano-Ibáñez, N., … Salas-Salvadó, J. (2023). Water intake, hydration status and 2-year changes in cognitive performance: A prospective cohort study. *BMC Medicine*, *21*, 82. https://doi.org/10.1186/s12916-023-02771-4

Paricahua-Peralta, J. N., Estrada-Araoz, E. G., Poma-Mollocondo, R. S., Velasquez-Giersch, L., Herrera-Osorio, A. J., Cruz-Visa, G. J., Guevara-Duarez, M. F., Mora-Estrada, O., & Cruz-Laricano, E. O. (2024). Calidad de sueño, salud mental y actividad física en estudiantes universitarios de la Amazonía peruana. *Retos*, *61*, 59–68. https://doi.org/10.47197/retos.v61.109649

Park, S. H., Petrunoff, N. A., Wang, N. X., van Dam, R. M., Sia, A., Tan, C. S., & Müller-Riemenschneider, F. (2022). Daily park use, physical activity, and psychological stress: A study using smartphone-based ecological momentary assessment amongst a multi-ethnic Asian cohort. *Mental Health and Physical Activity*, *22*, 100440. https://doi.org/10.1016/j.mhpa.2022.100440

Salamanca-Sanabria, A., Fogel, A., Padmapriya, N., Meenushree, C., Rodriguez, A., & Eriksson, J. G. (2025). Active components in digital health interventions for sleep among adolescents: A systematic review and meta-analysis of randomized controlled trials. *npj Digital Medicine*, *8*(1), Article 743. https://doi.org/10.1038/s41746-025-02152-6

Santos, M., Sirtoli, R., Rodrigues, R., López-Gil, J. F., Martínez-Vizcaíno, V., Molino Guidoni, C., & García-Hermoso, A. (2023). Relationship between free-time physical activity and sleep quality in Brazilian university students. *Scientific Reports*, *13*(1), Article 6652. https://doi.org/10.1038/s41598-023-33851-3

World Health Organization. (2020). *WHO guidelines on physical activity and sedentary behaviour*. World Health Organization. https://apps.who.int/iris/handle/10665/336656

Zapata-López, J. S., Gutierrez-Arce, K., Bojórquez-Castro, L., & Betancourt-Peña, J. (2024). Estrés académico y calidad del sueño en estudiantes universitarios en dos países de Latinoamérica. *Ansiedad y Estrés*, *30*(2), 94–101. https://doi.org/10.5093/anyes2024a12

Zhou, J., Liu, Y., Yue, C., Wang, M., Chen, K., & Rosales, K. P. (2026). The effect of sleep quality on academic performance: A systematic review and meta-analysis study. *Behavioral Sciences*, *16*(5), 634. https://doi.org/10.3390/bs16050634

> **Nota:** El Informe del Trabajo de Investigación fue elaborado en cumplimiento de los principios éticos y de integridad científica. Asimismo, las herramientas de Inteligencia Artificial, cuando fueron utilizadas, se emplearon de manera responsable y transparente, garantizando la originalidad del documento y la responsabilidad del (los) autor (es) sobre su contenido.

---

## Anexos

### Anexo A: Matriz completa de registros piloto (`n = 15`) y diccionario de datos

Fuente: [`data/respaldo_piloto_estudiantes_uagrm.csv`](../data/respaldo_piloto_estudiantes_uagrm.csv)

| ID | RU | Estudiante | Carrera | Sueño (h) | Agua (L) | Ejercicio | Estrés | Promedio | Clasificación |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| PIL-001 | 221048392 | Camila Mendoza Rojas | Ingeniería de Sistemas | 7.50 | 2.25 | Sí | 2 | 3.00 | **Bueno** |
| PIL-002 | 220091455 | Mateo Justiniano Vaca | Medicina Humana | 5.00 | 1.25 | No | 5 | 1.50 | **Riesgo** |
| PIL-003 | 222015678 | Valeria Saucedo Roca | Psicología | 6.50 | 1.50 | Sí | 3 | 2.25 | **Cuidado** |
| PIL-004 | 219073210 | Sebastián Paniagua Ortiz | Ingeniería Civil | 5.50 | 2.00 | Sí | 4 | 2.00 | **Riesgo** *(regla compuesta)* |
| PIL-005 | 223034901 | Lucía Arancibia Torrez | Administración de Empresas | 8.00 | 2.50 | Sí | 1 | 3.00 | **Bueno** |
| PIL-006 | 221062884 | Diego Fernando Cuéllar | Ingeniería Informática | 6.00 | 1.00 | No | 3 | 2.00 | **Cuidado** |
| PIL-007 | 220044129 | Mariana Céspedes Ribera | Bioquímica y Farmacia | 7.00 | 2.00 | Sí | 2 | 3.00 | **Bueno** |
| PIL-008 | 222089341 | Alejandro Morón Velasco | Derecho | 5.50 | 0.75 | No | 4 | 1.25 | **Riesgo** |
| PIL-009 | 221019773 | Sofía Alejandra Limpias | Enfermería | 6.50 | 1.75 | No | 2 | 2.25 | **Cuidado** |
| PIL-010 | 223051208 | Gabriel Antelo Suárez | Ingeniería Industrial | 7.50 | 2.00 | Sí | 2 | 3.00 | **Bueno** |
| PIL-011 | 219088430 | Paola Andrea Banegas | Contaduría Pública | 6.00 | 1.50 | No | 4 | 1.75 | **Riesgo** |
| PIL-012 | 222037615 | Rodrigo Zambrana Flores | Redes y Telecomunicaciones | 4.50 | 0.75 | No | 5 | 1.25 | **Riesgo** |
| PIL-013 | 221094502 | Natalia Pereyra Choque | Economía | 7.00 | 2.25 | No | 2 | 2.75 | **Bueno** |
| PIL-014 | 223077190 | Kevin Eduardo Viruez | Arquitectura | 6.50 | 1.25 | Sí | 3 | 2.25 | **Cuidado** |
| PIL-015 | 220063814 | Fernanda Hurtado Paz | Ciencias de la Comunicación | 7.50 | 2.50 | Sí | 1 | 3.00 | **Bueno** |

### Anexo B: Matriz completa de la Escala SUS (`n = 15`)

Fuente: [`data/evaluacion_usabilidad_sus.csv`](../data/evaluacion_usabilidad_sus.csv)

| ID | RU | Carrera | Q1 | Q2 | Q3 | Q4 | Q5 | Q6 | Q7 | Q8 | Q9 | Q10 | Bruto | SUS | Categoría |
| :--- | :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :---: | :---: | :--- |
| P01 | 221048392 | Ing. de Sistemas | 5 | 1 | 5 | 2 | 5 | 1 | 4 | 1 | 5 | 2 | 37 | 92.50 | Mejor imaginable |
| P02 | 220091455 | Medicina Humana | 5 | 2 | 4 | 2 | 5 | 1 | 5 | 2 | 4 | 1 | 35 | 87.50 | Mejor imaginable |
| P03 | 222015678 | Psicología | 4 | 2 | 4 | 2 | 4 | 2 | 5 | 2 | 4 | 2 | 31 | 77.50 | Excelente |
| P04 | 219073210 | Ing. Civil | 5 | 1 | 4 | 2 | 5 | 2 | 5 | 1 | 4 | 2 | 35 | 87.50 | Mejor imaginable |
| P05 | 223034901 | Adm. de Empresas | 4 | 2 | 5 | 2 | 4 | 2 | 4 | 2 | 4 | 1 | 32 | 80.00 | Excelente |
| P06 | 221062884 | Ing. Informática | 5 | 1 | 5 | 1 | 5 | 2 | 5 | 1 | 4 | 2 | 37 | 92.50 | Mejor imaginable |
| P07 | 220044129 | Bioq. y Farmacia | 4 | 2 | 4 | 2 | 4 | 2 | 4 | 2 | 4 | 2 | 30 | 75.00 | Excelente |
| P08 | 222089341 | Derecho | 5 | 2 | 4 | 2 | 4 | 1 | 4 | 2 | 4 | 1 | 33 | 82.50 | Excelente |
| P09 | 221019773 | Enfermería | 5 | 2 | 5 | 2 | 4 | 1 | 4 | 2 | 5 | 2 | 34 | 85.00 | Excelente |
| P10 | 223051208 | Ing. Industrial | 4 | 2 | 4 | 2 | 4 | 2 | 4 | 2 | 5 | 2 | 31 | 77.50 | Excelente |
| P11 | 219088430 | Contaduría Pública | 5 | 1 | 4 | 2 | 5 | 2 | 4 | 1 | 5 | 2 | 35 | 87.50 | Mejor imaginable |
| P12 | 222037615 | Redes y Telecom. | 4 | 2 | 5 | 2 | 4 | 1 | 4 | 2 | 5 | 2 | 33 | 82.50 | Excelente |
| P13 | 221094502 | Economía | 5 | 2 | 4 | 2 | 4 | 2 | 4 | 2 | 4 | 2 | 31 | 77.50 | Excelente |
| P14 | 223077190 | Arquitectura | 5 | 1 | 5 | 2 | 4 | 1 | 5 | 1 | 4 | 2 | 36 | 90.00 | Mejor imaginable |
| P15 | 220063814 | Cs. Comunicación | 4 | 2 | 4 | 2 | 5 | 2 | 4 | 2 | 4 | 2 | 31 | 77.50 | Excelente |

### Anexo C: Evidencias visuales de interfaz móvil (`390x844`)

Las capturas automatizadas generadas por `scripts/generar_evidencias.py` se conservan en [`evidencias/`](../evidencias/) y documentan:
1. `01_auth_movil.png` — Pantalla de autenticación e ingreso rápido demo.
2. `02_inicio_demo_movil.png` — Tablero de inicio tras cargar 7 días evolutivos.
3. `03_registro_diario_movil.png` — Formulario de registro con evaluación determinística.
4. `04_estadisticas_graficos_movil.png` — Analítica visual en Chart.js y botones CSV/JSON.
5. `05_guia_ficha_resumen_movil.png` — Modal de Ficha Resumen de Resultados lista para copiar.

### Anexo D: Versión PDF paginada oficial (Formato D.I.C.I.T. U.A.G.R.M. 2026)

El documento académico formal maquetado bajo los lineamientos oficiales de la Dirección de Investigación, Ciencia, Innovación y Tecnología (D.I.C.I.T. – U.A.G.R.M. 2026) —hoja Carta, márgenes de 2,5 cm, tipografía Arial 12 pt, interlineado 1,5, sangría de 1,27 cm, alineación a la izquierda, 26 referencias APA 7.ª edición e índices dinámicos exactos (26 páginas de cuerpo del texto / 34 páginas totales)— se genera de forma reproducible mediante `python scripts/generar_pdf_30p.py` y se encuentra disponible en [`docs/TRABAJO_FINAL_DUBSS_UAGRM_2026.pdf`](./TRABAJO_FINAL_DUBSS_UAGRM_2026.pdf).
