# Laboratorio 4 · ROS 2 Lyrical y Turtlesim

## Verificación de la arquitectura ROS 2

El simulador ejecuta el nodo `/turtlesim`. El controlador de teclado
`/turtle_controller` mueve a `turtle1` y decide sus trayectorias.
El nodo `/turtle_follower` lee la posición de ambas tortugas para guiar a
`turtle2`.

Desde la raíz del repositorio se carga el entorno con
`source install/setup.bash` en cada terminal. Los siguientes comandos se
ejecutan en tres terminales distintas, uno por terminal.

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

### Evidencias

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

## Diagrama de flujo

El diagrama resume los dos nodos que se ejecutan en paralelo. Turtlesim recibe
las órdenes de velocidad y publica las poses que se usan para el control
automático.

```mermaid
flowchart TB
    subgraph lider["Control por teclado de turtle1"]
        L0([Se inicia turtle_controller]) --> L1["Se lee el teclado en cada ciclo"]
        L1 --> L2{"¿Qué entrada se recibió?"}
        L2 -->|Flechas| L3["Se calcula la velocidad manual"]
        L2 -->|S o T| L4["Se preparan los tramos del cuadrado o triángulo"]
        L2 -->|A, N o E| L5["Se usan la pose de turtle1 y los puntos del recorrido o la letra"]
        L2 -->|Sin tecla de movimiento| L6["Se continúa la trayectoria activa o se espera"]
        L3 --> L8["Se publica un Twist en /turtle1/cmd_vel"]
        L4 --> L6
        L5 --> L6
        L6 -->|Hay una orden de velocidad| L8
        L6 -->|Sin orden| L1
        L2 -->|R o P| L7["Se solicita reiniciar la posición o alternar el lápiz"]
        L7 --> L1
        L2 -->|Q| L9["Se cancela el movimiento y se publica velocidad cero"]
        L9 --> L1
        L8 --> L1
        L2 -->|Ctrl+C| L10(["Se publica cero, se cierra el nodo y se restaura la terminal"])
    end

    subgraph seguidor["Seguimiento automático de turtle2"]
        S0([Se inicia turtle_follower]) --> S1["Se consultan las últimas poses de turtle1 y turtle2"]
        S1 --> S2{"¿Hay poses recientes de ambas?"}
        S2 -->|No| S3["Se publica cero. Si la líder está disponible y falta turtle2, se solicita /spawn"]
        S3 --> S1
        S2 -->|Sí| S4["Se calculan la distancia y el ángulo relativo"]
        S4 --> S5{"¿La distancia supera 1 unidad?"}
        S5 -->|Sí| S6["Se calculan las velocidades de avance y giro"]
        S5 -->|No| S7["Se asigna velocidad cero"]
        S6 --> S8["Se publica un Twist en /turtle2/cmd_vel"]
        S7 --> S8
        S8 --> S1
        S1 -->|Ctrl+C| S9(["Se publica cero y se cierra el nodo"])
    end
```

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
