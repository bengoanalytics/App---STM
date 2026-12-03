# Datos de la presentación

Archivos chicos que usa `presentacion.py`. Ninguno sale de los 25,9 M de registros crudos en tiempo de ejecución.

| Archivo | Qué es | Fuente | Exactitud |
|---|---|---|---|
| `ascensos_por_dia.csv` | Ascensos de cada día de marzo 2026 y tipo de día | Figura 3 del informe | Barras leídas del gráfico (±0,3 %). Exactos: 30 y 31/3 (669.450 y 663.724, columna `exacto = 1`). Con estos valores el promedio hábil da 1.044.650 (informe: 1.044.684) y el CV 3,7 %. |
| `ascensos_hora_grupo.csv` | Ascensos por hora, día hábil, usuario corriente y estudiante | Figura 4 del informe | Aproximados, leídos del gráfico (±500). Sirven para mostrar la forma de los picos 7/13/17. |
| `grupos_usuario.csv` | Ascensos del mes por grupo de usuario | Figura 5 del informe | Exactos. |
| `concentracion_paradas.csv` | Curva de concentración de ascensos por parada | Figura 6 del informe | Exactos los hitos 1,9 % → 25 %, 7 % → 50 %, 22,5 % → 80 % (`exacto = 1`); el resto es la forma leída del gráfico. |

Cifras escritas directamente en el código (del informe): 25.888.128 ascensos, 19.819.589 viajes, 26.719.262 pasajeros,
2,93 → 1,48 GB, 2.448.005 pasajeros en las 20 paradas, 56,3 % de cobertura, MAE 5,79 → 5,43, RMSE 10,29 → 9,22,
exactitud 61,2 % → 61,6 %, Spearman 0,08–0,22.

Lo que se calcula en vivo desde `data/tabla_variantes.csv.gz` (la tabla de la app): el reparto de niveles para los 4 pares
de umbrales (39/35/26 con 5 %/10 %), el % de horas pico en nivel alto (37 %), la distribución de personas por ómnibus
(mediana 4,4, percentil 90 = 10,7), el ejemplo de la 103 en 18 de Julio y Convención y el mapa de las 20 paradas.
