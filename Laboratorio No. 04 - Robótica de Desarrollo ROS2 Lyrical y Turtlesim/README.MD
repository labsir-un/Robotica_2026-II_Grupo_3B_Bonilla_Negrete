# Laboratorio 4 · ROS 2 Lyrical y Turtlesim

**Universidad Nacional de Colombia · Robótica 2026-II · Grupo 3B**

Emmanuel Bonilla Mitrotti y Samuel David Negrete Lancheros

**[Ver la exposición del laboratorio 4 en YouTube](https://www.youtube.com/watch?v=z0sqTr4vodU)**

En esta práctica controlamos dos tortugas con dos programas de Python. Una recibe órdenes del teclado y dibuja figuras o letras. La otra calcula cómo acercarse a la primera a partir de las posiciones que publica Turtlesim. El objetivo fue comparar qué podemos resolver con velocidades y tiempos conocidos, y cuándo necesitamos medir la posición para corregir el movimiento.

[Conexiones](#conexiones) · [Teclado](#teclado) · [Figuras](#figuras) · [Recorrido y letras](#letras) · [Seguimiento](#seguimiento) · [Ejecución e inspección](#ejecucion) · [Evidencias](#evidencias)

<a id="conexiones"></a>

## Cómo se conectan los tres nodos

`turtle1` y `turtle2` son dos entidades dentro del mismo nodo `/turtlesim`. Cada una tiene sus propios tópicos de pose y velocidad. Por eso podemos dirigirlas de manera independiente aunque compartan la ventana del simulador.

En [setup.py](src/my_turtle_controller/setup.py) registramos los ejecutables `move_turtle` y `follow_turtle`. Al ejecutar uno de ellos, ROS 2 llama a la función `main()` del archivo correspondiente. Allí se inicializa `rclpy`, se crea el nodo y `rclpy.spin()` atiende los mensajes, los temporizadores y las respuestas de los servicios. El [manifiesto del paquete](src/my_turtle_controller/package.xml) declara las dependencias de Python y de las interfaces ROS 2.

| Ejecutable | Nodo | Responsabilidad |
|---|---|---|
| `turtlesim_node` | `/turtlesim` | Aplica velocidades, actualiza las poses y atiende los servicios. |
| [move_turtle.py](src/my_turtle_controller/my_turtle_controller/move_turtle.py) | `/turtle_controller` | Lee el teclado y decide cómo mover a `turtle1`. |
| [follow_turtle.py](src/my_turtle_controller/my_turtle_controller/follow_turtle.py) | `/turtle_follower` | Compara las dos poses y calcula la velocidad de `turtle2`. |

### Tópicos y mensajes

Las flechas continuas representan los tópicos. Las discontinuas indican qué nodo solicita cada servicio al simulador. Para mantener el diagrama legible omitimos las flechas de respuesta de los servicios.

```mermaid
flowchart LR
    K[Teclado] --> C["/turtle_controller"]
    C -->|"/turtle1/cmd_vel · Twist"| S["/turtlesim"]
    S -->|"/turtle1/pose · Pose"| C
    S -->|"/turtle1/pose · Pose"| F["/turtle_follower"]
    S -->|"/turtle2/pose · Pose"| F
    F -->|"/turtle2/cmd_vel · Twist"| S
    C -.->|"/turtle1/set_pen"| S
    C -.->|"/turtle1/teleport_absolute"| S
    F -.->|"/spawn"| S
```

Por ejemplo, cuando desplazamos a la líder, el seguidor se entera por el cambio de pose que publica el simulador. Los dos programas funcionan sin una conexión directa entre ellos. Esto permite que `turtle2` responda igual ante una flecha, un dibujo automático o un teletransporte.

| Tópico | Publicador | Suscriptores | Contenido |
|---|---|---|---|
| `/turtle1/cmd_vel` | `/turtle_controller` | `/turtlesim` | Velocidad que debe aplicar la líder. |
| `/turtle1/pose` | `/turtlesim` | `/turtle_controller` y `/turtle_follower` | Estado de la líder, usado para dibujar y para seguirla. |
| `/turtle2/cmd_vel` | `/turtle_follower` | `/turtlesim` | Velocidad calculada para acercarse a la líder. |
| `/turtle2/pose` | `/turtlesim` | `/turtle_follower` | Estado de la seguidora para corregir su avance y su giro. |

En el [constructor de la líder](src/my_turtle_controller/my_turtle_controller/move_turtle.py#L27-L53) se crean los dos extremos de su comunicación con Turtlesim.

```python
self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
self.create_subscription(Pose, '/turtle1/pose', self.update_pose, 10)
```

El nombre del tópico indica **por dónde** circula el mensaje y su tipo indica **qué campos** contiene. El `10` especifica la profundidad del historial de mensajes. Las frecuencias de cálculo las fijan los temporizadores.

- **`turtlesim_msgs/msg/Pose`** contiene `x`, `y`, `theta`, `linear_velocity` y `angular_velocity`. Los controladores usan los tres primeros campos. Al recibir una pose, la función de suscripción guarda la última muestra y el temporizador la consulta en el siguiente cálculo.
- **`geometry_msgs/msg/Twist`** contiene dos vectores de velocidad. En [publish_velocity()](src/my_turtle_controller/my_turtle_controller/move_turtle.py#L196-L201) asignamos el avance $v$ a `linear.x` y el giro $\omega$ a `angular.z`. Las otras componentes permanecen en cero.

El avance se mide en unidades del lienzo por segundo y el giro en radianes por segundo. El eje $x$ de la tortuga apunta hacia donde mira. Al proyectar el avance sobre los ejes de la ventana se obtiene el modelo cinemático

$$
\dot{x}=v\cos\theta,\qquad
\dot{y}=v\sin\theta,\qquad
\dot{\theta}=\omega.
$$

Por ejemplo, con $\theta=\pi/2$ y $v=2$, la tortuga sube a razón de 2 unidades/s aunque el mensaje solo tenga velocidad lineal en su eje local $x$.

### Servicios y respuestas

Para cambiar un estado puntual, el nodo cliente construye una solicitud y `/turtlesim` responde. Los tres tipos pertenecen a `turtlesim_msgs/srv`.

| Acción | Cliente y servicio | Solicitud y efecto |
|---|---|---|
| **R** | `/turtle_controller` → `/turtle1/teleport_absolute` | `TeleportAbsolute` lleva a la líder a $(5.544445,5.544445)$ con $\theta=0$ tras cancelar el movimiento. El dibujo previo permanece. |
| **P** | `/turtle_controller` → `/turtle1/set_pen` | `SetPen` alterna `off` entre 1 y 0, con color RGB (179, 184, 255) y grosor 3. La tortuga puede moverse con el lápiz apagado. |
| Creación de la seguidora | `/turtle_follower` → `/spawn` | `Spawn` pide crear `turtle2` en $(2,2)$ con $\theta=0$ cuando hay datos recientes de la líder y faltan los de la seguidora. |

Las [llamadas de R y P](src/my_turtle_controller/my_turtle_controller/move_turtle.py#L161-L195) usan `call_async()`. Mientras llega la respuesta, el nodo sigue atendiendo el teclado. Para evitar invertir dos veces el estado del lápiz, `toggle_pen()` ignora otra pulsación si hay una petición pendiente y `finish_pen_toggle()` cambia el estado local solo cuando la respuesta llega sin error.

<a id="teclado"></a>

## Del teclado a la velocidad

El [controlador de teclado](src/my_turtle_controller/my_turtle_controller/move_turtle.py#L19-L73) usa `curses` con `nodelay(True)`. Así, `getch()` devuelve el control inmediatamente cuando no hay una tecla disponible. El temporizador llama a `update()` cada 0.02 s, es decir, a una frecuencia nominal de $1/0.02=50$ Hz.

El diccionario `KEY_VELOCITIES` contiene los pares $(v,\omega)$ de las flechas. Al recibir una, el controlador cancela el dibujo activo, publica el par y fija el instante de parada con `monotonic() + 0.20`. Otra pulsación renueva el plazo. Para una pulsación aislada, el efecto ideal se calcula con $\Delta s=v\,\Delta t$ y $\Delta\theta=\omega\,\Delta t$.

| Tecla | $v$ (unidades/s) | $\omega$ (rad/s) | Efecto en 0.20 s |
|---|---:|---:|---|
| ↑ | 2 | 0 | Avanza 0.40 unidades. |
| ↓ | −2 | 0 | Retrocede 0.40 unidades. |
| ← | 0 | 1.5 | Gira 0.30 rad, unos 17.2° en sentido antihorario. |
| → | 0 | −1.5 | Gira −0.30 rad, unos 17.2° en sentido horario. |

Para las demás teclas, `self.actions` guarda referencias a funciones. Por ejemplo, **S** selecciona `draw_square`. La función prepara los tramos y devuelve el control al temporizador. Cada ciclo vuelve a consultar el teclado antes de avanzar en la trayectoria.

Por eso **Q** funciona incluso a mitad de un dibujo. [stop()](src/my_turtle_controller/my_turtle_controller/move_turtle.py#L203-L214) borra los tramos y los puntos pendientes, cancela los tiempos de parada y publica un `Twist` con ambas velocidades en cero. **Q solo detiene a la líder**. La seguidora continúa hasta entrar en su zona de parada. Con **Ctrl+C** cada programa intenta enviar velocidad cero a su propia tortuga antes de cerrar el nodo.


<a id="figuras"></a>

## Cuadrado y triángulo por tiempo

**S** y **T** llaman al mismo [generador de polígonos](src/my_turtle_controller/my_turtle_controller/move_turtle.py#L79-L108) con $n=4$ o $n=3$. En cada lado alternamos un avance recto de longitud $L=2$ y un giro sobre el sitio. La suma de los giros exteriores de un polígono regular es una vuelta completa. De ahí que el triángulo requiera girar 120° en cada vértice, aunque su ángulo interior sea de 60°.

$$
\Delta\theta=\frac{2\pi}{n},\qquad
t_{\mathrm{lado}}=\frac{L}{v},\qquad
t_{\mathrm{giro}}=\frac{\Delta\theta}{\omega}.
$$

Con $v=1.5$ unidades/s en las rectas y $\omega=1.5$ rad/s en los giros, la duración ideal es $n(t_{\mathrm{lado}}+t_{\mathrm{giro}})$. El cálculo incluye el último giro para recuperar la orientación inicial.

| Figura | Giro exterior | Tiempo por lado | Tiempo por giro | Duración ideal |
|---|---:|---:|---:|---:|
| Cuadrado | 90° | 1.333 s | 1.047 s | 9.522 s |
| Triángulo | 120° | 1.333 s | 1.396 s | 8.189 s |

`start_polygon()` guarda en `self.segments` una cola de tuplas `(velocidad lineal, velocidad angular, duración)`. Para el cuadrado, las primeras dos son `(1.5, 0, 1.333…)` y `(0, 1.5, 1.047…)`. `advance_polygon()` retira el primer tramo con `popleft()`, calcula cuándo vence y vuelve a publicar su velocidad en cada ciclo hasta pasar al siguiente.

Esta estrategia opera en **lazo abierto**. El criterio para cambiar de tramo es el tiempo transcurrido. Como el temporizador comprueba el vencimiento cada 20 ms, el cambio puede ocurrir un poco después del instante ideal. Una pequeña diferencia en un giro cambia la dirección del siguiente lado y puede impedir que la figura cierre exactamente.

<a id="letras"></a>

## Recorrido A y letras N y E por puntos

En estas tres rutinas usamos **lazo cerrado**. En lugar de decidir de antemano cuánto debe durar cada movimiento, guardamos los destinos en `self.waypoints` y comparamos la última pose de la líder con el primer punto de la cola. Si aún no ha llegado una pose, el programa avisa y espera una nueva orden.

### Cómo elegimos los puntos

| Tecla | Puntos en orden de visita | Interpretación |
|---|---|---|
| **A** | (2, 2) → (9, 2) → (8, 8) → (3, 8) | Coordenadas fijas del lienzo. La tortuga parte de su posición actual y termina en el cuarto punto. |
| **N** | (0, 2.4) → (1.8, 0) → (1.8, 2.4) | Desplazamientos desde el inicio de la letra. Sube, baja en diagonal y vuelve a subir. |
| **E** | (1.8, 0) → (0, 0) → (0, 1.2) → (1.5, 1.2) → (0, 1.2) → (0, 2.4) → (1.8, 2.4) | Desplazamientos desde el inicio. Vuelve sobre las barras inferior y central para continuar el trazo vertical. |

Para **N** y **E**, [start_letter()](src/my_turtle_controller/my_turtle_controller/move_turtle.py#L118-L143) toma una sola vez el origen $(x_0,y_0)$ y convierte cada desplazamiento $(a_i,b_i)$ en $(x_0+a_i,y_0+b_i)$. Todos se suman al mismo origen y se expresan en los ejes de la ventana. Así la letra conserva su orientación aunque la tortuga empiece mirando en otra dirección. Si alguna coordenada supera 10.5, el programa rechaza la letra y recomienda pulsar **R**.

### Cómo calculamos el avance y el giro

En [advance_waypoints()](src/my_turtle_controller/my_turtle_controller/move_turtle.py#L145-L159) llamamos $(x_d,y_d)$ al destino y $(x,y,\theta)$ a la pose actual. `hypot` calcula la distancia y `atan2` obtiene la dirección correcta en los cuatro cuadrantes, incluso para un tramo vertical.

$$
\Delta x=x_d-x,\qquad \Delta y=y_d-y,\qquad
d=\sqrt{\Delta x^2+\Delta y^2},\qquad
\theta_d=\operatorname{atan2}(\Delta y,\Delta x).
$$

El error angular se lleva al intervalo $[-\pi,\pi)$ para elegir el giro más corto. Por ejemplo, si la orientación actual es 179° y el destino está a −179°, el giro resulta de +2°.

$$
e_\theta=((\theta_d-\theta+\pi)\bmod 2\pi)-\pi.
$$

Primero comprobamos la llegada. Si $d<0.12$ para **A** o $d<0.05$ para las letras, retiramos el punto, publicamos velocidad cero y dejamos el siguiente punto para el próximo ciclo. Fuera de esa tolerancia aplicamos dos controles proporcionales.

$$
\omega=\max(-2,\min(2,4e_\theta)),\qquad
v=\begin{cases}
\min(1.5,2d) & \text{si } |e_\theta|<0.08\\
0 & \text{en otro caso.}
\end{cases}
$$

La ganancia angular es **4** y el giro se limita a ±2 rad/s. La ganancia lineal es **2** y el avance se limita a 1.5 unidades/s. Mientras el error angular sea de 0.08 rad o más (unos 4.6°), la líder gira en el sitio. Al alinearse, avanza y reduce la velocidad cuando le faltan menos de 0.75 unidades.

**Ejemplo con la N.** Desde $(5,5)$ con $\theta=0$, el primer destino es $(5,7.4)$. La separación es 2.4 y el error angular es $\pi/2$. El cálculo proporcional pide $4(\pi/2)=6.28$ rad/s, por lo que se publica el límite de 2 rad/s con avance cero. Una vez alineada, la tortuga avanza a 1.5 unidades/s. A 0.20 unidades del punto, el avance baja a $2(0.20)=0.40$ unidades/s. Al entrar en tolerancia, selecciona $(6.8,5)$ para dibujar la diagonal.

<a id="seguimiento"></a>

## Cómo sigue turtle2 a turtle1

El [nodo seguidor](src/my_turtle_controller/my_turtle_controller/follow_turtle.py#L21-L71) ejecuta su propio ciclo cada 0.05 s, a **20 Hz**. Cada suscripción guarda por separado la pose y el instante local de recepción. El seguidor usa la última muestra disponible de cada tortuga, que puede haber llegado en instantes distintos.

### Creación y pérdida de datos

1. Si falta la pose de `turtle1` o tiene más de 0.5 s de antigüedad, el seguidor publica velocidad cero y espera.
2. Si la líder tiene una pose reciente pero falta una muestra reciente de `turtle2`, también publica cero y [solicita su creación](src/my_turtle_controller/my_turtle_controller/follow_turtle.py#L73-L91) cuando `/spawn` está disponible. Deja pasar al menos 2 s entre solicitudes.
3. Solo cuando ambas poses son recientes calcula el siguiente comando. La respuesta de `/spawn` por sí sola no proporciona la posición actual de la seguidora.

### Distancia de separación y corrección de rumbo

La posición objetivo cambia con la líder. Usamos los subíndices 1 para la líder y 2 para la seguidora. La distancia deseada es una unidad, así que el error de distancia es el exceso sobre esa separación.

$$
\Delta x=x_1-x_2,\qquad \Delta y=y_1-y_2,\qquad
d=\sqrt{\Delta x^2+\Delta y^2},\qquad e_d=d-1.
$$

Si $e_d\leq0$, la seguidora se detiene. Esto deja una **zona de parada** de radio 1 en torno a la líder. Si la líder se acerca más, la seguidora permanece quieta, sin retroceder para recuperar la distancia exacta.

Cuando $d>1$, calculamos la dirección del vector que une las dos tortugas y restamos la orientación de **la seguidora**. Normalizamos el resultado con la misma operación utilizada para las letras. El ángulo de la líder no interviene en este cálculo.

$$
e_\theta=\operatorname{wrap}_{[-\pi,\pi)}\left(\operatorname{atan2}(\Delta y,\Delta x)-\theta_2\right).
$$

$$
\omega_2=\max(-2.5,\min(2.5,4e_\theta)),\qquad
v_2=\min(2.5,1.8e_d)\max(0,\cos e_\theta).
$$

El giro usa ganancia **4** y saturación de ±2.5 rad/s. El avance usa ganancia **1.8** y un máximo de 2.5 unidades/s antes de aplicar el coseno. Si la seguidora mira hacia la líder, el factor vale 1. Con un error de 60° avanza a la mitad y, a partir de 90° de desalineación, solo gira. Esto permite corregir la dirección durante la aproximación sin avanzar en sentido contrario.

### Un ciclo completo con los datos de inicio

La [captura de consola](evidencias/arquitectura-ros2.txt) sitúa a la líder en $(5.544445,5.544445)$ aproximadamente. Si la seguidora parte de la pose solicitada a `/spawn`, $(2,2,0)$, podemos calcular el primer comando ideal.

| Paso | Cálculo | Resultado |
|---|---|---:|
| Separación | $\sqrt{3.544445^2+3.544445^2}$ | 5.013 unidades |
| Error de distancia | $5.013-1$ | 4.013 unidades |
| Error de orientación | $\operatorname{atan2}(3.544445,3.544445)-0$ | $\pi/4$ rad |
| Giro con saturación | $\min(2.5,4\pi/4)$ | 2.5 rad/s |
| Avance durante el giro | $\min(2.5,1.8\cdot4.013)\cos(\pi/4)$ | 1.768 unidades/s |

El nodo publica esos valores en `/turtle2/cmd_vel`. Turtlesim actualiza la posición de la seguidora y la publica en `/turtle2/pose`. En el siguiente ciclo se repite el cálculo con las poses disponibles. Como el objetivo es la posición actual de la líder, la seguidora puede recortar una esquina en vez de recorrer cada punto por el que pasó `turtle1`.


## Diagrama de flujo

Las dos rutinas funcionan en paralelo. Cada una procesa sus propias suscripciones y tiene su propio temporizador.

### Líder · ciclo de 20 ms

```mermaid
flowchart TD
    IN([Iniciar nodo y teclado]) --> L[Consultar teclado]
    POSE["Guardar la última pose de turtle1"] -.-> W
    L --> KEY{Tecla}
    KEY -->|Flecha| M[Cancelar trayectoria y publicar velocidad por 0.20 s]
    KEY -->|S o T| G[Preparar cola de tramos]
    KEY -->|A, N o E| W[Preparar destinos a partir de la pose]
    KEY -->|R| R[Detener y pedir teletransporte]
    KEY -->|P| P[Pedir cambio de lápiz]
    KEY -->|Q| Q[Vaciar colas y publicar cero]
    KEY -->|Sin tecla| U{Movimiento activo}
    G --> U
    W --> U
    P --> U
    U -->|Puntos| D[Calcular distancia y error angular con la última pose]
    U -->|Polígono| T[Comprobar el tiempo y elegir el tramo]
    U -->|Terminó el plazo manual| Q
    D --> V["Publicar Twist en /turtle1/cmd_vel"]
    T --> V
    V --> L
    M --> L
    R --> L
    Q --> L
    U -->|En espera| L
    KEY -->|Ctrl+C| FIN([Publicar cero y cerrar el nodo])
```

### Seguidora · ciclo de 50 ms

```mermaid
flowchart TD
    IN([Iniciar nodo y suscripciones]) --> A[Consultar las dos poses y sus tiempos de recepción]
    A --> B{¿Líder reciente?}
    B -->|No| C[Publicar cero]
    B -->|Sí| D{¿Seguidora reciente?}
    D -->|No| E["Publicar cero y solicitar /spawn si corresponde"]
    D -->|Sí| F[Calcular la distancia entre tortugas]
    F --> G{¿Supera una unidad?}
    G -->|No| C
    G -->|Sí| H[Calcular el error de rumbo y las velocidades]
    H --> I["Publicar Twist en /turtle2/cmd_vel"]
    C --> A
    E --> A
    I --> A
    A -->|Ctrl+C| FIN([Publicar cero y cerrar el nodo])
```

<a id="ejecucion"></a>

## Verificación de la arquitectura ROS 2

El simulador ejecuta el nodo `/turtlesim`. El controlador de teclado
`/turtle_controller` mueve a `turtle1` y decide sus trayectorias.
El nodo `/turtle_follower` lee la posición de ambas tortugas para guiar a
`turtle2`.

Desde la carpeta del laboratorio que contiene `src/`, compilamos el paquete en Ubuntu 26.04 con ROS 2 Lyrical. Este paso se repite si cambia el código instalado.

```bash
source /opt/ros/lyrical/setup.bash
colcon build --packages-select my_turtle_controller
```

En cada terminal, desde esa misma carpeta, cargamos el entorno con `source /opt/ros/lyrical/setup.bash` y `source install/setup.bash`. Ejecutamos los siguientes comandos en tres terminales distintas, uno por terminal. El teclado se lee en la terminal de `move_turtle`.

```bash
ros2 run turtlesim turtlesim_node
ros2 run my_turtle_controller move_turtle
ros2 run my_turtle_controller follow_turtle
```

En una cuarta terminal, con el mismo entorno cargado, se pueden ejecutar
los comandos de inspección.

| Comando | Qué permite comprobar |
| --- | --- |
| `ros2 node list` | Nodos activos. Deben aparecer `/turtlesim`, `/turtle_controller` y `/turtle_follower`. |
| `ros2 topic list` | Canales disponibles, entre ellos `/turtle1/pose`, `/turtle2/pose` y los dos tópicos `cmd_vel`. |
| `ros2 topic echo /turtle1/pose` | Flujo de mensajes con `x`, `y`, orientación `theta` y velocidades. Al mover la tortuga se observan los cambios. La lectura se interrumpe con Ctrl+C. Con `--once` se obtiene una sola muestra. |
| `ros2 topic info /turtle1/cmd_vel --verbose` | Tipo del mensaje y extremos de la comunicación. En este laboratorio, el tipo es `geometry_msgs/msg/Twist`, el controlador publica y el simulador se suscribe. |
| `ros2 service list -t` | Servicios disponibles y sus tipos. `/spawn` crea a `turtle2`, `/turtle1/set_pen` controla el lápiz y `/turtle1/teleport_absolute` devuelve a la líder al centro. |
| `ros2 run rqt_graph rqt_graph` | Dibuja los nodos, los tópicos y las conexiones de publicación y suscripción. |

Para comprobar qué cliente usa cada servicio, consultamos `ros2 node info /turtle_controller` y `ros2 node info /turtle_follower`. En la [salida registrada](evidencias/arquitectura-ros2.txt) de `ros2 topic info` para `/turtle1/cmd_vel` aparecen un publicador y un suscriptor, ambos de tipo `Twist`. El controlador conserva un historial de 10 mensajes y el simulador de 7. Estos valores se refieren a las colas de comunicación, no a los 50 Hz del temporizador.

### Cómo leer rqt_graph

1. Se ejecuta `ros2 run rqt_graph rqt_graph` y se selecciona **Nodes/Topics (all)**.
2. Se actualiza el grafo con el botón de recarga. Para mostrar tópicos sin
   suscriptores se pueden desmarcar **Dead sinks** y **Leaf topics**.
   El filtro **Topics** admite `/turtle1/.*,/turtle2/.*` para mostrar los
   canales de las dos tortugas.
3. Una flecha del nodo al tópico indica publicación. Una flecha del tópico
   al nodo indica suscripción.

El controlador publica en `/turtle1/cmd_vel` y el seguidor publica en
`/turtle2/cmd_vel`. El simulador recibe ambos comandos. En la otra dirección,
`/turtlesim` publica las dos poses. El seguidor lee ambas y el controlador
también lee la pose de `turtle1` para sus recorridos y letras. Los servicios
se comprueban por consola con `ros2 service list -t`.

### Evidencias de la arquitectura

- [Salidas de la consola](evidencias/arquitectura-ros2.txt). Durante la captura
  aparece el nodo auxiliar `/captura_arquitectura`.

#### Grafo desagrupado

Con **Group** en 0 y los filtros **Dead sinks** y **Leaf topics** activados,
se observan los tres nodos del laboratorio y los cuatro tópicos que conectan
el simulador con los controladores.

![Grafo desagrupado con los tópicos de posición y velocidad](evidencias/rqt-graph-desagrupado.png)

#### Grafo con los tópicos de color

Al desactivar esos filtros aparecen, entre otros, `/turtle1/color_sensor`
y `/turtle2/color_sensor`. El nodo auxiliar `/captura_arquitectura` también
aparece en esta captura.

![Grafo con los tópicos color_sensor de las dos tortugas](evidencias/rqt-graph.png)

#### Lectura del sensor de color

El tópico `/turtle1/color_sensor` permite conocer el color debajo de la tortuga
en un momento particular. Al ejecutar
`ros2 topic echo /turtle1/color_sensor --once` se obtuvo una muestra con
`r: 179`, `g: 184` y `b: 255`. La captura muestra la salida de la terminal
junto a la representación visual de ese color.

![Lectura del sensor de color de turtle1 con RGB 179, 184, 255](evidencias/color-sensor-turtle1.png)

<a id="evidencias"></a>

## Evidencias de funcionamiento

### Control manual y sistema líder-seguidor

En la primera captura se observa la creación de `turtle2` en la terminal y
su trazo de aproximación desde la posición inicial hacia `turtle1`.

![Creación de turtle2 y trazo de aproximación a turtle1](evidencias/lider-seguidor-inicio.png)

En la segunda captura se observan los trazos del recorrido de ambas tortugas
y sus posiciones después de desplazar a la líder con las flechas del teclado.

![Recorrido con el control manual y el seguidor en funcionamiento](evidencias/movimiento-manual-y-seguimiento.png)

### Cuadrado y triángulo

Al pulsar **S**, se obtuvo el trazado del cuadrado. La figura de cuatro lados
se distingue en la parte inferior izquierda del lienzo.

![Cuadrado trazado por turtle1](evidencias/trazado-cuadrado.png)

Al pulsar **T**, se obtuvo el trazado del triángulo, visible a la derecha
del cuadrado.

![Triángulo trazado por turtle1](evidencias/trazado-triangulo.png)

### Reinicio de posición y recorrido

Al pulsar **R**, se reinició la posición de `turtle1` y se registró su retorno
al centro del lienzo, con `turtle2` cerca de la líder.

![Reinicio de la posición de turtle1 con la tecla R](evidencias/retorno-al-centro.png)

Al pulsar **A**, se ejecutó el recorrido automático con el seguidor activo.
En la captura se observan ambas tortugas cerca del extremo superior del trazo
interior.

![Recorrido automático iniciado con la tecla A y el seguidor activo](evidencias/recorrido-con-seguidor.png)

### Letras N y E

Con las teclas **N** y **E** se trazaron las iniciales de Negrete y Emmanuel.
En la primera prueba, las letras se distinguen en la zona superior del lienzo.

![Primera prueba de las letras N y E](evidencias/letras-n-e-primera-prueba.png)

Se repitió el trazado después de limpiar el lienzo. En esta prueba se observa
la N debajo y a la izquierda de la E.

![Segunda prueba de las letras N y E](evidencias/letras-n-e-segunda-prueba.png)

## Conclusiones

- En los polígonos, cada giro depende de la duración del tramo. En las letras, la pose determina cuándo cambia el destino. Esa diferencia explica por qué un error de orientación puede acumularse en un cuadrado y corregirse durante el siguiente trazo de una letra.
- Los dos controladores usan la misma ganancia angular de 4, pero toman decisiones diferentes al girar. La líder espera a estar alineada para dibujar rectas. La seguidora reduce gradualmente el avance con el coseno para acercarse a un objetivo móvil.
- El tópico `/turtle1/pose` conecta ambas tareas. La líder usa su propia pose para alcanzar un punto y la seguidora la usa como referencia. Por eso el seguimiento funciona con cualquiera de las órdenes del teclado sin tener que programar esas órdenes por segunda vez.
