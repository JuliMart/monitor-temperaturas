(Julián) Lee ENUNCIADO.md, equipos.csv y lecturas.csv. No programes todavía. Resume qué hay que construir, revisa los datos y los casos borde (lectura igual al límite, evento abierto al final del día, límites negativos) y propón un plan corto. Quiero algo simple: Python con librería estándar, el cálculo en el backend, una sola página HTML y tests


Resumen de lo que hay que construir
Una aplicación web local para monitorear temperaturas de 6 equipos de frío durante un día completo (2026-12-15, lecturas cada 5 minutos de 00:00 a 23:55):
Tabla de equipos: local, nombre, tipo, limite_c, última temperatura, mínima, máxima y promedio del día, marcando en rojo los equipos con al menos un evento fuera de límite.

Gráfico del día completo (00:00 a 23:55): serie temporal del equipo seleccionado con una línea horizontal en su limite_c.

Lista de eventos fuera de límite: cada episodio donde la temperatura estuvo estrictamente sobre el límite (>), indicando equipo, hora de inicio (primera lectura > limite_c), hora de fin (primera lectura <= limite_c) y duración en minutos (fin - inicio).

Revisión de los datos y casos borde

Datos (equipos.csv y lecturas.csv):


equipos.csv: 6 equipos en 3 locales (Local Norte, Local Centro, Local Sur), 3 refrigerados (limite_c = 8.0) y 3 congelados (limite_c = -15.0).

  
lecturas.csv: 288 lecturas por equipo (1.728 filas), ordenadas y sin huecos.

  
En el archivo se observan 3 eventos fuera de límite:
  
  

  
EQ_01 (límite -15.0): 13:10 a 13:55 (45 min).

  
EQ_03 (límite 8.0): 09:30 a 09:50 (20 min).

  
EQ_05 (límite 8.0): 18:00 a 19:05 (65 min).

  

  
Nota: el directorio /Users/julimart/prueba está actualmente vacío, así que al pasar a implementar habrá que guardar equipos.csv y lecturas.csv en el proyecto.

  

Casos borde:


  
Lectura igual al límite (temperatura_c == limite_c): el enunciado define inicio como "sobre el límite" (>) y fin como "igual o bajo el límite" (<=). Por lo tanto, un valor igual al límite no abre evento y sí cierra un evento abierto.

  
Evento abierto al final del día: aunque en lecturas.csv todos los eventos cierran antes de las 23:55, si un equipo termina el día > limite_c no existe lectura de retorno. Conviene modelarlo explícitamente con fin = None y duracion_min = None (mostrando "En curso" en la UI) en lugar de inventar una hora de cierre.

  
Límites negativos (-15.0): la comparación numérica directa (float(temp) > float(limite)) funciona bien (ej. -12.88 > -15.0 es verdadero; -19.92 > -15.0 es falso). Hay que evitar comparar como texto o usar abs(), y en el gráfico el eje Y debe ajustarse al rango real (valores negativos) sin asumir 0 como mínimo.

  
Plan corto

  
Lógica de dominio (monitor.py) — librería estándar (csv, datetime):
  
  

  
Cargar equipos.csv y lecturas.csv (newline="", parseo explícito a float y datetime).

  
Calcular resumen por equipo (última, mínima, máxima, promedio, tiene_evento) y detectar eventos fuera de límite contemplando los 3 casos borde.

  

  
Servidor HTTP (server.py) — http.server + json:
  
  

  
GET / sirve una única página HTML.

  
GET /api/resumen entrega la tabla de equipos y la lista de eventos.

  
GET /api/lecturas?equipo_id=... entrega la serie del día y el límite para graficar.

  

  
Frontend (index.html) — HTML/CSS/JS puro, sin dependencias externas:
  
  

  
Tabla de equipos (filas con eventos resaltadas en rojo; clic para seleccionar equipo).

  
Gráfico SVG del día completo (00:00–23:55) con línea horizontal del límite.

  
Tabla de eventos fuera de límite.

  

  
Tests (test_monitor.py) — unittest:
  
  

  
Lectura igual al límite (no abre / sí cierra), evento abierto al final del día, límites negativos, múltiples eventos en un mismo equipo y verificación sobre los datos reales de equipos.csv / lecturas.csv.

  


¿Confirmas si procedo con este plan?



(Julián) El plan está bien, pero vamos por partes: implementa solo monitor.py y test_monitor.py, todavía sin servidor ni HTML. Los tests de casos borde usan datos pequeños hechos a mano, para que no dependan del CSV. Ejecútalos y muéstrame la salida real.




Implementé monitor.py y test_monitor.py usando solo la librería estándar de Python (csv, datetime, collections, unittest).

Qué incluye

  
monitor.py:
  
  

  
cargar_equipos y cargar_lecturas para leer los CSV.

  
detectar_eventos: abre evento con temperatura > limite_c, cierra con temperatura <= limite_c, y deja fin=None y duracion_min=None si queda abierto al final del día.

  
calcular_resumen: calcula ultima_c, minima_c, maxima_c, promedio_c, tiene_evento y la lista global de eventos ordenada.

  

  
test_monitor.py: 5 tests con datos sintéticos pequeños cubriendo lectura igual al límite, evento abierto al final del día, límites negativos, múltiples eventos y cálculo de resumen.

  
Salida real de los tests

Comando: python3 -m unittest -v test_monitor.py

text
test_estadisticas_y_marca_evento (test_monitor.TestCalcularResumen.test_estadisticas_y_marca_evento) ... ok
test_evento_abierto_al_final_del_dia (test_monitor.TestDetectarEventos.test_evento_abierto_al_final_del_dia) ... ok
test_lectura_igual_al_limite_no_abre_y_si_cierra (test_monitor.TestDetectarEventos.test_lectura_igual_al_limite_no_abre_y_si_cierra) ... ok
test_limites_negativos (test_monitor.TestDetectarEventos.test_limites_negativos) ... ok
test_multiples_eventos_en_un_equipo (test_monitor.TestDetectarEventos.test_multiples_eventos_en_un_equipo) ... ok
----------------------------------------------------------------------
Ran 5 tests in 0.006s
OK

¿Seguimos con el servidor HTTP y la página HTML?

(Julián) Sí. Crea server.py (http.server) e index.html (HTML/JS ) según tu plan: tabla con filas en rojo si hubo eventos, gráfico SVG de 00:00 a 23:55 del equipo elegido con la línea del límite, y lista de eventos. Agrega un README.md de máximo 5 líneas. Levanta el servidor, prueba los endpoints y muéstrame la salida real.

Creé server.py, index.html y README.md (5 líneas), además de guardar equipos.csv y lecturas.csv en el workspace para poder probar con los datos reales.

Qué se construyó

  
server.py: servidor ThreadingHTTPServer en 127.0.0.1:8000 con GET /, GET /api/resumen y GET /api/lecturas?equipo_id=... (responde 404 si el equipo no existe).

  
index.html:
  
  

  
Tabla de equipos con filas resaltadas en rojo (class="alerta") cuando tiene_evento es verdadero; clic en una fila selecciona el equipo.

  
Gráfico SVG de 00:00 a 23:55 escalado al rango real (incluyendo límites negativos) con línea horizontal punteada en limite_c y puntos rojos sobre el límite.

  
Tabla de eventos fuera de límite (Equipo, Local, Inicio, Fin, Duración (min)), mostrando "En curso" si fin es null.

  

  
README.md: 5 líneas con los comandos para iniciar el servidor y correr los tests.

  
Salida real de las pruebas de endpoints

El servidor quedó corriendo en http://127.0.0.1:8000 (Servidor escuchando en http://127.0.0.1:8000).


  
GET /

  
text
GET / -> HTTP 200

  
GET /api/resumen

  
json
{"equipos": [{"equipo_id": "EQ_01", "local": "Local Norte", "nombre": "Camara de congelados", "tipo": "congelado", "limite_c": -15.0, "ultima_c": -19.46, "minima_c": -21.18, "maxima_c": -12.22, "promedio_c": -19.69, "tiene_evento": true}, {"equipo_id": "EQ_02", "local": "Local Norte", "nombre": "Vitrina de lacteos", "tipo": "refrigerado", "limite_c": 8.0, "ultima_c": 4.76, "minima_c": 2.82, "maxima_c": 5.16, "promedio_c": 4.01, "tiene_evento": false}, {"equipo_id": "EQ_03", "local": "Local Centro", "nombre": "Camara de carnes", "tipo": "refrigerado", "limite_c": 8.0, "ultima_c": 4.14, "minima_c": 2.84, "maxima_c": 9.78, "promedio_c": 4.08, "tiene_evento": true}, {"equipo_id": "EQ_04", "local": "Local Centro", "nombre": "Isla de helados", "tipo": "congelado", "limite_c": -15.0, "ultima_c": -19.79, "minima_c": -21.14, "maxima_c": -16.85, "promedio_c": -19.94, "tiene_evento": false}, {"equipo_id": "EQ_05", "local": "Local Sur", "nombre": "Vitrina de fiambres", "tipo": "refrigerado", "limite_c": 8.0, "ultima_c": 4.66, "minima_c": 2.83, "maxima_c": 10.57, "promedio_c": 4.24, "tiene_evento": true}, {"equipo_id": "EQ_06", "local": "Local Sur", "nombre": "Camara de congelados", "tipo": "congelado", "limite_c": -15.0, "ultima_c": -19.49, "minima_c": -21.16, "maxima_c": -16.84, "promedio_c": -19.98, "tiene_evento": false}], "eventos": [{"equipo_id": "EQ_03", "local": "Local Centro", "nombre": "Camara de carnes", "inicio": "09:30", "fin": "09:50", "duracion_min": 20}, {"equipo_id": "EQ_01", "local": "Local Norte", "nombre": "Camara de congelados", "inicio": "13:10", "fin": "13:55", "duracion_min": 45}, {"equipo_id": "EQ_05", "local": "Local Sur", "nombre": "Vitrina de fiambres", "inicio": "18:00", "fin": "19:05", "duracion_min": 65}]}

  
GET /api/lecturas?equipo_id=EQ_01

  
text
equipo: {'equipo_id': 'EQ_01', 'local': 'Local Norte', 'nombre': 'Camara de congelados', 'tipo': 'congelado', 'limite_c': -15.0}
total_lecturas: 288
primera: {'hora': '00:00', 'minuto': 0, 'temperatura_c': -19.94}
ultima: {'hora': '23:55', 'minuto': 1435, 'temperatura_c': -19.46}

  
GET /api/lecturas?equipo_id=NO_EXISTE

  
text
{"error": "Equipo no encontrado: NO_EXISTE"} (HTTP 404)


(Julián) Verifica los 3 eventos con un script aparte que no use monitor.py, leyendo directo el CSV. Muéstrame la lectura anterior y la de cada inicio y fin. No cambies el código



Verificación directa sobre equipos.csv y lecturas.csv sin usar monitor.py ni modificar archivos:

text
=== EQ_01 (Camara de congelados, limite=-15.0) -> duracion=45 min ===
  Anterior al inicio: ('2026-12-15 13:05:00', -19.86)
  Inicio (sobre):     ('2026-12-15 13:10:00', -12.88)
  Fin (<= limite):    ('2026-12-15 13:55:00', -19.92)
=== EQ_03 (Camara de carnes, limite=8.0) -> duracion=20 min ===
  Anterior al inicio: ('2026-12-15 09:25:00', 3.03)
  Inicio (sobre):     ('2026-12-15 09:30:00', 9.62)
  Fin (<= limite):    ('2026-12-15 09:50:00', 3.13)
=== EQ_05 (Vitrina de fiambres, limite=8.0) -> duracion=65 min ===
  Anterior al inicio: ('2026-12-15 17:55:00', 4.9)
  Inicio (sobre):     ('2026-12-15 18:00:00', 10.57)
  Fin (<= limite):    ('2026-12-15 19:05:00', 4.81)

Los 3 eventos (EQ_03: 20 min, EQ_01: 45 min, EQ_05: 65 min) coinciden exactamente con lo devuelto por /api/resumen.
