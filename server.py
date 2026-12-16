"""Servidor HTTP local para el monitor de temperaturas."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from monitor import calcular_resumen, cargar_equipos, cargar_lecturas


BASE_DIR = Path(__file__).resolve().parent
EQUIPOS = cargar_equipos(str(BASE_DIR / "equipos.csv"))
LECTURAS = cargar_lecturas(str(BASE_DIR / "lecturas.csv"))


class MonitorHandler(BaseHTTPRequestHandler):
    def _enviar_json(self, estado: int, payload: dict) -> None:
        cuerpo = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(estado)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def _enviar_html(self, ruta: Path) -> None:
        cuerpo = ruta.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)

        if parsed.path == "/":
            self._enviar_html(BASE_DIR / "index.html")
            return

        if parsed.path == "/api/resumen":
            resumen = calcular_resumen(EQUIPOS, LECTURAS)
            eventos_serializados = [
                {
                    "equipo_id": ev["equipo_id"],
                    "local": ev["local"],
                    "nombre": ev["nombre"],
                    "inicio": ev["inicio"].strftime("%H:%M"),
                    "fin": ev["fin"].strftime("%H:%M") if ev["fin"] else None,
                    "duracion_min": ev["duracion_min"],
                }
                for ev in resumen["eventos"]
            ]
            self._enviar_json(
                200,
                {
                    "equipos": resumen["equipos"],
                    "eventos": eventos_serializados,
                },
            )
            return

        if parsed.path == "/api/lecturas":
            params = parse_qs(parsed.query)
            equipo_id = params.get("equipo_id", [""])[0]
            if equipo_id not in EQUIPOS:
                self._enviar_json(404, {"error": f"Equipo no encontrado: {equipo_id}"})
                return

            lecturas_eq = LECTURAS.get(equipo_id, [])
            serie = [
                {
                    "hora": dt.strftime("%H:%M"),
                    "minuto": dt.hour * 60 + dt.minute,
                    "temperatura_c": temp,
                }
                for dt, temp in lecturas_eq
            ]
            self._enviar_json(
                200,
                {
                    "equipo": EQUIPOS[equipo_id],
                    "lecturas": serie,
                },
            )
            return

        self._enviar_json(404, {"error": "Ruta no encontrada"})

    def log_message(self, format: str, *args) -> None:
        # Silencia logs por defecto en stdout para mantener salida limpia.
        return


def main() -> None:
    puerto = int(os.environ.get("PORT", "8000"))
    servidor = ThreadingHTTPServer(("127.0.0.1", puerto), MonitorHandler)
    print(f"Servidor escuchando en http://127.0.0.1:{puerto}", flush=True)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
