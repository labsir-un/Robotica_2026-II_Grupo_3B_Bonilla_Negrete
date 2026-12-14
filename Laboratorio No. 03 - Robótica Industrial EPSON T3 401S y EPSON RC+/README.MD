# Laboratorio No. 03 - Robótica Industrial con EPSON T3-401S y EPSON RC+ 7.0

**Integrantes:** Samuel David Negrete Lancheros y Emmanuel Bonilla Mitrotti

**Fecha de la práctica:** 1/12/2026

## Objetivo

Documentar la operación manual del EPSON T3-401S y el uso de EPSON RC+ 7.0 para simular y ejecutar una rutina que traslade dos huevos con un gripper neumático por vacío. La rutina alterna los huevos y solo permite desplazamientos con el patrón del caballo de ajedrez.

## Contenido

1. [Comparación técnica de los manipuladores](#1-comparación-técnica-de-los-manipuladores)
2. [Configuraciones Home](#2-configuraciones-home)
3. [Procedimiento de movimientos manuales](#3-procedimiento-de-movimientos-manuales)
4. [Niveles de velocidad manual](#4-niveles-de-velocidad-manual)
5. [Funciones y comunicación de EPSON RC+ 7.0](#5-funciones-y-comunicación-de-epson-rc-70)
6. [Comparación entre EPSON RC+ 7.0, RoboDK y RobotStudio](#6-comparación-entre-epson-rc-70-robodk-y-robotstudio)
7. [Diseño del gripper neumático por vacío](#7-diseño-del-gripper-neumático-por-vacío)
8. [Diagrama de flujo de la rutina](#8-diagrama-de-flujo-de-la-rutina)
9. [Plano de planta y posiciones iniciales](#9-plano-de-planta-y-posiciones-iniciales)
10. [Código de la trayectoria](#10-código-de-la-trayectoria)
11. [Video de la práctica](#11-video-de-la-práctica)

## 1. Comparación técnica de los manipuladores

A continuación, se presenta la comparación técnica entre los manipuladores articulados verticales **Motoman MH6** y **ABB IRB 140** frente al manipulador tipo SCARA **EPSON T3-401S**:

| Característica | Motoman MH6 | ABB IRB 140 | EPSON T3-401S |
| :--- | :--- | :--- | :--- |
| **Fabricante** | Yaskawa Motoman (Japón) | ABB Robotics (Suiza/Suecia) | Seiko Epson Corporation (Japón) |
| **Tipo** | Articulado vertical | Articulado vertical | SCARA (4 ejes) |
| **Carga máxima (payload)** | 6 kg | 6 kg | 3 kg (nominal: 1 kg) |
| **Alcance máximo** | 1422 mm | 810 mm | 400 mm (Brazo 1: 225 mm, Brazo 2: 175 mm) |
| **Grados de libertad** | 6 (8 en la instalación completa: 6 del manipulador, 1 eje lineal de desplazamiento, 1 del eje externo) | 6 | 4 ($J_1, J_2$ rotacionales; $J_3$ lineal vertical; $J_4$ rotación de muñeca) |
| **Velocidad máxima** | $J_1$ - $J_3$: 220 °/s; $J_4$ - $J_5$: 410 °/s; $J_6$: 610 °/s | $J_1$ - $J_2$: 200 °/s; $J_3$: 260 °/s; $J_4$ - $J_5$: 360 °/s; $J_6$: 450 °/s (TCP máx. ~2.5 m/s) | 3700 mm/s ($J_1$ y $J_2$ combinados), 1000 mm/s ($J_3$), 2600 °/s ($J_4$) |
| **Repetibilidad** | ±0,08 mm | ±0,03 mm | ±0,02 mm ($J_1$ y $J_2$ combinados), ±0,02 mm ($J_3$), ±0,02° ($J_4$) |
| **Peso del robot** | ≈ 130 kg | ≈ 98 kg | 16 kg sin cables |
| **Controlador** | DX100 / DX200 | IRC5 | Controlador compacto integrado en la base |
| **Lenguaje de programación** | INFORM (controlador) / Python (RoboDK) | RAPID | SPEL+ (EPSON RC+ 7.0) |
| **Montaje** | Suelo, pared, techo | Suelo, pared, invertido, inclinado | Mesa / Sobremesa (*Tabletop*) |
| **Protección** | IP54 (muñeca IP67) | IP67 | IP20 (Estándar) |
| **Aplicaciones típicas** | Soldadura por arco, manipulación, ensamblaje, dispensado, atención de máquinas | Soldadura por arco, ensamblaje, manipulación, atención de máquinas, empaquetado, limpieza/pintura, desbarbado | *Pick & place* de alta velocidad, ensamblaje de precisión, electrónica, dispensado, atornillado, manipulación ligera |

Las especificaciones del EPSON T3-401S se encuentran en el [manual Epson T3/T6, revisión 12, sección 2.6](Epson_T3_T6_Rev12.pdf#page=36) (página impresa 20). [Abrir la página 36 del PDF en Epson](https://files.support.epson.com/far/docs/epson_t-series_robot_manual_%28r12%29.pdf#page=36).

## 2. Configuraciones Home

Calibración entre el robot físico y el simulador: En el montaje físico real del laboratorio, la base del manipulador EPSON T3-401S se encuentra girada **90° alrededor del eje Z** respecto a la orientación inicial por defecto que presenta el modelo 3D en el simulador de **EPSON RC+ 7.0**. Por esta razón, es indispensable ingresar manualmente los valores de pulsos de encoder en la pestaña Home Configuration del simulador para que la postura virtual coincida con la disposición real del espacio de trabajo (donde la posición inicial corresponde a $X = 400.000\text{ mm}$, $Y = 0.000\text{ mm}$, $Z = 0.000\text{ mm}$ y $U = 0.000^\circ$ en configuración `Righty`).

La posición de Home establece la referencia cero de las articulaciones del manipulador a partir de los pulsos leídos por los encoders absolutos de cada servomotor.

| Articulación | Valor de *Home* (Pulsos de Encoder) | Orden de ejecución (*Home Order*) | Descripción de la posición |
| :--- | :---: | :---: | :--- |
| **J1** | `204800` | **Step 2** | Compensa el desfase angular de 90° en el eje Z de la base respecto al origen por defecto del simulador. |
| **J2** | `0` | **Step 2** | Segundo eslabón completamente extendido y alineado con el primer brazo. |
| **J3** | `0` | **Step 1** | Husillo vertical retraído en su límite superior seguro; se ejecuta primero para evitar colisiones con obstáculos en la mesa. |
| **J4** | `0` | **Step 2** | Eje de rotación de la herramienta ($U$) alineado a $0^\circ$. |
| **J5 / J6** | *No aplica* | *No aplica* | Deshabilitados en la interfaz, ya que el robot SCARA cuenta únicamente con 4 grados de libertad. |

![Configuración de parámetros Home en EPSON RC+ 7.0](Imagenes/home_configuration.png)

![Posición Home del EPSON T3-401S calibrada en el simulador 3D](Imagenes/simulador_home.png)

## 3. Procedimiento de movimientos manuales

Para desplazar manualmente el manipulador **EPSON T3-401S** desde el entorno **EPSON RC+ 7.0**, se debe seguir la secuencia de habilitación en el *Control Panel* y operación en *Jog & Teach*:

### 3.1. Habilitación de motores y potencia en el *Control Panel*
1. Abrir el **Robot Manager** desde la barra de herramientas de EPSON RC+ 7.0 y seleccionar la pestaña **Control Panel**.
2. Verificar en la barra superior **Status** que no existan bloqueos de seguridad activos (`Emergency Stop: OFF` y `Safeguard: OFF`). En caso de haber una alarma previa, presionar el botón **Reset**.
3. En el bloque **Motors**, hacer clic en **MOTOR ON** para energizar los frenos y servomotores del robot (el indicador superior cambiará a `Motors: ON`).
4. En el bloque **Power**, seleccionar el nivel de potencia adecuado según la tarea:
   * **POWER LOW:** Limita la velocidad y el torque del manipulador. Se utiliza obligatoriamente durante movimientos manuales de aproximación, calibración y enseñanza de puntos (*teaching*) por seguridad.
   * **POWER HIGH:** Habilita el 100 % de la potencia y velocidad nominal del robot. Se utiliza únicamente cuando el área está despejada para ejecutar rutinas o pruebas de ciclo completo.
5. *(Opcional)* Si se requiere llevar el robot a su posición de referencia antes de operar, presionar el botón **Home**; o utilizar la sección **Free Joints** (`J1`–`J4`, `Free All` / `Lock All`) si se necesita liberar el freno de alguna articulación específica.

![Ventana Control Panel en EPSON RC+ 7.0](Imagenes/control_panel.png)

### 3.2. Configuración y ejecución en *Jog & Teach*
1. Cambiar a la pestaña **Jog & Teach** en el panel lateral izquierdo del *Robot Manager*.
2. Configurar los parámetros de seguridad y resolución de movimiento:
   * **Speed:** Seleccionar `Low` (movimiento fino y controlado) o `High` (desplazamiento rápido) en el panel **Jogging**.
   * **Jog Distance:** Elegir **Continuous** (el robot se mueve mientras se mantenga presionado el botón) o un incremento fijo por pulsación (**Long**, **Medium**, **Short**).
3. **Cambio entre modos de operación (Articulaciones vs. Cartesiano):**
   En la esquina superior izquierda (**Jogging -> Mode**), desplegar el selector para alternar el sistema de referencia:
   * **Joint (Articular):** Permite mover cada eje (`J1`, `J2`, `J3`, `J4`) de forma independiente mediante sus botones individuales (`-J1/+J1`, `-J2/+J2`, `-J3/+J3`, `-J4/+J4`).
   * **World (Cartesiano Global):** Desplaza el punto central de la herramienta respecto al sistema de coordenadas fijo en la base del robot.
   * **Tool (Cartesiano de Herramienta):** Desplaza el manipulador respecto al sistema de coordenadas local solidario al efector final (gripper).
4. **Realización de traslaciones y rotaciones en los ejes X, Y, Z:**
   Al seleccionar un modo cartesiano (**World** o **Tool**), se emplean los controles direccionales del panel **Jogging**:
   * **Traslación en X:** Botones **`+X`** y **`-X`** para mover el efector hacia adelante o atrás sobre el plano horizontal.
   * **Traslación en Y:** Botones **`+Y`** y **`-Y`** para desplazar el efector lateralmente (izquierda/derecha) sobre el plano horizontal.
   * **Traslación en Z:** Botones **`+Z`** y **`-Z`** para elevar o descender el husillo vertical ($J_3$).
   * **Rotación alrededor de Z (Eje U):** Botones **`+U`** y **`-U`** para girar la orientación de la herramienta sobre su propio eje vertical. *(Nota: Los controles `-V/+V` y `-W/+W` permanecen deshabilitados en gris debido a que la cinemática SCARA de 4 GDL no posee giros de cabeceo ni alabeo).*
5. Una vez alcanzada la coordenada deseada (monitoreada en tiempo real en **Current Position**), se puede almacenar el punto en la pestaña inferior **Teach Points** seleccionando el archivo (`Point File: robot1.pts`), el identificador del punto (ej. `P0: Origen`) y presionando **Teach**.

![Ventana Jog & Teach en EPSON RC+ 7.0](Imagenes/jog_and_teach.png)

## 4. Niveles de velocidad manual

En EPSON RC+ 7.0, la pestaña **Jog & Teach** del **Robot Manager** ofrece dos niveles de velocidad para los movimientos manuales desde el PC.

| Nivel | Uso |
| --- | --- |
| **Low** | Movimiento más lento para ajustes finos de posición. Es el nivel inicial al abrir el panel tras iniciar RC+. |
| **High** | Movimiento más rápido para recorrer distancias mayores. |

Para cambiar de nivel, abre **Tools → Robot Manager → Jog & Teach** y selecciona **Low** o **High** en el control **Speed**. La opción que aparece seleccionada en ese control indica el nivel activo. El control **Jog Distance** ajusta el modo continuo o el tamaño del paso. Sus opciones **Short**, **Medium** y **Long** corresponden a distancias por paso. [Guía de EPSON RC+ 7.0, sección Jog & Teach](https://files.support.epson.com/far/docs/epson_rc_pl_70_users_guide-rc700a_rc90_t%28v73r4%29.pdf#page=107).

![Pestaña Mover y enseñar con el menú Velocidad abierto y la opción Baja seleccionada](Imagenes/SpeedSelections.png)

La captura muestra el selector **Velocidad** de EPSON RC+ en español, con **Baja** activa y **Alta** disponible. El modelo que aparece en la captura es el **C4-A901S**.

## 5. Funciones y comunicación de EPSON RC+ 7.0

EPSON RC+ 7.0 permite escribir y compilar programas en **SPEL+**, registrar posiciones con **Jog & Teach**, probar trayectorias en el simulador y ejecutar la rutina en el controlador físico. También permite supervisar entradas y salidas digitales durante la puesta en marcha.

**Material de clase:** [Force Guide 7.0 — Referencia de SPEL+, revisión 10](epson_force_guide_spel_pl_7.0_language_reference_manual%28v7.4r10%29.pdf).

El PC se comunica con el controlador integrado del T3-401S mediante **USB 2.0** o **Ethernet**. En este caso se utiliza la primera opción. Al ejecutar el programa en el equipo físico, el controlador interpreta los destinos y comandos de movimiento, coordina los ejes y actualiza las salidas digitales según la secuencia programada. [Manual de instalación Epson T/VT](https://files.support.epson.com/far/docs/epson_t-series_robot_safety_and_installation_manual%28r14%29.pdf#page=64).

| Comando SPEL+ | Tipo de movimiento |
| --- | --- |
| `Go` | Movimiento punto a punto. Los ejes se coordinan para alcanzar el destino. |
| `Move` | Movimiento lineal del punto de la herramienta hasta el destino. |

## 6. Comparación entre EPSON RC+ 7.0, RoboDK y RobotStudio

EPSON RC+ 7.0, RoboDK y RobotStudio son entornos de programación y simulación que permiten diseñar celdas robotizadas, validar trayectorias y evitar colisiones antes de operar el equipo físico.

| Aspecto | RobotStudio | RoboDK | EPSON RC+ 7.0 |
| :--- | :--- | :--- | :--- |
| **Desarrollador** | ABB Robotics | RoboDK Inc. | Seiko Epson Corporation |
| **Marcas de robots** | Exclusivamente ABB | Más de 500 modelos de múltiples fabricantes (ABB, KUKA, Yaskawa/Motoman, Fanuc, Universal Robots, entre otros) | Exclusivamente robots EPSON (SCARA, 6 ejes y cartesianos) |
| **Librería de robots** | Modelos ABB incluidos con el software | Librería en la nube, con descarga de los modelos que se necesiten | Modelos EPSON incluidos de fábrica en el simulador 3D integrado |
| **Licencia** | De pago, con distintas modalidades (incluida una para universidades). Con el convenio entre la Universidad Nacional de Colombia y ABB, la licencia se puede solicitar fácilmente | De pago, con versión de evaluación | Software propietario de EPSON (entorno de desarrollo y simulación incluido/licenciado con controladores EPSON) |
| **Lenguaje de programación** | RAPID | Programas gráficos por instrucciones, bloques y Python (API) | SPEL+ (lenguaje estructurado orientado a control de movimiento) |
| **Controlador virtual** | Sí: controlador virtual idéntico al real (IRC5 / OmniCore) | No replica el controlador real: genera el programa mediante posprocesadores | Sí: controlador virtual integrado con el mismo firmware e intérprete SPEL+ del controlador real |
| **Precisión de la simulación** | Muy alta para robots ABB | Buena para cinemática y trayectorias; depende del posprocesador en lo específico de cada marca | Muy alta para robots EPSON (cinemática exacta, tiempos de ciclo, límites articulares y E/S) |
| **Conexión con el robot real** | Nativa con controladores ABB | Mediante controladores (*drivers*) para varias marcas | Nativa directa vía USB o Ethernet con controladores EPSON |
| **Sistema operativo** | Windows | Windows, Linux y macOS | Windows |
| **Perfil de usuario** | Quien trabaja con robots ABB y requiere exactitud | Quien trabaja con varias marcas o necesita flexibilidad | Quien diseña, simula y despliega celdas industriales con manipuladores EPSON |

### Ventajas, limitaciones y aplicaciones de cada herramienta
* EPSON RC+ 7.0:
  * Ventajas: Integración nativa total entre simulación 3D, configuración de hardware (E/S digitales, *pallets*, herramientas) y ejecución directa en el robot físico mediante SPEL+.
  * Limitaciones: Soporta únicamente manipuladores EPSON y funciona solo en Windows.
  * Aplicaciones: Celdas de ensamblaje electrónico, *pick & place* de alta velocidad y paletizado con robots SCARA o de 6 ejes EPSON.
* RoboDK:
  * Ventajas: Plataforma multimarca y multiplataforma (Windows, Linux, macOS) con una amplia API en Python para generar trayectorias complejas o manufactura aditiva/mecanizado.
  * Limitaciones: No emula el controlador real de cada fabricante, por lo que depende de la calidad del posprocesador para traducir el código final.
  * Aplicaciones: Laboratorios académicos multimarca, integración de celdas heterogéneas y generación de trayectorias asistidas por CAD/CAM.
* RobotStudio:
  * Ventajas: Máxima fidelidad de simulación gracias a su tecnología *VirtualController* (ejecuta el mismo software del controlador real IRC5/OmniCore), permitiendo calcular tiempos de ciclo exactos.
  * Limitaciones: Restringido exclusivamente al ecosistema ABB y sistema operativo Windows.
  * Aplicaciones: Líneas automotrices, soldadura por arco, pintura industrial y celdas de alta producción con robots ABB.

## 7. Diseño del gripper neumático por vacío

El gripper sujeta el huevo mediante una ventosa. Una salida digital del robot acciona la electroválvula que controla el paso de aire comprimido al generador de vacío. El flujo de aire a través del eyector produce, por efecto Venturi, una presión inferior a la atmosférica en la toma conectada a la ventosa.

### Esquema y componentes

El aire comprimido pasa por la electroválvula hacia el eyector Venturi. La ventosa se conecta a la toma de vacío del eyector.

| Componente | Función |
| --- | --- |
| Electroválvula | Controlar el suministro de aire al eyector |
| Generador de vacío | Producir la depresión en la ventosa |
| Ventosa | Sujetar el huevo |

### Simulación del accionamiento neumático

![Simulación en FluidSIM del accionamiento neumático del gripper con un generador de vacío Venturi](Imagenes/SimuVenturi.gif)

### Salida digital de accionamiento

| Tipo | Dirección en RC+ | Dispositivo | Estado activo y función |
| --- | --- | --- | --- |
| Salida | DO 09 | Electroválvula | Tiene lógica negada (Como se puede observar en la simulacion) y por lo tanto succiona aire cuando la salida está en **OFF** |

La prueba de sujeción con la ventosa se muestra en el [video de la práctica](#11-video-de-la-práctica).

## 8. Diagrama de flujo de la rutina

El siguiente diagrama representa la lógica de ejecución del programa en **SPEL+**, donde dos huevos ubicados inicialmente en los extremos opuestos de la cubeta $6 \times 5$ (posiciones `1` y `30`) recorren alternadamente todas las 30 celdas siguiendo saltos en **L** (movimiento de caballo de ajedrez):

```mermaid
flowchart TD
    Inicio(["Inicio: Function main"]) --> InitHW["Motor On<br/>Power High<br/>Accel 100, 100<br/>Speed 100<br/>Off DO_09"]
    InitHW --> Home1["Ejecutar Home inicial"]
    Home1 --> CallPal["Llamar Function Paletizado"]

    subgraph SubPaletizado ["Function Paletizado"]
        DefPallet["Definir matriz: Pallet 1, Origen, Px, Py, 6, 5"] --> InitArrays["Cargar arreglos de secuencia (30 posiciones)<br/>ordenA(0..29): inicia en celda 1<br/>ordenB(0..29): inicia en celda 30"]
        InitArrays --> InitLoop["Inicializar contador: i = 1"]
        InitLoop --> CondLoop{"¿i <= 29?"}
        CondLoop -- "Sí" --> MoveA["Llamar MoverHuevo(ordenA(i - 1), ordenA(i))"]
        MoveA --> MoveB["Llamar MoverHuevo(ordenB(i - 1), ordenB(i))"]
        MoveB --> IncLoop["Incrementar: i = i + 1"]
        IncLoop --> CondLoop
        CondLoop -- "No" --> OffEnd["On DO_09 (Apagar vacío)"]
    end

    CallPal --> DefPallet
    OffEnd --> Home2["Ejecutar Home final"]
    Home2 --> Fin(["Fin del programa (Fend)"])

    subgraph SubMover ["Function MoverHuevo(origen, destino)"]
        M1["Jump Pallet(1, origen)"] --> M2["Off DO_09 (Activar succión)"]
        M2 --> M3["Wait 1.5 s"]
        M3 --> M4["Jump Pallet(1, destino)"]
        M4 --> M5["On DO_09 (Liberar huevo)"]
        M5 --> M6["Wait 1.5 s"]
    end
```

## 9. Plano de planta y posiciones iniciales

![Vista superior del EPSON T3-401S con la cubeta de huevos en rojo, el controlador y el sistema neumático en verde y el computador en negro](Imagenes/Planta.jpeg)

La instrucción `Pallet 1, Origen, Px, Py, 6, 5` define las 30 posiciones de la cubeta. Desde `Origen` se cuentan **6 columnas** hacia `Px` y **5 filas** hacia `Py`, ambas a partir de 1. Los huevos comienzan en esquinas opuestas.

| Huevo | Celda inicial | Fila | Columna |
| --- | --- | --- | --- |
| 1 (`ordenA`) | 1 | 1 | 1 |
| 2 (`ordenB`) | 30 | 5 | 6 |

## 10. Código de la trayectoria

La trayectoria se diseñó para recorrer las 30 posiciones de una cubeta de huevos de $6 \times 5$ mediante dos rutas independientes basadas en el patrón de movimiento del caballo de ajedrez (saltos en **L**). Esta planificación permite que dos huevos ubicados inicialmente en los extremos opuestos de la matriz (celdas `1` y `30`) visiten todas las casillas de forma alternada sin interferir entre sí.

El programa desarrollado en **EPSON RC+ 7.0** está disponible como anexo en [codigo epson.txt](codigo%20epson.txt). Define la matriz de paletizado respecto a los puntos enseñados (`Pallet 1, Origen, Px, Py, 6, 5`), almacena las secuencias de 30 posiciones en los arreglos globales `ordenA` y `ordenB`, y ejecuta los desplazamientos alternados mediante la función `MoverHuevo`, comenzando y terminando en `Home`.

El flujo de ejecución se describe en la sección 5 mediante el diagrama de flujo, mientras que la calibración de `Home` y el control manual se documentan en las secciones 2 y 3. El código está escrito en lenguaje `SPEL+` y emplea instrucciones de paletizado (`Pallet`), trayectorias con elevación segura (`Jump`), temporización (`Wait 1.5`) y control del gripper neumático por vacío a través de la salida digital `DO_09` (`On` / `Off`).

## 11. Video de la práctica

https://www.youtube.com/watch?v=Kgira_SnUtk&list=PLJMPw7K4NR-Y&index=7

El video reúne la simulación de la trayectoria completa en EPSON RC+ 7.0, su ejecución en el EPSON T3-401S y la prueba de sujeción del huevo con el gripper neumático.