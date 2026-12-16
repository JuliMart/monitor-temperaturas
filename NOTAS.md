## ¿Qué le corregiste o rechazaste a la IA?
Le pedí ir por partes: primero la lógica y los tests, antes del servidor y el HTML, para revisar los cálculos por separado.

## ¿Cómo comprobaste los eventos?
Tests con datos hechos a mano (igual al límite, evento abierto, negativos, varios eventos) y un script independiente sobre el CSV que mostró la lectura anterior, el inicio y el fin de cada evento.
Los 3 eventos coinciden con la app. Revisé visualmente la tabla y el gráfico.

## Con una hora más
Alertas en tiempo real, base de datos y detectar equipos que dejan de reportar.
Detectar anomalías bajo el límite, como el pico de las 04:00 en EQ_01, aunque no lleguen a ser un evento.
