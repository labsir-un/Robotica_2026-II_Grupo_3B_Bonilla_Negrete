# Laboratorio 5 · Control y cinemática del PhantomX Pincher X100

**Universidad Nacional de Colombia · Robótica 2026-II · Grupo 3B**

Emmanuel Bonilla Mitrotti y Samuel David Negrete Lancheros

¿Cómo cambia el recorrido de la pinza si enviamos los mismos ángulos en distinto orden? Partimos de esa pregunta para estudiar el movimiento del brazo desde dos perspectivas. Primero trabajamos con los ángulos de cada motor. Después fijamos una posición para la herramienta y calculamos qué combinación de ángulos permitiría alcanzarla. Aplicamos ambas estrategias a la reproducción de poses, al trazado en RViz y a una coreografía de cinco articulaciones.

[Guía de la práctica](Laboratorio_No__05___2026_II___Cinemática___Pincher_Phantom_X100.pdf) · [Anexo de resultados](INFORME.md) · [Código ROS 2](phantom_ws/) · [Video de poses](https://drive.google.com/file/d/16hH8gpBMndPhnZaZyrMR0ExooaOt2L3Z/view?usp=sharing) · [Video de la coreografía](https://drive.google.com/file/d/1hAZz-Waw5WBRj5BXb9lqKhkHp7jtGzi2/view?usp=sharing)

**Video del grupo 3B en YouTube** · Enlace pendiente.
<!-- Sustituir la línea anterior por el enlace del video de movimiento individual, simultáneo y secuencial, enseñanza de poses y coreografía. -->

**Trabajo compartido.** Agradecemos a Daniel Alberto Rodríguez Porras, Juan David Saldaña Estupiñan y Yeison Esteban Ortega Chacua, del [grupo 2B](https://github.com/labsir-un/Robotica_2026-II_Grupo_2B_Ortega_Rodriguez_Saldana), su colaboración en las prácticas. Las carpetas `Actividad_XX` reúnen código, mediciones y material gráfico de ese trabajo conjunto. En este informe del 3B también analizamos los programas y registros de [nuestro espacio de trabajo](phantom_ws/scripts/). Cuando un ensayo aparece en ambas ubicaciones, lo contamos una sola vez.

## Organización de la práctica

| Etapa | Pregunta que resolvimos |
|---|---|
| [1 a 3 · Montaje](#montaje) | ¿Qué motor corresponde a cada eje y qué distancias describen el brazo? |
| [4 a 6 · Caracterización](#caracterizacion) | ¿Cuánto difiere la lectura de la consigna y qué restricciones aplica el código? |
| [7 a 10 · Trayectorias](#trayectorias) | ¿Cómo influyen el orden, la interpolación y la frecuencia en el movimiento? |
| [11 y 12 · Cinemática](#cinematica) | ¿Cómo pasamos de ángulos a coordenadas y de coordenadas a ángulos? |
| [13 a 15 · Aplicaciones](#aplicaciones) | ¿Cómo repetimos poses, dibujamos figuras y coordinamos el brazo con música? |

```mermaid
flowchart TD
    A[Identificar motores y comprobar la pose inicial] --> B{Tipo de referencia}
    B -->|Articular| C[Definir ángulos y tiempos]
    B -->|Cartesiana| D[Resolver la cinemática inversa]
    D --> E{Hay solución admisible}
    E -->|No| F[Revisar objetivo y modelo]
    F --> B
    E -->|Sí| C
    C --> G[Comprobar límites y trayectoria en simulación]
    G --> H{Prueba aprobada}
    H -->|No| F
    H -->|Sí| I[Enviar la secuencia al controlador]
    I --> J[Registrar estados y comparar con la referencia]
    J --> K[Finalizar la rutina y revisar los resultados]
```

<a id="montaje"></a>

## Actividad 1. Preparación del sistema y visualización

Trabajamos con ROS 2 Lyrical en Ubuntu 26.04. El paquete [pincher_control](phantom_ws/src/pincher_control/) recibe las consignas y publica el estado del brazo. [pincher_description](phantom_ws/src/pincher_description/) define los eslabones, las uniones y las mallas que vemos en RViz. Para comprobar el montaje comparamos la postura física con la representación virtual, prestando especial atención al cero del hombro y del codo.

<img src="images/robot.jpeg" width="540" alt="Montaje del manipulador en la estación de trabajo">

### Puesta en marcha en simulación

Desde la carpeta del laboratorio, con las dependencias de ROS 2 instaladas, compilamos los dos paquetes. El [lanzador](phantom_ws/src/pincher_control/launch/pincher_system.launch.py) selecciona `xl430` por defecto, por lo que indicamos de forma explícita el perfil `ax12a` de la práctica.

```bash
source /opt/ros/lyrical/setup.bash
cd phantom_ws
colcon build --packages-select pincher_description pincher_control
source install/setup.bash
ros2 launch pincher_control pincher_system.launch.py \
  motor_model:=ax12a use_hardware:=false use_meshes:=true
```

En otra terminal, desde la carpeta del laboratorio, se puede verificar la comunicación sin enviar movimientos.

```bash
source /opt/ros/lyrical/setup.bash
source phantom_ws/install/setup.bash
ros2 node info /pincher_controller
ros2 topic echo /joint_states --once
```

| Interfaz del [controlador del 3B](phantom_ws/src/pincher_control/pincher_control/control_servo.py) | Uso |
|---|---|
| `/pincher/command` · `JointState` | Recibe los nombres de las articulaciones y sus consignas en radianes. |
| `/joint_states` · `JointState` | Publica la posición reportada por el controlador. En simulación proviene del modelo. |
| `/pincher/profile_velocity` · `UInt32` | Recibe el valor de velocidad del perfil del motor. Sus unidades difieren de los grados por segundo de las gráficas. |
| `/pincher/torque_enable` · `SetBool` | Atiende solicitudes de activación o desactivación del torque. |

> **Compatibilidad de los programas.** Las actividades 4, 9, 12, 13 y 14 de las carpetas compartidas esperan `/pincher/joint_states_raw`. El controlador incluido en `phantom_ws` publica `/joint_states`. La actividad 4 permite elegir el tópico mediante `state_topic` y la 12 tiene una versión específica del 3B. Las actividades 13 y 14 requieren además las interfaces descritas en sus respectivas secciones. Antes de reproducir un ensayo hay que identificar qué controlador y modelo utiliza.

## Actividad 2. Identificación de los cinco motores

La cadena que determina la pose de la herramienta consta de cuatro articulaciones de giro. El quinto motor modifica la separación de los dedos. Por eso enviamos cinco valores al controlador, aunque para calcular la posición del punto central de la herramienta (TCP) bastan los primeros cuatro.

| ID AX-12A | Nombre en ROS 2 | Coordenada | Efecto sobre el mecanismo |
|---:|---|---|---|
| 1 | `waist` | $q_1$ | Gira la base y orienta el plano de trabajo del brazo. |
| 2 | `shoulder` | $q_2$ | Inclina el eslabón que une el hombro con el codo. |
| 3 | `elbow` | $q_3$ | Cambia el ángulo entre los dos eslabones largos. |
| 4 | `wrist` | $q_4$ | Ajusta la inclinación de la herramienta. |
| 5 | `gripper` | $q_5$ | Abre o cierra la pinza. |

El [perfil AX-12A](phantom_ws/src/pincher_control/config/ax12a.yaml) asigna a los cinco motores una referencia de 512 cuentas y un signo de −1. En la conversión del controlador, un incremento positivo del ángulo articular corresponde a una disminución de la lectura bruta respecto al centro. Esta convención de software deja pendiente la comprobación visual del sentido físico de cada eje.

<img src="images/articulaciones.png" width="570" alt="Ubicación de la base, el hombro, el codo, la muñeca y la pinza">

## Actividad 3. Dimensiones, ejes y plano de planta

Con el brazo extendido identificamos los centros de giro. Medir de eje a eje nos permite relacionar las cotas con las transformaciones de la actividad 11. Tomamos como TCP el punto de referencia de la pinza definido en el modelo.

| Cota | Extremos de la medida | mm |
|---|---|---:|
| $L_1$ | Referencia inferior del montaje al hombro | 129.77 |
| $L_2$ | Hombro al codo | 104.74 |
| $L_3$ | Codo a la muñeca | 104.50 |
| $L_4$ | Muñeca a la referencia de la pinza | 73.54 |
| $W_e$ | Ancho exterior de la pinza | 79.64 |
| $W_i$ | Abertura interior | 40.39 |

<img src="images/medidas.png" width="520" alt="Cotas tomadas con el brazo extendido">

![Vista superior de la estación y esquema lateral del brazo](images/geometria_3b.svg)

La vista superior sitúa los orígenes de los componentes según [robot.xacro](phantom_ws/src/pincher_description/urdf/robot.xacro). Los puntos indican ubicaciones de referencia, sin representar la huella completa de cada objeto. La vista lateral utiliza las cotas del modelo medido. En ella, $r$ es la distancia radial con signo y $z$ la altura. El giro de la base orienta el plano $r,z$ respecto a los ejes $x,y$.

<a id="caracterizacion"></a>

## Actividad 4. Pruebas de movimiento independiente

El [programa de movimiento individual](Actividad_04/movimiento_individual.py) lee el ángulo inicial del eje seleccionado y lo usa como referencia de retorno. Para cada uno de los tres destinos, divide el recorrido en pasos de hasta 5° y exige tres lecturas consecutivas dentro de una tolerancia de 0.6° para confirmar cada paso. Si pasan 8 s sin confirmación, interrumpe la prueba. Volver a la referencia entre destinos permite detectar fallos que no aparecerían al revisar únicamente el punto final.

Cada par de la tabla expresa **consigna → lectura**, en grados.

| Eje | Prueba 1 | Prueba 2 | Prueba 3 | Mayor error absoluto | Retorno |
|---|---|---|---|---:|---|
| Base | 20 → 19.94 | 30 → 29.91 | −20 → −19.94 | 0.09° | Confirmado |
| Hombro | −10 → −10.26 | 10 → 10.26 | −20 → −20.53 | 0.53° | Confirmado |
| Codo | 5 → 5.28 | −5 → −4.69 | −10 → −10.26 | 0.31° | Interrumpido |

Las nueve lecturas entraron en tolerancia. El codo ilustra por qué conviene distinguir llegada y retorno. Alcanzó los tres destinos, pero la secuencia se interrumpió al volver. Para la muñeca y la pinza se propusieron respectivamente (20, −20, 30)° y (−20, 10, −40)°. No disponemos de lecturas de esas dos pruebas individuales. La siguiente actividad sí incluye registros de los cinco motores.

## Actividad 5. Calibración del cero

Para cada eje comparamos cinco consignas con el promedio de diez lecturas por consigna. Definimos el error como $e_i=q_{d,i}-q_{m,i}$. Un valor positivo indica que la lectura quedó por debajo de lo solicitado. Usamos la media con signo para estimar el sesgo y el máximo de $|e_i|$ para identificar el peor punto.

La corrección se suma al ángulo pedido antes de convertirlo a cuentas del motor. La media de las cinco diferencias y el error medido justo en 0° son cantidades distintas. Por ejemplo, el codo presentó una media cercana a cero aunque la lectura central difería en 0.293°.

| Eje | Ajuste `zero_offsets_deg` | Media antes → después | Máximo absoluto antes → después |
|---|---:|---:|---:|
| Base | +0.10° | 0.100 → −0.047° | 0.381 → 0.469° |
| Hombro | −0.12° | −0.123 → −0.059° | 1.672 → 1.935° |
| Codo | 0.00° | 0.000 → −0.047° | 0.997 → 0.968° |
| Muñeca | +0.39° | 0.393 → 0.053° | 0.997 → 0.704° |
| Pinza | +0.08° | 0.082 → 0.059° | 0.411 → 0.411° |

![Consignas y lecturas iniciales para los cinco motores](Actividad_05/calibracion.png)
![Consignas y lecturas después de aplicar los desplazamientos de cero](Actividad_05/calibracion_corregida.png)

La muñeca mostró la mayor reducción del sesgo. En el hombro, en cambio, la media se acercó a cero mientras el mayor error creció hasta 1.935° en la consigna de −40°. Una compensación constante puede desplazar el conjunto de lecturas, pero deja sin resolver las diferencias que dependen del ángulo.

[Adquisición](Actividad_05/calibracion_medir.py) · [Análisis](Actividad_05/calibracion_analisis.py) · [CSV inicial](Actividad_05/calibracion.csv) · [CSV corregido](Actividad_05/calibracion_corregida.csv)

## Actividad 6. Restricciones articulares

Comparamos los intervalos del [solucionador compartido](Actividad_12/cinematica_inversa.py), el [solucionador del 3B](phantom_ws/scripts/cinematica_inversa.py) y el [programa de enseñanza](Actividad_13/actividad_13.py). La tabla indica los filtros que aplica cada programa, en grados.

| Eje | Inversa compartida | Inversa 3B | Enseñanza |
|---|---:|---:|---:|
| Base | −150 a 150 | −150 a 150 | −150 a 150 |
| Hombro | −75 a 30 | −75 a 50 | −75 a 30 |
| Codo | −85 a 60 | −130 a 130 | −85 a 65 |
| Muñeca | −80 a 90 | −80 a 90 | −80 a 90 |
| Pinza | −60 a 30 | −60 a 30 | −60 a 30 |

La diferencia importa al reproducir el laboratorio. La tercera postura de la guía pide 35° en el hombro, 5° por encima del máximo de la inversa compartida. La calibración también incluye consignas de 40° en hombro y pinza. Los programas de las actividades 7 y 8 publican sus listas directamente y no pasan por el filtro de la inversa.

No hay mediciones de los topes que permitan cuantificar el margen físico de cada eje. Por ello tratamos estos intervalos como restricciones de software. La comprobación de interferencias con el mástil, la mesa y los eslabones exige revisar también el recorrido intermedio siguiendo las condiciones de la guía.

<a id="trayectorias"></a>

## Actividad 7. Un mensaje para cinco articulaciones

En [secuencias.py](phantom_ws/scripts/secuencias.py) preparamos un mensaje `JointState` con cinco nombres y cinco posiciones. El programa convierte los ángulos de grados a radianes y espera a que haya un suscriptor antes de publicar. Numeramos las configuraciones como en la guía, contando HOME como la primera.

| Configuración | Base | Hombro | Codo | Muñeca | Pinza |
|---|---:|---:|---:|---:|---:|
| 1 · HOME | 0° | 0° | 0° | 0° | 0° |
| 2 | 25° | 25° | 20° | −20° | 0° |
| 3 | −35° | 35° | −30° | 30° | 0° |
| 4 | 85° | −20° | 55° | 25° | 0° |
| 5 | 80° | −35° | 55° | −45° | 0° |

La secuencia programada es **1 → 2 → 1 → 3 → 1 → 4 → 1 → 5 → 1**. El retorno intermedio permite observar cada cambio desde una referencia común. La pausa de 7.5 s separa las publicaciones. El script no comprueba cuándo termina cada eje, así que ese intervalo no mide el tiempo de desplazamiento. Aunque los cinco destinos viajan juntos, un motor que recorre pocos grados puede terminar antes que los demás.

## Actividad 8. La misma pose, eje por eje

Para aislar el efecto del orden utilizamos la configuración 4 en [rutina4.py](phantom_ws/scripts/rutina4.py). La base gira hasta 85°, el hombro va a −20°, el codo a 55° y la muñeca a 25°. La última orden mantiene la pinza en 0°. El regreso a HOME recorre los ejes en orden inverso.

Después de cada envío, el nodo consulta `/joint_states`. Si la diferencia es de 2° o menos, pasa al siguiente eje. Al cumplirse 10 s sin confirmación, imprime una advertencia y continúa. Por eso, completar el programa no demuestra por sí mismo que se alcanzaron las cinco consignas.

| Aspecto | Envío simultáneo | Envío secuencial |
|---|---|---|
| Tiempo | Los desplazamientos pueden solaparse. | Las esperas de los ejes se acumulan. |
| Recorrido del TCP | Depende de la evolución conjunta de los ángulos. | Pasa por posturas intermedias determinadas por el orden. |
| Continuidad | Los motores pueden llegar en instantes distintos. | Cada cambio de eje introduce una transición perceptible. |

La comparación es cualitativa. Sin marcas de tiempo de ambas ejecuciones no podemos dar una diferencia en segundos. Para controlar cómo evoluciona cada ángulo durante el recorrido, en la siguiente prueba sustituimos la orden de destino por una sucesión de referencias.

## Actividad 9. Comparación de la interpolación lineal y quíntica

El [generador de trayectorias](Actividad_09/interpolacion.py) calcula la posición intermedia a partir de la lectura inicial $q_i$, el destino $q_f$ y la fracción de tiempo transcurrido $u=t/T$.

$$
q(t)=q_i+(q_f-q_i)s(u),\qquad 0\leq u\leq1
$$

- **Lineal.** Con $s(u)=u$, la velocidad es constante durante el tramo y cambia de forma abrupta al partir y detenerse.
- **Quíntica.** Con $s(u)=10u^3-15u^4+6u^5$, la velocidad y la aceleración se anulan en ambos extremos. A igualdad de tiempo y desplazamiento, su velocidad máxima en la mitad del recorrido es 1.875 veces la lineal.

El [nodo de ensayo](Actividad_09/interpolacion_ros.py) fija el objetivo en $(50,-25,25,-40)°$, conserva la apertura de la pinza y actualiza la referencia cada 50 ms durante 3 s. Los dos segundos siguientes permiten observar el asentamiento. Para medir el seguimiento usamos solo las muestras del movimiento, con $\mathrm{RMSE}=\sqrt{\frac{1}{N}\sum_{i=1}^{N}(q_{d,i}-q_{m,i})^2}$.

![Perfiles medidos y solicitados en los cuatro ejes](Actividad_09/resultados_actividad9/comparacion_posiciones.png)
![Error articular a lo largo del movimiento y del asentamiento](Actividad_09/resultados_actividad9/comparacion_errores.png)

| Eje | RMSE lineal | RMSE quíntico | Error absoluto final en ambos ensayos |
|---|---:|---:|---:|
| Base | 9.901° | 13.350° | 0.440° |
| Hombro | 4.545° | 5.866° | 0.513° |
| Codo | 5.038° | 6.379° | 0.953° |
| Muñeca | 7.128° | 9.729° | 0.176° |

El perfil lineal produjo menor RMSE en los cuatro ejes. La quíntica suavizó los extremos de la referencia, pero exigió mayor velocidad en el tramo central. Para la base, el error durante el movimiento pasó de 9.901° a 13.350°, aunque ambas pruebas terminaron a 0.440° del objetivo. Revisar solo la última muestra habría ocultado esa diferencia.

[Ensayo lineal](Actividad_09/resultados_actividad9/ensayo_lineal.csv) · [Ensayo quíntico](Actividad_09/resultados_actividad9/ensayo_quintica.csv) · [Métricas](Actividad_09/resultados_actividad9/rmse.csv)

## Actividad 10. Seguimiento de una referencia sinusoidal

En [sinusoidal.py](phantom_ws/scripts/sinusoidal.py) elegimos el codo y centramos la oscilación en 0°. Cada combinación dura tres ciclos. La referencia se publica a 50 Hz y su velocidad máxima depende del producto de la amplitud por la frecuencia.

$$
q(t)=q_0+A\sin(2\pi ft),\qquad |\dot q|_{\max}=2\pi fA
$$

| Amplitud | Frecuencia | Duración | Velocidad pico teórica | Error máximo | RMSE |
|---:|---:|---:|---:|---:|---:|
| 20° | 0.1 Hz | 30 s | 12.57°/s | 6.095° | 3.729° |
| 20° | 0.2 Hz | 15 s | 25.13°/s | 11.549° | 6.998° |
| 35° | 0.1 Hz | 30 s | 21.99°/s | 10.406° | 6.371° |
| 35° | 0.2 Hz | 15 s | 43.98°/s | 20.293° | 12.415° |

![Comparación de las cuatro referencias sinusoidales con las lecturas del codo](Actividad_10/sinusoidal.png)

Con 35° de amplitud, duplicar la frecuencia redujo a la mitad el tiempo disponible por ciclo y elevó el RMSE de 6.371° a 12.415°. También se observa una diferencia útil entre ensayos de distinta amplitud. Con 20° a 0.2 Hz el error fue mayor que con 35° a 0.1 Hz, en el mismo orden que las velocidades pico. La amplitud por sí sola explica poco sobre la dificultad del seguimiento.

La tabla reproduce el [resumen de los cuatro ensayos](Actividad_10/sinusoidal_resumen.csv). En el [anexo](INFORME.md#senales) calculamos las métricas de los otros nueve archivos y distinguimos las diferentes tasas de muestreo.

<a id="cinematica"></a>

## Actividad 11. De los ángulos a la pose de la herramienta

Usamos la convención Denavit–Hartenberg estándar en [cinematica_directa.py](Actividad_11/cinematica_directa.py). Cada fila representa la transformación $A_i=R_z(\theta_i)T_z(d_i)T_x(a_i)R_x(\alpha_i)$. Los signos de $a_i$ dependen de la orientación asignada a los ejes locales.

| Marco | $\theta_i$ | $d_i$ (mm) | $a_i$ (mm) | $\alpha_i$ |
|---|---|---:|---:|---:|
| 1 | $q_1$ | 129.77 | 0 | −90° |
| 2 | $q_2+90°$ | 0 | −104.74 | 0° |
| 3 | $q_3$ | 0 | −104.50 | 0° |
| 4 | $q_4-90°$ | 0 | 0 | 90° |
| TCP | 0 | 73.54 | 0 | 0° |

Multiplicamos las cuatro matrices y trasladamos la herramienta a lo largo del último eje $z$. La última columna da la posición y del bloque de rotación extraemos los ángulos de balanceo, cabeceo y guiñada (RPY). Para comprobar el resultado también podemos proyectar los eslabones en el plano radial, con $\phi=q_2+q_3+q_4$.

$$
\begin{aligned}
r &= L_2\sin q_2 + L_3\sin(q_2+q_3)+L_4\sin\phi \\
x &= r\cos q_1,\qquad y=r\sin q_1 \\
z &= L_1+L_2\cos q_2+L_3\cos(q_2+q_3)+L_4\cos\phi
\end{aligned}
$$

### Comparación de las cinco configuraciones

Calculamos la primera columna de posiciones con el modelo DH y la segunda con la [función del 3B que representa la geometría de RViz](phantom_ws/scripts/cinematica_inversa.py). En esta última, el eje de la base está desplazado 0.3125 mm en $x$ respecto a `baseFija_link`. Las dos columnas son cálculos. No contamos con capturas de TF para estas cinco posturas que permitan contrastarlas con una lectura directa en RViz.

| Configuración | XYZ del modelo DH (mm) | XYZ del modelo 3B (mm) | RPY del modelo DH (°) |
|---|---|---|---|
| 1 | 0.00, 0.00, 412.55 | 0.31, 0.00, 418.54 | 0, 0, 0 |
| 2 | 135.25, 63.07, 365.24 | 130.36, 60.64, 373.18 | 0, 25, 25 |
| 3 | 91.22, −63.88, 379.91 | 88.72, −61.90, 386.87 | 0, 35, −35 |
| 4 | 7.65, 87.47, 350.56 | 7.87, 86.40, 357.78 | 0, 60, 85 |
| 5 | −9.62, −54.57, 380.42 | −9.09, −53.30, 387.65 | 0, −25, 80 |

En HOME la diferencia de altura es 5.99 mm. Se obtiene al sumar las cuatro cotas de cada modelo, incluso con los ángulos exactamente en cero. Atribuirla a los motores confundiría una diferencia geométrica con un error de seguimiento.

Para reproducir la columna DH desde la raíz del laboratorio, sin publicar comandos, basta con ejecutar `python3 Actividad_11/cinematica_directa.py` e introducir `a7`.

## Actividad 12. De una pose cartesiana a los ángulos del brazo

La entrada del [solucionador geométrico](Actividad_12/cinematica_inversa.py) es $(x,y,z,\phi)$. La orientación queda limitada a la inclinación $\phi$ en el plano del brazo. La apertura de la pinza se conserva. Para un mismo punto pueden existir varias posturas, de modo que también necesitamos conocer los ángulos actuales.

1. **Orientar la base.** Calculamos $q_1=\operatorname{atan2}(y,x)$ y $r=\sqrt{x^2+y^2}$. También evaluamos la base girada 180° con radio negativo. Si el objetivo está sobre el eje de giro, conservamos el ángulo de la base. En el modelo 3B, primero restamos a $x$ el desplazamiento de 0.3125 mm.
2. **Localizar la muñeca.** Restamos la proyección de la herramienta al objetivo. Las coordenadas relativas al hombro son $a=r-L_4\sin\phi$ y $b=z-L_1-L_4\cos\phi$.
3. **Resolver el codo.** Aplicamos la ley de cosenos. Si $|D|>1$ más allá de la tolerancia numérica, esa rama queda fuera del alcance geométrico.

$$
D=\frac{a^2+b^2-L_2^2-L_3^2}{2L_2L_3},
\qquad q_3=\operatorname{atan2}\left(\pm\sqrt{1-D^2},D\right)
$$

Los dos signos representan las alternativas de codo arriba y abajo, identificadas en el programa por el signo de $q_3$. Cuando la raíz vale cero, las dos soluciones coinciden. Para completar cada postura calculamos los ángulos restantes.

$$
q_2=\operatorname{atan2}(a,b)-\operatorname{atan2}(L_3\sin q_3,L_2+L_3\cos q_3),
\qquad q_4=\phi-q_2-q_3
$$

Comprobamos los límites y reconstruimos la pose por cinemática directa. Entre las soluciones válidas elegimos la más cercana en espacio articular. Si ninguna supera los filtros, el programa informa que no hay solución admisible. Esto puede ocurrir incluso si el punto está dentro del alcance geométrico.

### Ejecución y confirmación de la pose

Los dos nodos generan una transición quíntica de 5 s a 10 Hz. Antes del movimiento revisan el desplazamiento máximo de 50° por eje y durante la ejecución supervisan el error de seguimiento con un umbral de 5°. Al terminar esperan hasta 10 s para confirmar la postura. **El programa compartido usa una tolerancia final de 1° y el del 3B usa 2.5°.** Esta diferencia también afecta la comparación entre series.

### Resultados de las dos implementaciones

El [nodo compartido](Actividad_12/actividad_12.py) y la [versión del 3B](phantom_ws/scripts/actividad_12.py) utilizan distintas fuentes de estado y cotas. Para cada fila del CSV reconstruimos el TCP desde los ángulos reportados mediante la función directa correspondiente. Así pudimos identificar qué modelo explica cada registro.

| Serie | $L_1,L_2,L_3,L_4$ (mm) | Llegadas confirmadas | Error medio de posición | Máximo | Error medio de inclinación |
|---|---|---:|---:|---:|---:|
| [Actividad 12](Actividad_12/resultados_actividad_12.csv) | 129.77, 104.74, 104.50, 73.54 | 25 de 28 | 3.235 mm | 10.421 mm | 0.687° |
| [Espacio de trabajo 3B](phantom_ws/scripts/resultados_actividad_12.csv) | 146, 99.50, 99.50, 73.54 | 3 de 3 | 4.701 mm | 8.007 mm | 1.336° |

En la serie del 3B se repitió el objetivo $(130.36,60.64,373.18)$ mm con 25° de inclinación. En la primera ejecución el error estimado fue de 0.303 mm y en la segunda de 5.794 mm. Ambas quedaron confirmadas. La llegada se decide en espacio articular y varias desviaciones pequeñas pueden acumularse en la punta del brazo.

La serie corta contiene solo dos objetivos distintos. Por eso evitamos usar sus tres confirmaciones para comparar la precisión de los dos modelos. Además, las coordenadas proceden de las lecturas articulares y la geometría elegida. Medir la precisión absoluta requeriría una referencia externa de la herramienta. [Consultar los 31 registros](INFORME.md#inversa).

<a id="aplicaciones"></a>

## Actividad 13. Enseñanza y reproducción de poses

En el [programa de enseñanza](Actividad_13/actividad_13.py) una pose es una lista de cinco ángulos con un nombre único. Al guardarla, el nodo toma la lectura articular actual. Así la secuencia conserva la postura que reportó el controlador, incluso si hubo una pequeña diferencia frente a la consigna.

```mermaid
flowchart LR
    A[Leer las cinco articulaciones] --> B[Validar nombre y límites]
    B --> C[Guardar pose en YAML]
    C --> D{Otra pose}
    D -->|Sí| A
    D -->|No| E[Planificar tiempos y velocidades]
    E --> F[Solicitar confirmación y reproducir]
    F --> G{Llegó a la pose}
    G -->|Sí| H[Siguiente pose o fin]
    G -->|Interrupción o fallo| I[Detener secuencia]
```

El menú permite consultar, guardar, listar y eliminar poses, ejecutar una sola o recorrerlas en el orden de registro. La tecla **Q** interrumpe la reproducción. El archivo `poses_actividad_13.yaml` conserva los nombres de las articulaciones, las unidades, el tiempo de transición y la secuencia. El programa rechaza nombres vacíos o duplicados al leer el archivo.

Para cada tramo se toma el eje de mayor desplazamiento. Si el tiempo solicitado obligara a superar el 95 % de la velocidad configurada, se prolonga la transición y se recalculan las velocidades de los cinco ejes.

$$
T=\max\left(T_{\mathrm{pedido}},\frac{\max_i|\Delta q_i|}{0.95\,v_{\max}}\right),
\qquad v_i=\frac{|\Delta q_i|}{T}
$$

El valor inicial es 5 s y el mínimo solicitado es 3 s. El planificador usa 12°/s para el modo físico y 35°/s para simulación. Por ejemplo, un desplazamiento de 60° en modo físico pide al menos 5.26 s, aun si el usuario solicita 5 s.

El nodo recibe `/pincher/joint_states_raw`, publica `/pincher/teach_command` y espera la respuesta de `/pincher/teach_ack`. Estas interfaces de enseñanza requieren el controlador empleado en la práctica. El controlador básico del 3B no implementa ese intercambio. El [video de reproducción de poses](https://drive.google.com/file/d/16hH8gpBMndPhnZaZyrMR0ExooaOt2L3Z/view?usp=sharing) muestra la ejecución. Sin el YAML de la sesión no podemos reconstruir los valores de las ocho poses solicitadas en la guía.

## Actividad 14. Trazado virtual en RViz

El [generador de puntos](Actividad_14/trazado_figura.py) fija el centro en $(150,0,274)$ mm y la inclinación en 45°. El [programa de trazado](Actividad_14/trazado_ros_figuras_home.py) aproxima la herramienta al primer punto, recorre la figura y regresa a HOME. Para cada referencia resuelve la [inversa del modelo virtual](Actividad_12/cinematica_rviz.py), con longitudes de 54, 99.5, 99.5 y 83.5 mm. Este tercer conjunto de cotas corresponde al modelo de trazado.

En el cuadrado y el triángulo interpolamos entre vértices consecutivos. En el círculo variamos el ángulo de 180° a 540° para dar una vuelta desde el extremo izquierdo. El radio es de 20 mm. La referencia se actualiza cada 0.05 s y el marcador de RViz se publica en `/actividad14/trazado`.

El programa obtiene la posición virtual mediante la transformación TF entre `phantomx_pincher_arm_base_link` y `phantomx_pincher_end_effector`. En cada muestra calcula la distancia tridimensional $e=\lVert p_{\mathrm{ref}}-p_{\mathrm{TF}}\rVert_2$. Las gráficas de la izquierda permiten ver el contorno en XY. Las de la derecha muestran cuándo se separó la trayectoria de la referencia, incluida la componente vertical.

| Figura | Tamaño | Tiempo nominal | Puntos pedidos | Muestras TF | RMSE | Máximo |
|---|---|---:|---:|---:|---:|---:|
| Cuadrado | Lado 40 mm | 16 s | 321 | 210 | 0.660 mm | 1.274 mm |
| Triángulo equilátero | Lado 34 mm | 12 s | 241 | 169 | 0.595 mm | 1.101 mm |
| Círculo | Radio 20 mm | 16 s | 321 | 207 | 0.645 mm | 1.474 mm |

### Cuadrado

<img src="Actividad_14/resultados_actividad14/cuadrado_20261212_172157_482036/comparacion_xy.png" alt="Cuadrado en el plano XY" width="48%"> <img src="Actividad_14/resultados_actividad14/cuadrado_20261212_172157_482036/error_cartesiano.png" alt="Cuadrado, error espacial en el tiempo" width="48%">

### Triángulo

<img src="Actividad_14/resultados_actividad14/triangulo_20261212_170545_483646/comparacion_xy.png" alt="Triángulo en el plano XY" width="48%"> <img src="Actividad_14/resultados_actividad14/triangulo_20261212_170545_483646/error_cartesiano.png" alt="Triángulo, error espacial en el tiempo" width="48%">

### Círculo

<img src="Actividad_14/resultados_actividad14/circulo_20261212_172311_160954/comparacion_xy.png" alt="Círculo en el plano XY" width="48%"> <img src="Actividad_14/resultados_actividad14/circulo_20261212_172311_160954/error_cartesiano.png" alt="Círculo, error espacial en el tiempo" width="48%">

El triángulo tuvo el menor RMSE de los tres trazados seleccionados. El círculo presentó el mayor pico, aunque su RMSE fue menor que el del cuadrado. El número de muestras TF difiere del número de órdenes, por lo que calculamos los errores usando los pares de referencia y posición de cada fila de `trazado_tf.csv`.

La evidencia de esta actividad consiste en las gráficas y los [seis registros de simulación](INFORME.md#trazados). Los resultados describen el seguimiento virtual. Las [instrucciones de RViz](Actividad_14/README.md) especifican los marcos y el tópico requeridos para reproducirlo.

## Actividad 15. Coreografía de «Pedro»

En [coreografia_pedro.py](phantom_ws/scripts/coreografia_pedro.py) usamos el pulso musical como referencia común para los cinco motores. El [audio](phantom_ws/scripts/Audio_pedro.mp3) tiene un tempo de 151 pulsos por minuto. Cada pulso dura $60/151\approx0.397$ s y el primero está situado a 0.18 s del inicio. Con 306 pulsos, la rutina dura aproximadamente **121.8 s**.

En cada sección asignamos a cada motor un centro $c$, una amplitud $A$, un periodo $P$ en pulsos y una fase $\delta$. Para el pulso local $b$ la referencia es

$$
q(b)=c+A\cos\left(2\pi\left(\frac{b}{P}+\delta\right)\right).
$$

El cambio de sección combina el patrón anterior y el siguiente con el peso $w(u)=3u^2-2u^3$. Así, el primer estribillo amplía el recorrido de la base y la pausa del pulso 137 mantiene la postura $(0,8,8,5,30)°$ antes de retomar el ritmo. La entrada y la salida tienen rampas de siete y ocho pulsos, respectivamente.

| Instante aproximado | Evento programado |
|---:|---|
| 0.18 s | Comienza la introducción desde HOME. |
| 16.07 s | Entra el primer verso. |
| 42.30 s | Aumenta la amplitud en el estribillo. |
| 54.62 a 55.17 s | Se introduce la pausa y se retoma el estribillo. |
| 67.41 s | El segundo verso cambia el patrón de la base. |
| 84.02 a 94.75 s | Se reduce el movimiento y se prepara el estribillo final. |
| 121.77 s | Termina el regreso a HOME. |

![Ángulos programados para las cinco articulaciones a lo largo de la canción](Actividad_15/coreografia.png)

La validación numérica muestrea la trayectoria a 20 Hz. Para repetirla sin activar ROS 2 ni enviar órdenes al robot, el programa ofrece el modo `--probar`. Este modo requiere Matplotlib para generar la gráfica.

```bash
python3 Actividad_15/coreografia_pedro.py --probar
```

| Articulación | Intervalo programado | Pico calculado | Límite de velocidad del programa |
|---|---:|---:|---:|
| Base | −32° a 32° | 126.3°/s | 150°/s |
| Hombro | −5° a 20° | 94.3°/s | 150°/s |
| Codo | −6° a 22° | 110.0°/s | 150°/s |
| Muñeca | −18° a 18° | 141.4°/s | 150°/s |
| Pinza | −15° a 30° | 210.1°/s | 220°/s |

El validador detectó que la señal original de la pinza sobrepasaba el máximo angular programado y la recortó a 30°. Los picos de la tabla corresponden a las consignas después del recorte. La rutina calcula una altura mínima de 309 mm con su propia referencia vertical de 44.17 mm. Ese valor pertenece al chequeo interno de la coreografía y no se compara directamente con las alturas de la actividad 11.

[Ver la ejecución de la coreografía](https://drive.google.com/file/d/1hAZz-Waw5WBRj5BXb9lqKhkHp7jtGzi2/view?usp=sharing)

## Conclusiones del grupo 3B

- **Calibración.** El ajuste de la muñeca redujo el sesgo de 0.393° a 0.053°. El hombro mostró por qué también hay que revisar los extremos del intervalo, pues su error máximo aumentó después de la corrección.
- **Seguimiento.** Los perfiles lineal y quíntico terminaron con el mismo error por eje. Durante el movimiento, la base tuvo 3.449° más de RMSE con la quíntica. Para elegir una interpolación conviene evaluar la velocidad exigida en el tramo central además de la suavidad al arrancar y frenar.
- **Cinemática.** Pudimos reconstruir las 31 posiciones estimadas de la actividad 12 al usar las cotas propias de cada serie. Para contrastar esos resultados con el movimiento físico hay que fijar primero el mismo origen, la misma herramienta y una medición independiente del TCP.

<!-- Conclusiones individuales de la guía. Añadir aquí las reflexiones personales de Emmanuel y Samuel antes de entregar. -->

## Material de consulta

[Especificaciones del PhantomX Pincher](PhantomXPincherSpecifications-Toquica.pdf) · [Ficha del PincherX-100](PincherX-100.pdf) · [Anexo de mediciones y registros](INFORME.md)
