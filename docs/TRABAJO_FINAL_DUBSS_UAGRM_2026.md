<div align="center">

# UNIVERSIDAD AUTÓNOMA "GABRIEL RENÉ MORENO"
## DIRECCIÓN UNIVERSITARIA DE BIENESTAR SOCIAL Y SALUD (D.U.B.S.S.)

---

### INFORME FINAL DE PROYECTO DE DESARROLLO TECNOLÓGICO Y BIENESTAR PREVENTIVO

# **SaludUAGRM — Sistema Web de Seguimiento de Hábitos de Salud Estudiantil**

**Autora:** Ariane Somoza  
**Unidad Receptora:** Dirección Universitaria de Bienestar Social y Salud (D.U.B.S.S.)  
**Sede:** Ciudad Universitaria, Santa Cruz de la Sierra, Bolivia  
**Gestión:** 2026  

---

</div>

## Resumen

El presente informe final documenta el diseño, desarrollo, despliegue y validación piloto del sistema web **SaludUAGRM**, orientado al seguimiento preventivo de hábitos de salud en estudiantes de la Universidad Autónoma "Gabriel René Moreno" (U.A.G.R.M.), en coordinación operativa con la Dirección Universitaria de Bienestar Social y Salud (D.U.B.S.S.) durante la gestión 2026. La problemática abordada radica en la ausencia de herramientas digitales accesibles, rápidas y estandarizadas que permitan a los universitarios monitorear indicadores cotidianos críticos —descanso nocturno, hidratación, actividad física y estrés académico percibido— y generar alertas tempranas antes de que el deterioro conductual afecte su desempeño académico o salud integral.

Desde el enfoque de ingeniería web *mobile-first*, se implementó una aplicación web autocontenida en HTML5, Tailwind CSS, JavaScript ES6+, Chart.js y Lucide Icons, con integración preparada para Firebase Authentication y Cloud Firestore junto con un mecanismo de respaldo resiliente local. El núcleo analítico se basa en la función determinística `evaluateHabits`, la cual pondera cuatro variables en escala de 1 a 3 puntos e incorpora una regla de alerta compuesta cuando concurren sueño insuficiente y estrés elevado. Durante el periodo mayo–noviembre de 2026 se ejecutó el ciclo completo de desarrollo y una prueba piloto con una muestra de `n = 15` estudiantes de nueve carreras de la U.A.G.R.M. Los resultados muestran un índice global de bienestar promedio de `2.28 / 3.00`, con 40.00% de registros en estado *Bueno*, 26.67% en *Cuidado* y 33.33% en *Riesgo*. La evaluación de usabilidad mediante la Escala de Usabilidad del Sistema (SUS) arrojó un puntaje promedio de **83.50 / 100** (DE = 5.89), ubicado en el rango *Excelente / Mejor imaginable*, confirmando la pertinencia técnica y operativa de la plataforma para su adopción institucional.

**Palabras clave:** bienestar estudiantil, hábitos de salud, sistema web *mobile-first*, usabilidad SUS, U.A.G.R.M., D.U.B.S.S.

---

## Abstract

This final report documents the design, software development, deployment, and pilot validation of **SaludUAGRM**, a web-based student health habit tracking system conceived for the University Directorate of Social Welfare and Health (D.U.B.S.S.) at the Universidad Autónoma "Gabriel René Moreno" (U.A.G.R.M.) during the 2026 academic year. University students frequently experience sleep deprivation, inadequate hydration, sedentary routines, and heightened perceived academic stress, yet lack lightweight digital tools capable of providing immediate, standardized preventive feedback.

Using a mobile-first web architecture, the platform was built as a self-contained single-page application utilizing HTML5, Tailwind CSS, vanilla JavaScript, Chart.js, and Lucide Icons, paired with Firebase Authentication and Cloud Firestore integration plus a resilient local fallback store. At its core lies the deterministic classification algorithm `evaluateHabits`, which scores sleep duration, daily water intake, physical exercise, and perceived stress on a 1-to-3 scale and enforces a compound risk rule when sleep deficiency and high stress co-occur. Between May and November 2026, iterative development and a pilot validation study (`n = 15` U.A.G.R.M. students across nine undergraduate programs) were completed. Pilot findings yielded a mean global wellness index of `2.28 / 3.00` (40.00% *Good*, 26.67% *Caution*, and 33.33% *Risk*). System usability assessed via the System Usability Scale (SUS) achieved a mean score of **83.50 / 100** (SD = 5.89), corresponding to *Excellent / Best Imaginable* usability and demonstrating strong readiness for institutional adoption.

**Keywords:** student wellness, preventive health tracking, mobile-first web application, System Usability Scale, U.A.G.R.M.

---

## 1. Introducción

### 1.1 Planteamiento del problema

La transición hacia la vida universitaria y la carga académica sostenida en carreras de alta exigencia teórica y práctica exponen al estudiantado a alteraciones frecuentes en sus rutinas de autocuidado. En el contexto de la Universidad Autónoma "Gabriel René Moreno" (U.A.G.R.M.), en Santa Cruz de la Sierra, los periodos de evaluaciones parciales, prácticas clínicas, entregas de proyectos y jornadas laborales paralelas suelen traducirse en restricción crónica del sueño, bajo consumo de agua, reducción de la actividad física y picos de estrés percibido.

La Dirección Universitaria de Bienestar Social y Salud (D.U.B.S.S.), ubicada en el Campus Central (Módulo 292), brinda servicios médicos, psicológicos y socioeconómicos a la comunidad estudiantil; no obstante, la detección oportuna de hábitos de riesgo suele producirse únicamente cuando el estudiante acude de manera reactiva a consulta o enfrenta dificultades académicas manifiestas. La carencia de un sistema digital liviano de autoseguimiento diario dificulta tanto la autorregulación individual del estudiante como la generación de registros estructurados para el acompañamiento preventivo.

### 1.2 Justificación institucional y tecnológica

El desarrollo de **SaludUAGRM** responde a la necesidad de dotar a la D.U.B.S.S. y al estudiantado de una herramienta preventiva accesible desde cualquier teléfono inteligente sin requerir instalación nativa compleja ni consumo elevado de datos. Su arquitectura *mobile-first*, con respaldo exportable en formatos abiertos (`.csv` UTF-8 con BOM y `.json`), facilita la portabilidad de datos clínicos preventivos, mientras que su lógica determinística garantiza transparencia, trazabilidad y reproducibilidad en cada clasificación generada.

### 1.3 Objetivos

#### Objetivo general
Desarrollar, documentar y validar un sistema web *mobile-first* denominado **SaludUAGRM** para el seguimiento diario y la evaluación preventiva de hábitos de sueño, hidratación, ejercicio físico y estrés percibido en estudiantes de la U.A.G.R.M., orientado a fortalecer las acciones de la D.U.B.S.S. en la gestión 2026.

#### Objetivos específicos
1. Diseñar una interfaz web responsiva *mobile-first* alineada con la identidad visual institucional de la U.A.G.R.M. y optimizada para la interacción táctil en dispositivos móviles.
2. Implementar el algoritmo determinístico `evaluateHabits` para ponderar cuatro dimensiones conductuales y detectar alertas simples y compuestas de riesgo preventivo.
3. Integrar módulos de autenticación, modo demostración inmediato, visualización estadística longitudinal mediante Chart.js y exportación de respaldos en CSV y JSON.
4. Validar la integridad funcional y la usabilidad de la plataforma con una muestra piloto de `n = 15` estudiantes de la U.A.G.R.M. mediante la Escala de Usabilidad del Sistema (SUS).

---

## 2. Marco Teórico

### 2.1 Salud preventiva universitaria y determinantes conductuales

El bienestar estudiantil en la educación superior depende de la interacción cotidiana de factores fisiológicos, conductuales y psicosociales. Entre los pilares fisiológicos básicos destaca la duración del sueño nocturno. De acuerdo con el panel multidisciplinario de la National Sleep Foundation liderado por Hirshkowitz et al. (2015), el rango recomendado de sueño para adultos jóvenes (18 a 25 años) y adultos (26 a 64 años) se sitúa entre **7 y 9 horas diarias**, advirtiendo que dormir de manera habitual por debajo de las 6 horas compromete las funciones ejecutivas, la consolidación de la memoria y la regulación emocional. Este criterio sustenta el umbral adoptado por SaludUAGRM (`< 6.0 h` como *Riesgo*, `6.0 a 6.5 h` como *Cuidado* y `≥ 7.0 h` como *Bueno*).

En cuanto al equilibrio hídrico, Jéquier y Constant (2010) demuestran que el agua constituye un nutriente esencial cuya ingesta insuficiente afecta la termorregulación, la capacidad de concentración y el estado de alerta cognitiva, especialmente relevante en climas cálidos como el de Santa Cruz de la Sierra. En concordancia con los requerimientos diarios de hidratación mediante líquidos directos, SaludUAGRM parametriza como estado *Bueno* una ingesta `≥ 2.0 L`, *Cuidado* entre `1.0 L y 1.75 L`, y *Riesgo* cuando el consumo es inferior a `1.0 L`.

Respecto a la actividad física, la Organización Mundial de la Salud (World Health Organization, 2020) y el consenso científico publicado por Bull et al. (2020) establecen que las personas adultas deben acumular entre 150 y 300 minutos semanales de actividad física aeróbica de intensidad moderada (equivalente aproximado a al menos 30 minutos diarios durante la mayoría de los días de la semana) para reducir riesgos metabólicos y mejorar la salud mental. Bajo un enfoque de adherencia cotidiana simplificada, el registro binario diario (`Sí` ≥ 30 minutos = 3 puntos; `No` = 2 puntos) incentiva el movimiento sin penalizar severamente los días de descanso activo.

Finalmente, el estrés académico percibido refleja el grado en que los estudiantes valoran las demandas universitarias como impredecibles, incontrolables o sobrecargadas (Cohen et al., 1983). Cuando niveles altos de estrés percibido (`4–5` en escala Likert de 5 puntos) coinciden con privación de sueño (`< 6.0 h`), el riesgo psicosocial se potencia de manera sinérgica, lo cual justifica la incorporación de una regla compuesta de alerta prioritaria dentro del motor evaluativo.

### 2.2 Usabilidad en aplicaciones de salud digital y Escala SUS

La adopción efectiva de sistemas web orientados al autocuidado depende críticamente de su facilidad de uso percibida y baja fricción cognitiva. Para evaluar cuantitativamente este atributo se emplea la **System Usability Scale (SUS)** desarrollada por Brooke (1996), compuesta por diez ítems en escala Likert de 1 a 5 que alternan enunciados positivos (ítems impares) y negativos (ítems pares), generando un puntaje normalizado de 0 a 100.

Para interpretar el significado cualitativo de los puntajes obtenidos, Bangor et al. (2009) validaron una escala adjetiva asociada al puntaje SUS, estableciendo que valores entre **71.4 y 85.4** corresponden a una usabilidad **Excelente**, mientras que puntajes superiores a **85.5** alcanzan la categoría **Mejor imaginable**. Este marco de referencia permite evaluar objetivamente si SaludUAGRM resulta comprensible y ágil para estudiantes de diversas facultades.

---

## 3. Marco Metodológico

### 3.1 Enfoque, diseño e ingeniería del sistema

El proyecto adoptó una metodología aplicada de desarrollo tecnológico iterativo con validación empírica descriptiva transversal en fase piloto. La solución se estructuró bajo el paradigma *mobile-first* utilizando tecnologías web estándar de acceso universal sin compilación obligatoria:

- **Capa de presentación:** HTML5 semántico, Tailwind CSS con paleta institucional U.A.G.R.M. (`#0F294A` azul marino, `#C8102E` rojo institucional, `#0D9488` verde salud preventiva, `#F4F7FB` fondo claro), tipografías *Sora* e *Inter*, e iconografía vectorial *Lucide*.
- **Capa de visualización:** Biblioteca *Chart.js v4* para gráficos responsivos de evolución temporal y distribución de estados.
- **Capa de lógica de negocio:** Motor determinístico puro `evaluateHabits` implementado en JavaScript ES6+ con actualización reactiva en tiempo real dentro del formulario.
- **Capa de persistencia híbrida:** Integración con *Firebase Authentication* y *Cloud Firestore* provista de mecanismo de respaldo resiliente en almacenamiento local (`localStorage` con respaldo en memoria), lo que garantiza continuidad operativa incluso sin conexión o en modo demostración.

### 3.2 Especificación formal del algoritmo `evaluateHabits`

Cada registro diario recibe cuatro entradas: `sleepHours` (horas de sueño), `waterLiters` (litros de agua), `exercise` (`Si` / `No`) y `stressLevel` (entero de `1` a `5`). Las puntuaciones parciales se asignan según la Tabla 1.

| Dimensión | Riesgo (1 pt) | Cuidado (2 pts) | Bueno (3 pts) |
| :--- | :---: | :---: | :---: |
| **Sueño nocturno** | `< 6.0 h` | `6.0 h a < 7.0 h` | `≥ 7.0 h` |
| **Consumo de agua** | `< 1.0 L` | `1.0 L a < 2.0 L` | `≥ 2.0 L` |
| **Ejercicio físico** | — | `No` | `Sí` |
| **Estrés percibido (1–5)** | `4 a 5` | `3` | `1 a 2` |

El promedio global $P \in [1.00, 3.00]$ se calcula como la media aritmética de las cuatro puntuaciones:

$$P = \frac{p_{\text{sueño}} + p_{\text{agua}} + p_{\text{ejercicio}} + p_{\text{estrés}}}{4}$$

La clasificación global sigue estrictamente la regla determinística:

- **Riesgo:** si $P < 1.85$ **o** $(\text{estado}_{\text{sueño}} = \text{Riesgo} \land \text{estado}_{\text{estrés}} = \text{Riesgo})$.
- **Bueno:** si no aplica la condición de riesgo y $P \ge 2.55$.
- **Cuidado:** en el intervalo restante $(1.85 \le P < 2.55)$ sin regla compuesta activa.

### 3.3 Población, muestra piloto e instrumentos

La validación piloto se llevó a cabo en noviembre de 2026 con una muestra no probabilística por conveniencia de `n = 15` estudiantes regulares de la U.A.G.R.M. pertenecientes a ocho unidades facultativas (FICCT, Ciencias de la Salud Humana, FICET, FCEE, Humanidades, Ciencias Jurídicas, Contaduría Pública y Ciencias del Hábitat). Cada participante registró su jornada diaria de hábitos en la aplicación (`data/respaldo_piloto_estudiantes_uagrm.csv`) y completó posteriormente el cuestionario SUS de 10 ítems (`data/evaluacion_usabilidad_sus.csv`).

---

## 4. Resumen Mensual de Ejecución (Mayo – Noviembre 2026)

La Tabla 2 sintetiza el cronograma ejecutado durante los siete meses de desarrollo e investigación en la gestión 2026.

| Mes (2026) | Fase del Proyecto | Actividades Principales Ejecutadas | Entregable / Hito Verificado |
| :--- | :--- | :--- | :--- |
| **Mayo** | Diagnóstico y Requisitos | Relevamiento de necesidades preventivas en el entorno D.U.B.S.S.; definición de las cuatro variables de autocuidado y revisión de guías clínicas OMS/NSF. | Documento de alcance y matriz inicial de umbrales. |
| **Junio** | Arquitectura y Prototipado UI/UX | Diseño del sistema de navegación táctil inferior *mobile-first*, paleta institucional U.A.G.R.M. y flujos de autenticación con acceso demo. | Prototipo estructural de 4 vistas (`Inicio`, `Registro`, `Estadísticas`, `Guía`). |
| **Julio** | Motor Algorítmico y Lógica | Formalización matemática de `evaluateHabits`, implementación de la regla compuesta sueño–estrés y pruebas unitarias de fronteras. | Módulo determinístico validado sin brechas numéricas. |
| **Agosto** | Persistencia y Analítica Visual | Integración de Firebase Auth/Firestore con fallback resiliente local; incorporación de gráficos dinámicos con Chart.js. | Panel evolutivo funcional con gráficos de línea y dona. |
| **Septiembre** | Exportación e Interoperabilidad | Desarrollo de generadores de descarga `.csv` (UTF-8 con BOM para Excel) y `.json`, además del modal de Ficha Resumen copiable. | Módulos de respaldo de datos operativos en navegador móvil. |
| **Octubre** | Pruebas QA y Refinamiento | Pruebas de responsividad en resolución móvil (`390x844`), optimización de contraste y verificación de consola libre de errores. | Versión candidata `v1.0-rc` verificada en servidor local. |
| **Noviembre** | Validación Piloto y Cierre | Aplicación piloto con `n = 15` estudiantes U.A.G.R.M., levantamiento de encuesta SUS (`83.50/100`) y redacción del informe final. | Repositorio completo, datasets validados e Informe Final 2026. |

---

## 5. Resultados de Validación Piloto (`n = 15`) y Escala SUS

### 5.1 Perfil de hábitos de la muestra piloto

El análisis cuantitativo del conjunto de datos piloto (`data/respaldo_piloto_estudiantes_uagrm.csv`) arrojó los siguientes indicadores consolidados para los 15 estudiantes evaluados:

- **Distribución de Clasificación Global:**
  - **Bueno:** `6` estudiantes (**40.00%**)
  - **Cuidado:** `4` estudiantes (**26.67%**)
  - **Riesgo:** `5` estudiantes (**33.33%**)
- **Promedios por dimensión:**
  - **Índice Global promedio:** `2.28 / 3.00`
  - **Horas de sueño promedio:** `6.43 h` (6 en *Bueno*, 5 en *Cuidado*, 4 en *Riesgo*)
  - **Consumo de agua promedio:** `1.68 L` (7 en *Bueno*, 6 en *Cuidado*, 2 en *Riesgo*)
  - **Actividad física:** `53.33%` reportó realizar ≥ 30 minutos (`8` *Bueno*, `7` *Cuidado*)
  - **Nivel de estrés promedio:** `2.87 / 5` (7 en *Bueno*, 3 en *Cuidado*, 5 en *Riesgo*)

Un hallazgo metodológico relevante se observó en el registro `PIL-004` (estudiante de Ingeniería Civil): pese a registrar un consumo hídrico de `2.00 L` (3 pts) y ejercicio `Sí` (3 pts), su sueño de `5.5 h` (1 pt) y nivel de estrés `4` (1 pt) generaron un promedio aritmético de `2.00` (que por sí solo correspondería a *Cuidado*), pero la **regla compuesta de seguridad** lo clasificó correctamente como **Riesgo**, evidenciando la sensibilidad preventiva del algoritmo frente al agotamiento académico.

### 5.2 Resultados de usabilidad mediante Escala SUS (`n = 15`)

El procesamiento exacto de la matriz de 10 ítems (`data/evaluacion_usabilidad_sus.csv`) conforme a la fórmula estándar de Brooke (1996) —donde los ítems impares aportan $(\text{valor} - 1)$ y los pares $(5 - \text{valor})$, multiplicando la suma por $2.5$— produjo los siguientes resultados:

| Indicador Estadístico SUS | Valor Obtenido | Interpretación (Bangor et al., 2009) |
| :--- | :---: | :--- |
| **Tamaño de muestra (`n`)** | 15 estudiantes | Validación piloto representativa multicarrera |
| **Puntaje SUS promedio** | **83.50 / 100** | **Excelente** (próximo al umbral 85.5 de *Mejor imaginable*) |
| **Desviación estándar (DE)** | 5.89 | Baja dispersión; experiencia consistente entre usuarios |
| **Puntaje mínimo observado** | 75.00 | Incluso el valor mínimo se ubica en rango *Excelente* |
| **Puntaje máximo observado** | 92.50 | Nivel superior de aceptación y fluidez |
| **Distribución categórica** | 6 *Mejor imaginable* (40.00%) · 9 *Excelente* (60.00%) | 100% de los participantes calificó el sistema como *Excelente* o superior |

---

## 6. Conclusiones

1. **Pertinencia funcional y técnica:** Se construyó exitosamente la plataforma web *mobile-first* **SaludUAGRM**, cumpliendo íntegramente con la arquitectura autocontenida, la identidad institucional de la U.A.G.R.M. y una experiencia fluida tanto en dispositivos móviles (`390x844`) como en navegadores de escritorio.
2. **Precisión del modelo determinístico:** La función `evaluateHabits` demostró consistencia matemática del 100% frente a los umbrales definidos, logrando identificar oportunamente casos de riesgo latente mediante la regla compuesta de sueño y estrés incluso cuando otras dimensiones compensan el promedio numérico.
3. **Alta aceptación estudiantil:** El puntaje promedio de **83.50 / 100** en la escala SUS valida que la interfaz táctil, el acceso rápido demo y los gráficos evolutivos resultan intuitivos, rápidos de aprender y adecuados para el uso cotidiano universitario.
4. **Trazabilidad e interoperabilidad:** La exportación en `.csv` (UTF-8 con BOM) y `.json`, sumada al módulo de Ficha Resumen copiable, habilita a la D.U.B.S.S. para resguardar, auditar y consolidar información preventiva sin dependencia de software propietario.

---

## 7. Recomendaciones

1. **Despliegue institucional progresivo en la D.U.B.S.S.:** Habilitar una instancia productiva conectada a Firebase Auth/Cloud Firestore con reglas de seguridad por Registro Universitario e integrar un enlace directo desde los canales informativos del Módulo 292 y la plataforma estudiantil.
2. **Protocolo de derivación temprana:** Establecer un flujo de orientación voluntaria para que los estudiantes que acumulen tres o más días consecutivos en clasificación *Riesgo* reciban invitación directa a consulta preventiva médica o psicológica en la D.U.B.S.S.
3. **Ampliación longitudinal y nuevas métricas:** En futuras versiones, incorporar recordatorios configurables de hidratación y pausas activas, así como reportes agregados anónimos por facultad para orientar campañas semestrales de salud estudiantil.

---

## 8. Referencias Bibliográficas

Bangor, A., Kortum, P. T., & Miller, J. T. (2009). Determining what individual SUS scores mean: Adding an adjective rating scale. *Journal of Usability Studies*, *4*(3), 114–123.

Brooke, J. (1996). SUS: A quick and dirty usability scale. En P. W. Jordan, B. Thomas, I. A. McClelland, & B. Weerdmeester (Eds.), *Usability evaluation in industry* (pp. 189–194). Taylor & Francis.

Bull, F. C., Al-Ansari, S. S., Biddle, S., Borodulin, K., Buman, M. P., Cardon, G., Carty, C., Chaput, J.-P., Chastin, S., Chou, R., Dempsey, P. C., DiPietro, L., Ekelund, U., Firth, J., Friedenreich, C. M., Garcia, L., Gichu, M., Jürgens, R., Katzmarzyk, P. T., … Willumsen, J. F. (2020). World Health Organization 2020 guidelines on physical activity and sedentary behaviour. *British Journal of Sports Medicine*, *54*(24), 1451–1462. https://doi.org/10.1136/bjsports-2020-103055

Cohen, S., Kamarck, T., & Mermelstein, R. (1983). A global measure of perceived stress. *Journal of Health and Social Behavior*, *24*(4), 385–396. https://doi.org/10.2307/2136404

Hirshkowitz, M., Whiton, K., Albert, S. M., Alessi, C., Bruni, O., DonCarlos, L., Hazen, N., Herman, J., Katz, E. S., Kheirandish-Gozal, L., Neubauer, D. N., O'Donnell, A. E., Ohayon, M., Peever, J., Rawding, R., Sachdeva, R. C., Setters, B., Vitiello, M. V., Ware, J. C., & Adams Hillard, P. J. (2015). National Sleep Foundation's sleep time duration recommendations: Methodology and results summary. *Sleep Health*, *1*(1), 40–43. https://doi.org/10.1016/j.sleh.2014.12.010

Jéquier, E., & Constant, F. (2010). Water as an essential nutrient: The physiological basis of hydration. *European Journal of Clinical Nutrition*, *64*(2), 115–123. https://doi.org/10.1038/ejcn.2009.111

World Health Organization. (2020). *WHO guidelines on physical activity and sedentary behaviour*. World Health Organization. https://apps.who.int/iris/handle/10665/336656

---

## 9. Anexos

### Anexo A: Matriz completa de registros piloto (`n = 15`)

Fuente verificada: [`data/respaldo_piloto_estudiantes_uagrm.csv`](../data/respaldo_piloto_estudiantes_uagrm.csv)

| ID | RU | Estudiante | Carrera | Sueño (h) | Agua (L) | Ejercicio | Estrés | Promedio | Clasificación |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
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

### Anexo B: Resultados individuales de la Escala SUS (`n = 15`)

Fuente verificada: [`data/evaluacion_usabilidad_sus.csv`](../data/evaluacion_usabilidad_sus.csv)

| Participante | RU | Carrera | Puntaje Bruto (0–40) | Puntaje SUS (0–100) | Categoría Adjetiva |
| :--- | :--- | :--- | :---: | :---: | :--- |
| P01 | 221048392 | Ingeniería de Sistemas | 37 | 92.50 | Mejor imaginable |
| P02 | 220091455 | Medicina Humana | 35 | 87.50 | Mejor imaginable |
| P03 | 222015678 | Psicología | 31 | 77.50 | Excelente |
| P04 | 219073210 | Ingeniería Civil | 35 | 87.50 | Mejor imaginable |
| P05 | 223034901 | Administración de Empresas | 32 | 80.00 | Excelente |
| P06 | 221062884 | Ingeniería Informática | 37 | 92.50 | Mejor imaginable |
| P07 | 220044129 | Bioquímica y Farmacia | 30 | 75.00 | Excelente |
| P08 | 222089341 | Derecho | 33 | 82.50 | Excelente |
| P09 | 221019773 | Enfermería | 34 | 85.00 | Excelente |
| P10 | 223051208 | Ingeniería Industrial | 31 | 77.50 | Excelente |
| P11 | 219088430 | Contaduría Pública | 35 | 87.50 | Mejor imaginable |
| P12 | 222037615 | Redes y Telecomunicaciones | 33 | 82.50 | Excelente |
| P13 | 221094502 | Economía | 31 | 77.50 | Excelente |
| P14 | 223077190 | Arquitectura | 36 | 90.00 | Mejor imaginable |
| P15 | 220063814 | Ciencias de la Comunicación | 31 | 77.50 | Excelente |
| **Promedio** | — | **n = 15** | **33.40** | **83.50** | **Excelente / Mejor imaginable** |

### Anexo C: Evidencias automatizadas de interfaz móvil (`390x844`)

Las capturas automatizadas generadas mediante `scripts/generar_evidencias.py` se almacenan en el directorio `evidencias/`, validando la vista de autenticación, el panel de inicio tras el Acceso Rápido Demo, el formulario de registro diario con previsualización determinística, los gráficos de Chart.js en estadísticas y el modal de Ficha Resumen de Resultados.
