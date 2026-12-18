# Laboratorio 5: Control y cinemática del PhantomX Pincher (AX-12A)

Robótica 2026-II · Universidad Nacional de Colombia

**Integrantes: Emmanuel Bonilla Mitrotti y Samuel David Negrete Lancheros** <!-- TODO: nombres y códigos -->

[Informe de actividades y resultados experimentales](./INFORME.md) (trabajo conjunto con el grupo 2B).

## 1. Descripción

Control del brazo PhantomX Pincher con servomotores **Dynamixel AX-12A** usando **ROS 2 Lyrical**. El repositorio reúne los scripts de las actividades del laboratorio: calibración, movimiento simultáneo, trayectoria sinusoidal, cinemática directa e inversa y la coreografía final.

Todo se probó primero en simulación (RViz, `use_hardware:=false`) y después con el robot real.

## 2. Requisitos

| Elemento | Detalle |
|---|---|
| Sistema | Ubuntu 26.04 |
| ROS 2 | Lyrical |
| Motores | 5 × AX-12A, IDs 1 a 5, protocolo 1.0, 1 000 000 baudios |
| Interfaz | U2D2 / USB2Dynamixel (`/dev/ttyUSB0`) |
| Alimentación | Fuente de 12 V para los motores |
| Python | `rclpy`, `sensor_msgs`, `matplotlib`, `numpy` |

Para el audio de la coreografía: `sudo apt install mpg123`.

## 3. Estructura

```
phantom_ws/
├── src/
│   ├── pincher_control/       # controlador (control_servo), GUI, launch
│   └── pincher_description/   # modelo robot.xacro y mallas STL
└── scripts/                   # <- este repositorio
    ├── secuencias.py              # Actividad 7: movimiento simultáneo
    ├── rutina4.py                 # Rutina 4 articulación por articulación + HOME
    ├── calibracion_medir.py       # Actividad 5: medición
    ├── calibracion_analisis.py    # Actividad 5: errores y gráficas
    ├── sinusoidal.py              # Actividad 10
    ├── cinematica_directa.py      # Actividad 11
    ├── cinematica_inversa.py      # Actividad 12: modelo geométrico
    ├── actividad_12.py            # Actividad 12: control cartesiano
    ├── coreografia_pedro.py       # Actividad 15
    └── Audio_pedro.mp3
```

## 4. Puesta en marcha

### Compilar

```bash
cd ~/ros2_lyrical/phantom_ws
source /opt/ros/lyrical/setup.bash
colcon build
source install/setup.bash
```

### Simulación

```bash
ros2 launch pincher_control pincher_system.launch.py \
  motor_model:=ax12a use_hardware:=false use_meshes:=true
```

### Robot real

```bash
ros2 launch pincher_control pincher_system.launch.py \
  motor_model:=ax12a use_hardware:=true \
  port:=/dev/ttyUSB0 baudrate:=1000000 use_meshes:=true
```

En la interfaz gráfica: velocidad en 100, **Aplicar velocidad** y **Torque ON**. Sin torque, el controlador ignora los comandos.

### Ejecutar un script

En otra terminal:

```bash
source /opt/ros/lyrical/setup.bash
source ~/ros2_lyrical/phantom_ws/install/setup.bash
python3 ~/ros2_lyrical/phantom_ws/scripts/<script>.py
```

### Seguridad

- Mantener a mano el corte de alimentación. La parada de software no lo reemplaza.
- Despejar el área y probar primero en simulación.
- Usar velocidades moderadas en las primeras pruebas.

## 5. Interfaz con el controlador

| Tópico / servicio | Uso |
|---|---|
| `/pincher/command` (`JointState`, radianes) | Objetivos articulares. Un mensaje con las 5 articulaciones las mueve a la vez. |
| `/pincher/profile_velocity` (`UInt32`) | Velocidad de los motores. |
| `/joint_states` | Posición medida. |
| `/pincher/torque_enable`, `/pincher/home`, `/pincher/software_stop` | Servicios. |

Articulaciones: `waist`, `shoulder`, `elbow`, `wrist`, `gripper`.

## 6. Modelo en RViz

El modelo `robot.xacro` representa el brazo con los motores AX-12A y el entorno del KIT (plataforma, canecas, cámara, etc.). Las mallas `.dae` del KIT se convirtieron a `.stl`, porque RViz de Lyrical no las leía.

- Signos de las articulaciones (`joint_signs`): <!-- TODO: valores finales -->
- Corrección de cero (`zero_offsets_deg`): `[-0.05, -0.06, -0.05, 0.05, 0.06]`

<!-- TODO: captura de RViz con el modelo -->

## 7. Actividades

### Actividad 5: Calibración de cero y error articular

**Scripts:** `calibracion_medir.py`, `calibracion_analisis.py`

Para cada articulación se envían 5 posiciones, se promedian 10 lecturas del servo y se calcula `e = q_deseado − q_medido`.

```bash
python3 .../calibracion_medir.py                          # genera calibracion.csv
python3 .../calibracion_analisis.py                       # tabla y gráfica
python3 .../calibracion_medir.py calibracion_corregida.csv
python3 .../calibracion_analisis.py calibracion_corregida.csv
```

**Resultados después de la corrección de cero:**

| Articulación | Error máx. (°) | Error medio (°) | Desv. (°) |
|---|---|---|---|
| waist | −0,469 | −0,047 | 0,221 |
| shoulder | 1,935 | −0,059 | 1,298 |
| elbow | 0,968 | −0,047 | 0,782 |
| wrist | −0,704 | 0,053 | 0,470 |
| gripper | −0,411 | 0,059 | 0,263 |

<!-- TODO: tabla de antes de la corrección y gráficas (calibracion.png / calibracion_corregida.png) -->

**Análisis:** el error medio queda por debajo de la resolución del servo (0,29°). El error residual del hombro y el codo cambia de signo según la posición, así que se debe a la carga (gravedad) y a la zona muerta del AX-12A, y un desplazamiento constante no lo corrige.

### Actividad 7: Movimiento simultáneo

**Script:** `secuencias.py`

Envía las 5 configuraciones en un solo mensaje por posición:

| # | q1 | q2 | q3 | q4 | q5 |
|---|---|---|---|---|---|
| 1 | 0 | 0 | 0 | 0 | 0 |
| 2 | 25 | 25 | 20 | −20 | 0 |
| 3 | −35 | 35 | −30 | 30 | 0 |
| 4 | 85 | −20 | 55 | 25 | 0 |
| 5 | 80 | −35 | 55 | −45 | 0 |

`rutina4.py` repite la rutina 4 moviendo una articulación a la vez, y cada una espera a que la anterior llegue. Luego regresa a HOME.

<!-- TODO: video o capturas -->

### Actividad 10: Trayectoria sinusoidal

**Script:** `sinusoidal.py`

`q(t) = q0 + A·sin(2πft)` sobre una articulación, con 2 amplitudes × 2 frecuencias. Guarda un CSV por prueba, `sinusoidal_resumen.csv` y `sinusoidal.png`.

Parámetros usados: <!-- TODO: articulación, A, f, velocidad -->

| A (°) | f (Hz) | Error máx. (°) | RMSE (°) |
|---|---|---|---|
| | | | |
| | | | |
| | | | |
| | | | |

<!-- TODO: gráfica deseado vs medido y análisis (el error crece con la frecuencia y la amplitud) -->

### Actividad 11: Cinemática directa

**Script:** `cinematica_directa.py`

Parámetros Denavit-Hartenberg (mm y grados):

| i | d | a | α | offset θ |
|---|---|---|---|---|
| 1 | 44,17 | 0 | −90 | 0 |
| 2 | 0 | −104,74 | 0 | 90 |
| 3 | 0 | −104,50 | 0 | 0 |
| 4 | 0 | 0 | 90 | −90 |

Herramienta a 73,54 mm sobre `z`. El programa recibe `q1..q4` y devuelve `x, y, z, roll, pitch, yaw`. Con `--mover` también mueve el robot a esa posición.

**Resultados (marco DH):**

| Config. | x (mm) | y (mm) | z (mm) | roll | pitch | yaw |
|---|---|---|---|---|---|---|
| 0, 0, 0, 0 | 0,00 | 0,00 | 326,95 | 0 | 0 | 0 |
| 25, 25, 20, −20 | 135,25 | 63,07 | 279,64 | 0 | 25 | 25 |
| −35, 35, −30, 30 | 91,22 | −63,88 | 294,31 | 0 | 35 | −35 |
| 85, −20, 55, 25 | 7,65 | 87,47 | 264,96 | 0 | 60 | 85 |
| 80, −35, 55, −45 | −9,62 | −54,57 | 294,82 | 0 | −25 | 80 |

**Comparación con RViz** (`ros2 run tf2_ros tf2_echo dh_base tool`): <!-- TODO: tabla con lo medido en RViz -->

La orientación coincide con la DH. La posición difiere unos milímetros, porque el modelo del KIT tiene eslabones de unos 99,5 mm y la tabla DH usa 104,74 y 104,50 mm.

### Actividad 12: Cinemática inversa

**Scripts:** `cinematica_inversa.py` (modelo), `actividad_12.py` (control)

Modelo geométrico medido sobre `baseFija_link`: `L1 = 146`, `L2 = L3 = 99,5`, `L4 = 73,54` mm, con `phi = q2 + q3 + q4`. Resuelve las dos soluciones de codo, valida los límites articulares y elige la más cercana a la posición actual. La geometría coincide con el modelo de RViz (diferencia de 0,00 mm en las 5 configuraciones de la Actividad 7).

`actividad_12.py` calcula la inversa, interpola con un polinomio de quinto orden, verifica el seguimiento y guarda `resultados_actividad_12.csv`.

Cambios hechos al script original: `TOPIC_STATE = "/joint_states"` y `TOLERANCIA_ARTICULAR = 2.5`.

Las poses de esta actividad están en `baseFija_link` (z = 418,54 mm en cero), no en el marco DH de la Actividad 11. La diferencia es de 101,83 mm en `z`.

<!-- TODO: resultados de las pruebas (pose deseada, q, error cartesiano) -->

### Actividad 15: Coreografía

**Script:** `coreografia_pedro.py`

Coreografía sobre "Pedro Pedro Pedro" (151 BPM, un beat cada 0,397 s, 121,8 s de duración):

| Tiempo | Parte | Movimiento |
|---|---|---|
| 0–16 s | Intro | Balanceo suave creciente |
| 16–42 s | Verso 1 | Balanceo medio |
| 42–67 s | Estribillo 1 | Base ±28°, cabeceo de hombro, codo y muñeca, pinza abriendo y cerrando |
| ~54,7 s | Silencio | Pose congelada |
| 67–84 s | Verso 2 | Barridos lentos de la base |
| 84–92 s | Calma | Movimientos pequeños |
| 95–120 s | Estribillo 2 | Como el primero, con la base a ±32° |

Cumple: inicio y final en HOME, las 5 articulaciones, sincronía con la música, límites seguros, más de 45 s y ejecución sin intervención.

```bash
python3 .../coreografia_pedro.py --probar   # valida y genera coreografia.png (sin robot)
python3 .../coreografia_pedro.py            # ejecuta
```

Si el robot se adelanta a la música, subir `RETRASO_AUDIO`.

<!-- TODO: video de la ejecución -->

## 8. Solución de problemas

| Problema | Causa y solución |
|---|---|
| `process has died` o error de puerto | Revisar `ls /dev/ttyUSB*`, la fuente de 12 V y que ningún otro programa use el puerto. |
| RViz no carga las mallas | RViz de Lyrical no lee `.dae`: usar los `.stl` convertidos. |
| `No transform from [...]` en RViz | El controlador no está publicando `/joint_states`. |
| Mallas con rutas `phantomx_pincher_description` | Otro equipo de la red publica el modelo del KIT. Aislar con `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` y `ROS_DOMAIN_ID`. |
| Los cambios del `xacro` no se ven | La copia instalada está desactualizada: borrar `build/` e `install/` del paquete y recompilar con `--symlink-install`. |
| El robot no se mueve | Revisar que el torque esté activo y que no haya otro nodo publicando `/joint_states`. |

## 9. Referencias

- Guía de ROS 2 Lyrical del curso: <!-- TODO: enlace al repositorio base -->
- KIT PhantomX Pincher: <!-- TODO: enlace -->
