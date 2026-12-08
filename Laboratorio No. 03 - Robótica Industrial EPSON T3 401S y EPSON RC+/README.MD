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

## 2. Configuraciones Home

## 3. Procedimiento de movimientos manuales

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

## 9. Plano de planta y posiciones iniciales

La guía especifica una cubeta de **6 × 5** (30 posiciones) con dos huevos ubicados inicialmente en sus extremos.

| Huevo | Fila | Columna | X (mm) | Y (mm) |
| --- | --- | --- | --- | --- |
| 1 |  |  |  |  |
| 2 |  |  |  |  |

## 10. Código de la trayectoria

## 11. Video de la práctica

El video reúne la simulación de la trayectoria completa en EPSON RC+ 7.0, su ejecución en el EPSON T3-401S y la prueba de sujeción del huevo con el gripper neumático.
