"""Lógica de monitoreo de temperatura para equipos de frío."""

import csv
from collections import defaultdict
from datetime import datetime


FORMATO_FECHA = "%Y-%m-%d %H:%M:%S"


def cargar_equipos(ruta_csv: str) -> dict[str, dict]:
    """Carga el catálogo de equipos desde un archivo CSV."""
    equipos: dict[str, dict] = {}
    with open(ruta_csv, mode="r", newline="", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        for fila in lector:
            equipo_id = fila["equipo_id"].strip()
            equipos[equipo_id] = {
                "equipo_id": equipo_id,
                "local": fila["local"].strip(),
                "nombre": fila["nombre"].strip(),
                "tipo": fila["tipo"].strip(),
                "limite_c": float(fila["limite_c"]),
            }
    return equipos


def cargar_lecturas(ruta_csv: str) -> dict[str, list[tuple[datetime, float]]]:
    """Carga las lecturas de temperatura agrupadas por equipo_id."""
    lecturas: dict[str, list[tuple[datetime, float]]] = defaultdict(list)
    with open(ruta_csv, mode="r", newline="", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        for fila in lector:
            equipo_id = fila["equipo_id"].strip()
            fecha_hora = datetime.strptime(fila["fecha_hora"].strip(), FORMATO_FECHA)
            temperatura_c = float(fila["temperatura_c"])
            lecturas[equipo_id].append((fecha_hora, temperatura_c))
    return dict(lecturas)


def detectar_eventos(
    equipo: dict, lecturas_equipo: list[tuple[datetime, float]]
) -> list[dict]:
    """Detecta episodios donde la temperatura supera estrictamente el límite.

    - Inicio: primera lectura con temperatura_c > limite_c.
    - Fin: primera lectura posterior con temperatura_c <= limite_c.
    - Si el evento sigue abierto al final de las lecturas, fin y duracion_min son None.
    """
    limite = equipo["limite_c"]
    eventos: list[dict] = []
    inicio: datetime | None = None

    for fecha_hora, temperatura in lecturas_equipo:
        if inicio is None:
            if temperatura > limite:
                inicio = fecha_hora
        else:
            if temperatura <= limite:
                duracion_min = int((fecha_hora - inicio).total_seconds() // 60)
                eventos.append(
                    {
                        "equipo_id": equipo["equipo_id"],
                        "local": equipo["local"],
                        "nombre": equipo["nombre"],
                        "inicio": inicio,
                        "fin": fecha_hora,
                        "duracion_min": duracion_min,
                    }
                )
                inicio = None

    if inicio is not None:
        eventos.append(
            {
                "equipo_id": equipo["equipo_id"],
                "local": equipo["local"],
                "nombre": equipo["nombre"],
                "inicio": inicio,
                "fin": None,
                "duracion_min": None,
            }
        )

    return eventos


def calcular_resumen(
    equipos: dict[str, dict],
    lecturas_por_equipo: dict[str, list[tuple[datetime, float]]],
) -> dict:
    """Calcula estadísticas diarias por equipo y la lista global de eventos."""
    resumen_equipos: list[dict] = []
    todos_eventos: list[dict] = []

    for equipo_id, equipo in equipos.items():
        lecturas = lecturas_por_equipo.get(equipo_id, [])
        eventos = detectar_eventos(equipo, lecturas)
        todos_eventos.extend(eventos)

        if lecturas:
            temperaturas = [temp for _, temp in lecturas]
            ultima = temperaturas[-1]
            minima = min(temperaturas)
            maxima = max(temperaturas)
            promedio = round(sum(temperaturas) / len(temperaturas), 2)
        else:
            ultima = None
            minima = None
            maxima = None
            promedio = None

        resumen_equipos.append(
            {
                "equipo_id": equipo_id,
                "local": equipo["local"],
                "nombre": equipo["nombre"],
                "tipo": equipo["tipo"],
                "limite_c": equipo["limite_c"],
                "ultima_c": ultima,
                "minima_c": minima,
                "maxima_c": maxima,
                "promedio_c": promedio,
                "tiene_evento": len(eventos) > 0,
            }
        )

    todos_eventos.sort(key=lambda ev: (ev["inicio"], ev["equipo_id"]))
    return {"equipos": resumen_equipos, "eventos": todos_eventos}
