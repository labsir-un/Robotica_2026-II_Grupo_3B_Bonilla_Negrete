# Anexo experimental · Laboratorio 5 del grupo 3B

[Volver al informe principal](README.MD)

Las tablas reúnen las mediciones de la práctica compartida con el grupo 2B y los ensayos específicos de Bonilla y Negrete. Se conserva el orden de las filas de cada registro. Las magnitudes angulares se expresan en grados y las distancias en milímetros.

## Calibración de los cinco ejes

En cada casilla de error se resta la lectura media de diez muestras al valor solicitado. Un error negativo indica que el controlador reportó un ángulo superior al pedido. Los datos proceden de [la primera adquisición](Actividad_05/calibracion.csv) y [la repetición con correcciones](Actividad_05/calibracion_corregida.csv).

| Eje | Consigna | Lectura inicial | Error inicial | Lectura corregida | Error corregido |
|---|---:|---:|---:|---:|---:|
| Base | -60 | -59.824 | -0.176 | -59.531 | -0.469 |
| Base | -30 | -30.117 | 0.117 | -30.000 | 0.000 |
| Base | 0 | 0.000 | 0.000 | 0.000 | 0.000 |
| Base | 30 | 29.619 | 0.381 | 29.941 | 0.059 |
| Base | 60 | 59.824 | 0.176 | 59.824 | 0.176 |
| Hombro | -40 | -41.642 | 1.642 | -41.935 | 1.935 |
| Hombro | -20 | -20.821 | 0.821 | -20.821 | 0.821 |
| Hombro | 0 | 0.293 | -0.293 | 0.293 | -0.293 |
| Hombro | 20 | 21.114 | -1.114 | 21.114 | -1.114 |
| Hombro | 40 | 41.672 | -1.672 | 41.642 | -1.642 |
| Codo | -60 | -60.997 | 0.997 | -60.968 | 0.968 |
| Codo | -30 | -30.792 | 0.792 | -30.792 | 0.792 |
| Codo | 0 | 0.293 | -0.293 | 0.323 | -0.323 |
| Codo | 30 | 30.704 | -0.704 | 30.792 | -0.792 |
| Codo | 60 | 60.792 | -0.792 | 60.880 | -0.880 |
| Muñeca | -60 | -60.997 | 0.997 | -60.674 | 0.674 |
| Muñeca | -30 | -30.733 | 0.733 | -30.205 | 0.205 |
| Muñeca | 0 | -0.557 | 0.557 | -0.293 | 0.293 |
| Muñeca | 30 | 29.912 | 0.088 | 30.205 | -0.205 |
| Muñeca | 60 | 60.411 | -0.411 | 60.704 | -0.704 |
| Pinza | -40 | -39.589 | -0.411 | -39.589 | -0.411 |
| Pinza | -20 | -20.235 | 0.235 | -20.235 | 0.235 |
| Pinza | 0 | -0.117 | 0.117 | 0.000 | 0.000 |
| Pinza | 20 | 19.648 | 0.352 | 19.648 | 0.352 |
| Pinza | 40 | 39.883 | 0.117 | 39.883 | 0.117 |

<a id="senales"></a>

## Seguimiento sinusoidal · 13 registros

Separamos las cuatro pruebas definidas por el [programa actual](Actividad_10/sinusoidal.py) de las series adicionales. Para cada CSV calculamos la raíz del promedio de los errores al cuadrado (RMSE) y el mayor error absoluto con la columna de error guardada. La tasa de muestreo aproximada corresponde al número de muestras dividido por la duración nominal de tres ciclos.

### Matriz de ensayos de la guía

| Amplitud | Frecuencia | Muestras | Tasa aprox. | Máximo absoluto | RMSE |
|---:|---:|---:|---:|---:|---:|
| [20°](Actividad_10/sin_A20_f0.1.csv) | 0.1 Hz | 1500 | 50 Hz | 6.095° | 3.729° |
| [20°](Actividad_10/sin_A20_f0.2.csv) | 0.2 Hz | 750 | 50 Hz | 11.549° | 6.998° |
| [35°](Actividad_10/sin_A35_f0.1.csv) | 0.1 Hz | 1500 | 50 Hz | 10.406° | 6.371° |
| [35°](Actividad_10/sin_A35_f0.2.csv) | 0.2 Hz | 750 | 50 Hz | 20.294° | 12.415° |

### Otras combinaciones registradas

| Amplitud | Frecuencia | Muestras | Tasa aprox. | Máximo absoluto | RMSE |
|---:|---:|---:|---:|---:|---:|
| [15°](Actividad_10/sin_A15_f0.1.csv) | 0.1 Hz | 600 | 20 Hz | 7.382° | 4.655° |
| [15°](Actividad_10/sin_A15_f0.3.csv) | 0.3 Hz | 200 | 20 Hz | 20.188° | 12.767° |
| [15°](Actividad_10/sin_A15_f0.5.csv) | 0.5 Hz | 120 | 20 Hz | 28.081° | 17.647° |
| [20°](Actividad_10/sin_A20_f0.3.csv) | 0.3 Hz | 600 | 60 Hz | 15.337° | 9.395° |
| [20°](Actividad_10/sin_A20_f0.5.csv) | 0.5 Hz | 360 | 60 Hz | 25.660° | 15.074° |
| [30°](Actividad_10/sin_A30_f0.3.csv) | 0.3 Hz | 200 | 20 Hz | 42.763° | 28.354° |
| [30°](Actividad_10/sin_A30_f0.5.csv) | 0.5 Hz | 120 | 20 Hz | 55.568° | 30.061° |
| [35°](Actividad_10/sin_A35_f0.3.csv) | 0.3 Hz | 600 | 60 Hz | 27.888° | 16.721° |
| [35°](Actividad_10/sin_A35_f0.5.csv) | 0.5 Hz | 360 | 60 Hz | 44.745° | 26.857° |

El máximo de 35° a 0.2 Hz calculado desde las muestras redondeadas difiere en 0.001° del [resumen original](Actividad_10/sinusoidal_resumen.csv). Las pruebas adicionales tienen tasas de registro distintas y sus cabeceras no identifican el eje. No asumimos que todas reproduzcan las condiciones de las cuatro pruebas principales.

<a id="inversa"></a>

## Cinemática inversa · 31 registros

Cada fila identifica la pose solicitada y la estimada como (x, y, z, φ). La última columna recoge la confirmación articular del programa. Para comprobar la estimación se aplicó el modelo directo correspondiente a las posiciones articulares reportadas en cada CSV. Los errores se muestran con tres decimales y las poses con dos.

### Serie compartida

[Datos completos](Actividad_12/resultados_actividad_12.csv) · [Modelo utilizado](Actividad_12/cinematica_inversa.py)

| N.º | Objetivo | Estimación | Error XYZ (mm) | Error angular (°) | Llegada |
|---:|---|---|---:|---:|---|
| 1 | 0.00, 0.00, 412.55, 0.00 | 0.00, 0.00, 412.55, 0.00 | 0.000 | 0.000 | Sí |
| 2 | 55.00, 0.00, 406.00, 15.00 | 55.91, 0.00, 405.79, 15.25 | 0.936 | 0.249 | Sí |
| 3 | 54.00, 10.00, 406.00, 14.00 | 54.54, 10.17, 405.88, 14.08 | 0.582 | 0.076 | Sí |
| 4 | 82.00, 30.00, 397.00, 20.00 | 81.46, 30.03, 397.18, 19.94 | 0.572 | 0.059 | Sí |
| 5 | 55.00, 0.00, 406.00, 15.00 | 57.86, 0.30, 405.45, 15.54 | 2.924 | 0.543 | Sí |
| 6 | 105.00, 18.00, 387.00, 30.00 | 109.90, 17.58, 384.65, 31.38 | 5.447 | 1.378 | Sí |
| 7 | 0.00, 0.00, 412.00, 0.00 | -0.93, -0.02, 412.05, -0.29 | 0.928 | 0.293 | Sí |
| 8 | 147.00, 53.00, 352.00, 50.00 | 150.13, 53.60, 349.41, 50.73 | 4.106 | 0.733 | Sí |
| 9 | 0.00, 0.00, 412.00, 0.00 | 2.20, 0.79, 411.96, 0.59 | 2.337 | 0.587 | Sí |
| 10 | 0.00, 0.00, 412.00, 0.00 | 2.20, 0.79, 411.96, 0.59 | 2.337 | 0.587 | Sí |
| 11 | 134.00, 77.00, 343.00, 60.00 | 138.98, 79.01, 338.51, 61.58 | 6.998 | 1.584 | No |
| 12 | 55.00, 0.00, 406.00, 15.00 | 57.49, 0.00, 405.55, 15.25 | 2.535 | 0.249 | Sí |
| 13 | 0.00, 0.00, 412.00, 0.00 | 0.89, 0.00, 411.97, 0.29 | 0.893 | 0.293 | Sí |
| 14 | 54.00, 10.00, 406.00, 15.00 | 55.69, 10.08, 405.70, 14.96 | 1.720 | 0.044 | Sí |
| 15 | 0.00, 0.00, 412.00, 0.00 | -2.33, -0.42, 412.04, -0.59 | 2.372 | 0.587 | Sí |
| 16 | 82.00, 30.00, 397.00, 20.00 | 84.96, 30.83, 395.91, 20.82 | 3.263 | 0.821 | Sí |
| 17 | 0.00, 0.00, 412.00, 0.00 | 1.49, 0.54, 411.97, 0.00 | 1.585 | 0.000 | Sí |
| 18 | 105.00, 18.00, 387.00, 30.00 | 108.98, 19.16, 385.04, 30.79 | 4.584 | 0.792 | Sí |
| 19 | 0.00, 0.00, 412.00, 0.00 | -0.54, -0.10, 411.97, 0.00 | 0.552 | 0.000 | Sí |
| 20 | 107.00, 0.00, 387.00, 30.00 | 112.48, 0.58, 384.37, 31.09 | 6.105 | 1.085 | Sí |
| 21 | 0.00, 0.00, 412.00, 0.00 | 0.89, 0.01, 411.97, 0.29 | 0.893 | 0.293 | Sí |
| 22 | 51.00, -18.00, 406.00, 15.00 | 52.97, -18.30, 405.64, 14.96 | 2.026 | 0.044 | Sí |
| 23 | 99.00, 0.00, 391.00, 30.00 | 103.99, -0.53, 388.79, 31.09 | 5.481 | 1.085 | Sí |
| 24 | 93.00, 33.00, 391.00, 30.00 | 102.10, 35.87, 386.81, 32.26 | 10.421 | 2.258 | No |
| 25 | -66.00, -24.00, 400.00, -20.00 | -71.60, -25.56, 398.55, -21.41 | 5.988 | 1.408 | Sí |
| 26 | -147.00, 12.00, 365.00, -45.00 | -152.46, 11.73, 361.56, -46.63 | 6.459 | 1.628 | Sí |
| 27 | 0.00, 0.00, 412.00, 0.00 | -2.43, 0.17, 411.95, -1.47 | 2.434 | 1.466 | No |
| 28 | 107.00, 0.00, 387.00, 30.00 | 112.48, -0.58, 384.37, 31.09 | 6.105 | 1.085 | Sí |

### Serie del espacio de trabajo 3B

[Datos completos](phantom_ws/scripts/resultados_actividad_12.csv) · [Modelo utilizado](phantom_ws/scripts/cinematica_inversa.py)

| N.º | Objetivo | Estimación | Error XYZ (mm) | Error angular (°) | Llegada |
|---:|---|---|---:|---:|---|
| 1 | 130.36, 60.64, 373.18, 25.00 | 130.23, 60.91, 373.19, 24.95 | 0.303 | 0.050 | Sí |
| 2 | 130.36, 60.64, 373.18, 25.00 | 134.82, 62.51, 369.98, 26.69 | 5.794 | 1.686 | Sí |
| 3 | 130.00, 60.00, 373.00, 25.00 | 136.49, 61.60, 368.59, 27.27 | 8.007 | 2.273 | Sí |

<a id="trazados"></a>

## Trazados en RViz · seis sesiones

Cada enlace conduce a la carpeta con el contorno de referencia, las muestras de TF y las dos gráficas. Para cada muestra calculamos la distancia euclídea entre la referencia y el punto TF. La tabla principal utiliza la última ejecución de cada figura.

| Figura y hora del registro | Referencias | Muestras TF | RMSE (mm) | Máximo (mm) |
|---|---:|---:|---:|---:|
| [Cuadrado¹ · 16:43:45](Actividad_14/resultados_actividad14/20261212_164345_233638/) | 321 | 208 | 0.562 | 0.927 |
| [Círculo · 16:50:55](Actividad_14/resultados_actividad14/circulo_20261212_165055_847005/) | 321 | 211 | 0.514 | 0.993 |
| [Círculo · 16:53:59](Actividad_14/resultados_actividad14/circulo_20261212_165359_862641/) | 321 | 215 | 0.632 | 1.498 |
| [Triángulo · 17:05:45](Actividad_14/resultados_actividad14/triangulo_20261212_170545_483646/) | 241 | 169 | 0.595 | 1.101 |
| [Cuadrado · 17:21:57](Actividad_14/resultados_actividad14/cuadrado_20261212_172157_482036/) | 321 | 210 | 0.660 | 1.274 |
| [Círculo · 17:23:11](Actividad_14/resultados_actividad14/circulo_20261212_172311_160954/) | 321 | 207 | 0.645 | 1.474 |

¹ La primera carpeta solo tiene fecha y hora. Sus 321 coordenadas de referencia coinciden con las del registro identificado como cuadrado.
