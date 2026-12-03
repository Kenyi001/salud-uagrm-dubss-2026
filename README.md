# SaludUAGRM — Sistema Web de Seguimiento de Hábitos de Salud Estudiantil

**Dirección Universitaria de Bienestar Social y Salud (D.U.B.S.S.) · Universidad Autónoma "Gabriel René Moreno" (U.A.G.R.M.) · Gestión 2026**  
**Autora:** Ariane Somoza  
**Sitio en Producción (Vercel):** https://salud-uagrm-dubss-2026.vercel.app/  
**Sitio Alternativo (GitHub Pages):** https://kenyi001.github.io/salud-uagrm-dubss-2026/

Plataforma web *mobile-first*, autocontenida y responsiva diseñada para el registro diario, evaluación determinística y seguimiento preventivo de hábitos de salud en estudiantes universitarios (sueño, hidratación, ejercicio físico y estrés percibido).

---

## Estructura del Repositorio

```text
├── index.html                                  # Aplicación web completa (SPA autocontenida, mobile-first)
├── README.md                                   # Documentación técnica del repositorio
├── docs/
│   ├── TRABAJO_FINAL_DUBSS_UAGRM_2026.md       # Informe Final institucional (APA 7.ª ed., piloto n=15 y SUS)
│   ├── TRABAJO_FINAL_DUBSS_UAGRM_2026.pdf      # Informe Final clásico U.A.G.R.M. / D.I.C.I.T. (25 págs. cuerpo / 33 totales)
│   └── assets/
│       ├── escudo_uagrm.png                    # Escudo ovalado oficial U.A.G.R.M. para carátula
│       └── uagrm_logo.png                      # Logotipo institucional U.A.G.R.M.
├── data/
│   ├── respaldo_piloto_estudiantes_uagrm.csv   # Dataset piloto UTF-8 (15 registros de estudiantes UAGRM)
│   ├── evaluacion_usabilidad_sus.csv           # Matriz de 10 ítems SUS (n=15, promedio 83.50/100)
│   └── muestra_exportacion_sistema.json        # Respaldo JSON consolidado del sistema y métricas piloto
├── scripts/
│   ├── generar_evidencias.py                   # Verificación de CSV/JSON, lógica evaluateHabits y capturas móviles
│   └── generar_pdf_30p.py                      # Generador DICIT-UAGRM 2026 en dos pasadas (índices exactos)
└── evidencias/                                 # Capturas móviles automatizadas (390x844) generadas por Playwright
```

---

## Características Técnicas de `index.html`

- **Identidad visual U.A.G.R.M. / D.U.B.S.S.:** Paleta institucional (`#0F294A` azul marino, `#C8102E` rojo institucional, `#0D9488` verde salud preventiva, `#F4F7FB` fondo claro), tipografías `Sora` e `Inter`, Tailwind CSS vía CDN, iconos `Lucide` y gráficos dinámicos `Chart.js`.
- **Navegación adaptativa:** Barra superior fija en escritorio y barra de navegación inferior táctil fija en móviles con cuatro vistas: `Inicio`, `Registro Diario`, `Estadísticas` y `Guía e Informe`.
- **Autenticación e inicio inmediato:** Inicio de sesión, registro estudiantil con selector de carreras U.A.G.R.M. y Registro Universitario, más botón **Acceso Rápido Demo (Con datos precargados)** con 7 días evolutivos.
- **Persistencia híbrida:** Integración preparada para Firebase Auth + Cloud Firestore con fallback resiliente automático en `localStorage` y memoria cuando no se configuran credenciales en la nube.
- **Exportación e informe:** Descarga directa en `.csv` (UTF-8 con BOM compatible con Excel) y `.json`, además de modal con **Ficha Resumen de Resultados** lista para copiar al portapapeles.

---

## Algoritmo Determinístico `evaluateHabits`

Cada variable se puntúa en una escala de 1 a 3 puntos:

| Variable | Riesgo (1 pt) | Cuidado (2 pts) | Bueno (3 pts) |
| :--- | :---: | :---: | :---: |
| **Sueño nocturno** | `< 6.0 h` | `6.0 h a < 7.0 h` | `≥ 7.0 h` |
| **Consumo de agua** | `< 1.0 L` | `1.0 L a < 2.0 L` | `≥ 2.0 L` |
| **Ejercicio físico** | — | `No` | `Sí` |
| **Estrés percibido (1–5)** | `4 a 5` | `3` | `1 a 2` |

**Clasificación Global (promedio de las 4 dimensiones, rango `1.00` a `3.00`):**
- **Riesgo:** si `promedio < 1.85` **o** `(sueño == Riesgo && estrés == Riesgo)`.
- **Bueno:** si `promedio >= 2.55` (sin alerta compuesta).
- **Cuidado:** si `1.85 <= promedio < 2.55` (sin alerta compuesta).

---

## Resumen de Validación Piloto (`n = 15`) y Usabilidad (SUS)

- **Distribución piloto (`n = 15`):** `6` Bueno (40.00%), `4` Cuidado (26.67%), `5` Riesgo (33.33%).
- **Promedios piloto:** Índice global `2.28 / 3.00` · Sueño `6.43 h` · Agua `1.68 L` · Estrés `2.87 / 5` · Ejercicio `53.33%`.
- **Escala SUS (`n = 15`):** Puntaje promedio **83.50 / 100** (DE = 5.89; rango `75.00–92.50`), categoría *Excelente / Mejor imaginable*.

---

## Ejecución Local y Verificación Automatizada

1. Levantar un servidor HTTP local en la raíz del proyecto:
   ```bash
   python -m http.server 8080
   ```
   O alternativamente con Node.js:
   ```bash
   npx serve -l 8080 .
   ```
2. Ejecutar el script de auditoría de datos, verificación móvil (`390x844`) y generación de capturas:
   ```bash
   python scripts/generar_evidencias.py
   ```
3. Regenerar el Informe Final oficial en PDF bajo formato **D.I.C.I.T. U.A.G.R.M. 2026** (Arial 12 pt, interlineado 1.5, márgenes 2.5 cm, sangría 1.27 cm, alineación izquierda, 26 referencias APA 7.ª ed., índices con paginación automática):
   ```bash
   python scripts/generar_pdf_30p.py
   ```

---

## Publicación en GitHub y GitHub Pages

```bash
git init
git add .
git commit -m "Release v1.0: Plataforma SaludUAGRM y Documentacion Final DUBSS 2026"
git branch -M main
git remote add origin https://github.com/<tu-usuario>/<tu-repositorio>.git
git push -u origin main
```

Para activar **GitHub Pages**, ir a **Settings → Pages → Build and deployment → Source: Deploy from a branch**, seleccionar la rama `main` y la carpeta `/ (root)`.
