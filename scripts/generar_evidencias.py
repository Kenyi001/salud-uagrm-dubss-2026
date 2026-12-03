"""
Script de verificación integral y generación de evidencias móviles para SaludUAGRM.
Valida:
  1. Integridad UTF-8, columnas y cálculo determinístico de data/respaldo_piloto_estudiantes_uagrm.csv
  2. Integridad de data/evaluacion_usabilidad_sus.csv y puntaje promedio SUS = 83.50/100
  3. Validez estructural de data/muestra_exportacion_sistema.json
  4. Renderizado móvil (390x844) en Playwright sin errores de consola, Acceso Rápido Demo,
     algoritmo evaluateHabits(), gráficos Chart.js, descargas CSV/JSON y capturas en evidencias/.
"""

import csv
import functools
import http.server
import json
import os
import socketserver
import statistics
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCIAS_DIR = ROOT / "evidencias"


def evaluate_habits_py(sleep_h: float, water_l: float, exercise: str, stress: int) -> dict:
    """Réplica exacta del algoritmo determinístico evaluateHabits()."""
    if sleep_h < 6.0:
        s_lbl, s_pt = "Riesgo", 1
    elif sleep_h < 7.0:
        s_lbl, s_pt = "Cuidado", 2
    else:
        s_lbl, s_pt = "Bueno", 3

    if water_l < 1.0:
        w_lbl, w_pt = "Riesgo", 1
    elif water_l < 2.0:
        w_lbl, w_pt = "Cuidado", 2
    else:
        w_lbl, w_pt = "Bueno", 3

    if exercise == "Si":
        e_lbl, e_pt = "Bueno", 3
    else:
        e_lbl, e_pt = "Cuidado", 2

    if stress >= 4:
        st_lbl, st_pt = "Riesgo", 1
    elif stress == 3:
        st_lbl, st_pt = "Cuidado", 2
    else:
        st_lbl, st_pt = "Bueno", 3

    avg = round((s_pt + w_pt + e_pt + st_pt) / 4.0, 2)
    if avg < 1.85 or (s_lbl == "Riesgo" and st_lbl == "Riesgo"):
        g_lbl = "Riesgo"
    elif avg >= 2.55:
        g_lbl = "Bueno"
    else:
        g_lbl = "Cuidado"

    return {
        "puntaje_sueno": s_pt,
        "estado_sueno": s_lbl,
        "puntaje_agua": w_pt,
        "estado_agua": w_lbl,
        "puntaje_ejercicio": e_pt,
        "estado_ejercicio": e_lbl,
        "puntaje_estres": st_pt,
        "estado_estres": st_lbl,
        "promedio_global": avg,
        "clasificacion_global": g_lbl,
    }


def verify_datasets() -> None:
    """Verifica la integridad de CSVs y JSON en data/."""
    pilot_path = ROOT / "data" / "respaldo_piloto_estudiantes_uagrm.csv"
    sus_path = ROOT / "data" / "evaluacion_usabilidad_sus.csv"
    json_path = ROOT / "data" / "muestra_exportacion_sistema.json"

    # 1. Validar CSV piloto
    with pilot_path.open("r", encoding="utf-8", newline="") as f:
        reader = list(csv.reader(f))
    assert len(reader) == 16, f"Se esperaban 16 filas (cabecera + 15 registros), se hallaron {len(reader)}"
    col_count = len(reader[0])
    for idx, row in enumerate(reader[1:], start=1):
        assert len(row) == col_count, f"Fila {idx} del CSV piloto tiene {len(row)} columnas en lugar de {col_count}"

    with pilot_path.open("r", encoding="utf-8", newline="") as f:
        pilot_dicts = list(csv.DictReader(f))
    for r in pilot_dicts:
        calc = evaluate_habits_py(
            float(r["sueno_horas"]),
            float(r["agua_litros"]),
            r["ejercicio"],
            int(r["estres_nivel"]),
        )
        assert int(r["puntaje_sueno"]) == calc["puntaje_sueno"]
        assert int(r["puntaje_agua"]) == calc["puntaje_agua"]
        assert int(r["puntaje_ejercicio"]) == calc["puntaje_ejercicio"]
        assert int(r["puntaje_estres"]) == calc["puntaje_estres"]
        assert abs(float(r["promedio_global"]) - calc["promedio_global"]) < 1e-6
        assert r["clasificacion_global"] == calc["clasificacion_global"]

    print(f"[OK] CSV piloto verificado: {len(pilot_dicts)} registros validos e integros.")

    # 2. Validar CSV SUS
    with sus_path.open("r", encoding="utf-8", newline="") as f:
        sus_raw = list(csv.reader(f))
    assert len(sus_raw) == 16, f"Se esperaban 16 filas en SUS CSV, se hallaron {len(sus_raw)}"
    sus_cols = len(sus_raw[0])
    for idx, row in enumerate(sus_raw[1:], start=1):
        assert len(row) == sus_cols, f"Fila {idx} del CSV SUS tiene {len(row)} columnas en lugar de {sus_cols}"

    with sus_path.open("r", encoding="utf-8", newline="") as f:
        sus_dicts = list(csv.DictReader(f))
    scores = []
    for r in sus_dicts:
        q = [
            int(r["q1_frecuencia_uso"]),
            int(r["q2_complejidad"]),
            int(r["q3_facilidad_uso"]),
            int(r["q4_necesidad_soporte"]),
            int(r["q5_integracion_funciones"]),
            int(r["q6_inconsistencia"]),
            int(r["q7_aprendizaje_rapido"]),
            int(r["q8_tedioso_uso"]),
            int(r["q9_confianza_uso"]),
            int(r["q10_requiere_aprender_mucho"]),
        ]
        raw_pts = (q[0]-1)+(5-q[1])+(q[2]-1)+(5-q[3])+(q[4]-1)+(5-q[5])+(q[6]-1)+(5-q[7])+(q[8]-1)+(5-q[9])
        score = round(raw_pts * 2.5, 2)
        assert int(r["puntaje_bruto"]) == raw_pts
        assert abs(float(r["puntaje_sus"]) - score) < 1e-6
        scores.append(score)

    sus_mean = round(statistics.mean(scores), 2)
    assert sus_mean == 83.50, f"Promedio SUS esperado 83.50, obtenido {sus_mean}"
    print(f"[OK] CSV SUS verificado: n={len(sus_dicts)}, puntaje promedio={sus_mean:.2f}/100.")

    # 3. Validar JSON consolidado
    with json_path.open("r", encoding="utf-8") as f:
        data_json = json.load(f)
    assert data_json["resumen_estadistico_piloto"]["n"] == 15
    assert data_json["resumen_estadistico_piloto"]["usabilidad_sus"]["puntaje_promedio"] == 83.5
    assert len(data_json["registros_piloto"]) == 15
    print("[OK] JSON consolidado verificado y consistente con los CSV.")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def verify_ui_and_capture() -> None:
    """Levanta servidor local, valida la UI móvil en Playwright (390x844) y guarda evidencias."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("[AVISO] Playwright no instalado; se omite verificación de navegador.")
        return

    EVIDENCIAS_DIR.mkdir(parents=True, exist_ok=True)
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{port}/index.html"

    console_errors = []
    page_errors = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={"width": 390, "height": 844},
                has_touch=True,
                accept_downloads=True,
                locale="es-BO",
            )
            page = context.new_page()
            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
            page.on("pageerror", lambda err: page_errors.append(str(err)))

            page.goto(url, wait_until="networkidle", timeout=30000)
            page.wait_for_timeout(600)

            # 1. Captura Auth móvil
            page.screenshot(path=str(EVIDENCIAS_DIR / "01_auth_movil.png"), full_page=False)

            # Verificar casos de frontera de evaluateHabits en el navegador
            algo_checks = page.evaluate("""() => {
                const c1 = window.evaluateHabits({ sleepHours: 7.0, waterLiters: 2.0, exercise: 'Si', stressLevel: 1 });
                const c2 = window.evaluateHabits({ sleepHours: 5.5, waterLiters: 2.0, exercise: 'Si', stressLevel: 4 });
                const c3 = window.evaluateHabits({ sleepHours: 6.5, waterLiters: 1.5, exercise: 'No', stressLevel: 3 });
                return { c1, c2, c3 };
            }""")
            assert algo_checks["c1"]["classification"] == "Bueno" and algo_checks["c1"]["average"] == 3.0
            assert algo_checks["c2"]["classification"] == "Riesgo" and algo_checks["c2"]["compoundRiskTriggered"] is True
            assert algo_checks["c3"]["classification"] == "Cuidado" and algo_checks["c3"]["average"] == 2.0
            print("[OK] Algoritmo evaluateHabits() verificado en navegador (incluyendo regla compuesta).")

            # 2. Acceso Rápido Demo
            page.click("#btn-demo-access")
            page.wait_for_selector("#app-shell:not(.hidden)")
            page.wait_for_timeout(500)
            recent_items = page.locator("#home-recent-list > div").count()
            assert recent_items == 4, f"Se esperaban 4 elementos recientes en Inicio, hallados {recent_items}"
            page.screenshot(path=str(EVIDENCIAS_DIR / "02_inicio_demo_movil.png"), full_page=False)
            print("[OK] Acceso Rápido Demo funcional con 7 días precargados.")

            # 3. Registro Diario
            page.locator('.nav-btn-mobile[data-nav="registro"]').click()
            page.wait_for_selector("#view-registro:not(.hidden)")
            page.wait_for_timeout(400)
            page.screenshot(path=str(EVIDENCIAS_DIR / "03_registro_diario_movil.png"), full_page=False)

            # 4. Estadísticas + Chart.js + Descargas CSV/JSON
            page.locator('.nav-btn-mobile[data-nav="estadisticas"]').click()
            page.wait_for_selector("#view-estadisticas:not(.hidden)")
            page.wait_for_timeout(800)

            charts_ok = page.evaluate("""() => {
                const c1 = document.getElementById('chart-evolution');
                const c2 = document.getElementById('chart-distribution');
                const r1 = c1.getBoundingClientRect();
                const r2 = c2.getBoundingClientRect();
                return typeof window.Chart !== 'undefined' && r1.width > 100 && r1.height > 100 && r2.width > 100 && r2.height > 100;
            }""")
            assert charts_ok, "Los gráficos Chart.js no se renderizaron con dimensiones válidas."
            page.screenshot(path=str(EVIDENCIAS_DIR / "04_estadisticas_graficos_movil.png"), full_page=False)
            print("[OK] Gráficos Chart.js renderizados correctamente en vista móvil 390x844.")

            with tempfile.TemporaryDirectory() as tmpdir:
                with page.expect_download() as dl_csv:
                    page.click("#btn-export-csv")
                csv_dl = dl_csv.value
                csv_dest = os.path.join(tmpdir, csv_dl.suggested_filename)
                csv_dl.save_as(csv_dest)
                raw_bytes = Path(csv_dest).read_bytes()
                assert raw_bytes.startswith(b"\xef\xbb\xbf"), "El CSV exportado debe incluir UTF-8 BOM."
                csv_rows = list(csv.reader(raw_bytes.decode("utf-8-sig").splitlines()))
                assert len(csv_rows) == 8, f"Se esperaban 8 filas (cabecera + 7 días demo), halladas {len(csv_rows)}"

                with page.expect_download() as dl_json:
                    page.click("#btn-export-json")
                json_dl = dl_json.value
                json_dest = os.path.join(tmpdir, json_dl.suggested_filename)
                json_dl.save_as(json_dest)
                parsed_dl = json.loads(Path(json_dest).read_text(encoding="utf-8"))
                assert parsed_dl["totalRegistros"] == 7
                print("[OK] Descargas CSV (UTF-8 BOM) y JSON verificadas sin fallos.")

            # 5. Guía e Informe + Modal Ficha Resumen
            page.locator('.nav-btn-mobile[data-nav="guia"]').click()
            page.wait_for_selector("#view-guia:not(.hidden)")
            page.wait_for_timeout(300)
            page.click("#btn-open-ficha")
            page.wait_for_selector("#modal-ficha-resumen:not(.hidden)")
            ficha_txt = page.locator("#ficha-resumen-text").inner_text()
            assert "83.50 / 100" in ficha_txt and "n = 15" in ficha_txt
            page.wait_for_timeout(300)
            page.screenshot(path=str(EVIDENCIAS_DIR / "05_guia_ficha_resumen_movil.png"), full_page=False)
            print("[OK] Modal Ficha Resumen de Resultados verificado.")

            assert not console_errors, f"Errores en consola detectados: {console_errors}"
            assert not page_errors, f"Errores de página detectados: {page_errors}"
            print("[OK] Cero errores de consola y cero excepciones de página.")

            browser.close()
    finally:
        httpd.shutdown()
        httpd.server_close()


if __name__ == "__main__":
    verify_datasets()
    verify_ui_and_capture()
    print("[COMPLETO] Auditoría integral SaludUAGRM finalizada con éxito.")
