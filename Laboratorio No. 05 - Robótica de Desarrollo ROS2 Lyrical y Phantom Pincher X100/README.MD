
### Laboratorio 5.

Para observar el resultado final del laboratorio y su implementación en el robot real, lo invitamos a visitar el siguiente link:

## Actividad 1. Preparación del robot

Para el desarrollo del laboratorio se utiliza el manipulador Phantom X Pincher X100, equipado con cinco servomotores DYNAMIXEL AX-12A, mediante los cuales se controlan las cuatro articulaciones del brazo robótico y el mecanismo de apertura y cierre de la pinza.

El entorno de trabajo está compuesto por Ubuntu 26.04 LTS, ROS 2 Lyrical Luth y RViz, utilizando los paquetes proporcionados por el Laboratorio de Sistemas Inteligentes y Robótica (LabSIR).

### Preparación y puesta en funcionamiento

Antes de realizar los movimientos del manipulador, se establece el siguiente procedimiento:

1. Ubicar el robot sobre una superficie estable y libre de obstáculos.
2. Verificar las conexiones eléctricas y de comunicación de los servomotores DYNAMIXEL.
3. Energizar el sistema siguiendo las recomendaciones del docente.
4. Inicializar el entorno de ROS 2 y los nodos correspondientes al control del manipulador.
5. Visualizar el modelo tridimensional del robot mediante RViz.
6. Comprobar la correspondencia entre la configuración articular del robot físico y su representación virtual.
7. Establecer una posición inicial segura para el desarrollo de las pruebas posteriores.

Durante la operación del manipulador es necesario garantizar que los movimientos respeten los límites articulares, evitando posibles colisiones, esfuerzos mecánicos excesivos y desplazamientos bruscos.

  <img src="./images/robot.jpeg" alt="actividad1" width="700" />


## Actividad 2. Identificación de motores y articulaciones

El Phantom X Pincher X100 es un manipulador serial constituido por cuatro articulaciones rotacionales que permiten modificar la posición y orientación del efector final. Adicionalmente, cuenta con un mecanismo de apertura y cierre de la pinza, accionado mediante un quinto servomotor.

Cada articulación es accionada por un servomotor DYNAMIXEL AX-12A, identificado mediante un ID individual que permite establecer la comunicación y enviar comandos de posición de manera independiente.

### Identificación de las articulaciones

A partir de la inspección física del manipulador y de los datos registrados durante la práctica, se obtiene la siguiente identificación:

| Articulación | ID | Referencia del servomotor | Sentido positivo | Función |
| :--- | :---: | :---: | :---: | :--- |
| Base | 1 | DYNAMIXEL AX-12A | Default | Rotación del manipulador alrededor del eje vertical. |
| Hombro | 2 | DYNAMIXEL AX-12A | Default | Elevación e inclinación del primer eslabón móvil. |
| Codo | 3 | DYNAMIXEL AX-12A | Default | Flexión y extensión del brazo, modificando su alcance. |
| Muñeca | 4 | DYNAMIXEL AX-12A | Default | Modificación de la orientación del efector final. |
| Pinza | 5 | DYNAMIXEL AX-12A | Default | Apertura y cierre para la sujeción de objetos. |

**Tabla 1.** Identificación de los servomotores y articulaciones del manipulador.

El sentido positivo de movimiento se conserva según la configuración predeterminada del sistema de control (Default). La dirección física correspondiente al movimiento positivo y la posición angular de referencia de cada articulación deberán verificarse experimentalmente.

### Configuración articular del manipulador

Para representar matemáticamente la configuración del robot se define el vector de coordenadas articulares:

$$
\mathbf{q} =
\begin{bmatrix}
q_1 & q_2 & q_3 & q_4 & q_5
\end{bmatrix}^{T}
$$

Donde:

- $q_1$: posición angular de la base.
- $q_2$: posición angular del hombro.
- $q_3$: posición angular del codo.
- $q_4$: posición angular de la muñeca.
- $q_5$: posición angular del servomotor de la pinza.

Para el desarrollo de la cinemática directa e inversa se consideran las primeras cuatro coordenadas articulares, puesto que estas determinan la posición y orientación del efector final. La quinta coordenada se emplea para controlar la apertura y cierre de la pinza.

### Identificación física del robot

  <img src="./images/articulaciones.png" alt="articulaciones" width="700" />


## Actividad 3. Medición del robot

Con el propósito de establecer el modelo geométrico del manipulador y obtener los parámetros necesarios para el posterior desarrollo de la cinemática directa e inversa, se realizó una caracterización dimensional del robot físico.

Para facilitar la identificación de las dimensiones, se ubicó el manipulador en una configuración extendida verticalmente y se registraron las principales distancias entre sus componentes.

### Esquema geométrico del manipulador

<img src="./images/medidas.png" alt="medidas" width="700" />

**Figura.** Identificación de las dimensiones principales del Phantom X Pincher X100.

### Resultados de las mediciones

Las dimensiones obtenidas experimentalmente se presentan en la siguiente tabla. La interpretación geométrica de cada medida se establece preliminarmente a partir del esquema registrado durante la práctica.

| Símbolo | Descripción | Longitud [mm] |
| :---: | :--- | ---: |
| $L_1$ | Distancia desde la referencia de la base hasta el eje del hombro | 129.77 |
| $L_2$ | Distancia entre los ejes del hombro y el codo | 104.74 |
| $L_3$ | Distancia entre los ejes del codo y la muñeca | 104.50 | 
| $L_4$ | Distancia desde el eje de la muñeca hasta la base de la pinza | 73.54 |
| $W_e$ | Ancho total de la pinza | 79.64 |
| $W_i$ | Abertura interior de la pinza | 40.39 |

**Tabla 2.** Dimensiones experimentales del manipulador Phantom X Pincher X100.

Para la posterior determinación de los parámetros Denavit-Hartenberg, es necesario identificar los centros y ejes de rotación de cada articulación, así como establecer la ubicación del punto central de herramienta (TCP).

<img src="./images/esquema.png" alt="esquema" width="700" />

## Actividad 4. Movimiento individual de articulaciones

Se realiza un programa en Python que permite seleccionar una articulación y establecer diferentes posiciones angulares.
El programa permite controlar individualmente las cinco articulaciones
del robot:

- Base.
- Hombro.
- Codo.
- Muñeca.
- Pinza.

Para cada articulación se establece una posición de referencia a
partir de la lectura del servomotor y se seleccionan tres posiciones
angulares dentro de los límites seguros de operación.

Después de alcanzar cada posición objetivo, la articulación retorna
a su posición de referencia.

### Implementación
La comunicación entre el programa y el controlador del robot se
realiza mediante mensajes de tipo `sensor_msgs/msg/JointState`.

| Tópico | Función |
| :--- | :--- |
| `/pincher/command` | Envío de posiciones articulares deseadas. |
| `/pincher/joint_states_raw` | Lectura de las posiciones articulares reportadas por el controlador. |

Las posiciones angulares ingresadas por el usuario se expresan en
grados y posteriormente se convierten a radianes, de acuerdo con
las unidades utilizadas en ROS 2.

$$
q_{rad}=q_{deg}\frac{\pi}{180}
$$

### Funcionamiento del programa

El procedimiento implementado consiste en:

1. Seleccionar la articulación que se desea controlar.
2. Obtener su posición angular actual.
3. Establecer los límites articulares autorizados.
4. Ingresar tres posiciones angulares objetivo.
5. Verificar que las posiciones se encuentren dentro de los límites.
6. Ejecutar el movimiento de manera progresiva.
7. Verificar la posición alcanzada.
8. Regresar a la posición de referencia.

Para evitar desplazamientos bruscos, el programa divide el movimiento
en incrementos angulares máximos de 5°, verificando la posición
reportada antes de continuar con el siguiente incremento.

### Error de posicionamiento

El error angular se determina mediante la diferencia entre la
posición deseada y la posición reportada por el servomotor.

$$
e_q=q_{deseado}-q_{medido}
$$

El programa establece una tolerancia de posicionamiento de 0.6°,
utilizada como criterio para confirmar la llegada a cada posición.

### Código fuente

El código desarrollado para esta actividad se encuentra disponible
en el siguiente enlace:

El código desarrollado para esta actividad se encuentra disponible
en el siguiente enlace:

- [Movimiento individual de articulaciones](./Actividad_04/movimiento_individual.py)

### Resultados experimentales

Durante las pruebas de movimiento individual se registraron las
posiciones angulares deseadas y las posiciones reportadas por
los servomotores.

| Articulación | Referencia 1 [°] | Posición 1 [°] | Referencia 2 [°] | Posición 2 [°] | Referencia 3 [°] | Posición 3 [°] | Retorno correcto |
|---|---:|---:|---:|---:|---:|---:|:---:|
| Base | 20 | 19,94 | 30 | 29,91 | −20 | −19,94 | Sí |
| Hombro | −10 | −10,26 | 10 | 10,26 | −20 | −20,53 | Sí |
| Codo | 5 | 5,28 | −5 | −4,69 | −10 | −10,26 | No |
| Muñeca* | 20 | 20,00 | −20 | −20,39 | 30 | 30,21 | Sí |
| Pinza* | −20 | −20,24 | 10 | 9,82 | −40 | −39,59 | Sí |

**Tabla 3.** Posiciones articulares deseadas y medidas durante
las pruebas de movimiento individual.

*Para la muñeca y la pinza se presentan posiciones propuestas
de ensayo, sin registros experimentales disponibles.*

### Análisis de resultados

A partir de las posiciones registradas se obtuvieron los
siguientes errores angulares:

 Articulación | Error 1 [°] | Error 2 [°] | Error 3 [°] | Error absoluto máximo [°] | Error medio absoluto [°] |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Base | 0.06 | 0.09 | -0.06 | 0.09 | 0.07 |
| Hombro | 0.26 | -0.26 | 0.53 | 0.53 | 0.35 |
| Codo | -0.28 | -0.31 | 0.26 | 0.31 | 0.28 |
| Muñeca* | 0.00 | 0.39 | -0.21 | 0.39 | 0.20 |
| Pinza* | 0.24 | 0.18 | -0.41 | 0.41 | 0.28 |

**Tabla 4.** Errores de posicionamiento articular.

Los resultados obtenidos muestran que las posiciones angulares
registradas presentan errores inferiores a la tolerancia de
0.6° establecida en el programa.

La base presentó el menor error máximo de posicionamiento,
mientras que el hombro presentó el mayor error entre las
articulaciones evaluadas.

Durante las pruebas se presentaron interrupciones en la
ejecución del programa, particularmente durante el retorno
del codo a su posición de referencia. Estas dificultades
limitaron la recopilación completa de los resultados.

No obstante, las mediciones disponibles permiten verificar
el funcionamiento del control individual y la comunicación
entre ROS 2 y los servomotores de las articulaciones evaluadas.

## Actividad 5. Calibración de cero y error articular

Para  caracterizar la precisión del posicionamiento, se realizó un
procedimiento de calibración mediante la comparación entre las
posiciones angulares deseadas y las posiciones reportadas por los
servomotores.

A partir de los errores obtenidos se determinaron los desplazamientos
de cero necesarios para compensar el error sistemático de cada
articulación.

Para cada una de las cinco articulaciones se establecieron cinco
posiciones angulares de referencia, distribuidas alrededor de la
posición de cero.

| Articulación | Posiciones de referencia [°] |
| :--- | :---: |
| Base | -60, -30, 0, 30, 60 |
| Hombro | -40, -20, 0, 20, 40 |
| Codo | -60, -30, 0, 30, 60 |
| Muñeca | -60, -30, 0, 30, 60 |
| Pinza | -40, -20, 0, 20, 40 |

**Tabla 5.** Posiciones angulares empleadas en la calibración.

El procedimiento implementado consiste en:

1. Ubicar las articulaciones en la posición de referencia.
2. Enviar una posición angular deseada.
3. Esperar la estabilización del servomotor.
4. Adquirir diez muestras de la posición articular.
5. Calcular el promedio de las posiciones medidas.
6. Determinar el error de posicionamiento.
7. Almacenar los resultados en un archivo CSV.
8. Calcular e implementar la corrección de cero.
9. Repetir el procedimiento para evaluar la corrección.

### Implementación

El programa utiliza los siguientes tópicos:

| Tópico | Función |
| :--- | :--- |
| `/pincher/command` | Envío de posiciones articulares deseadas. |
| `/joint_states` | Lectura de las posiciones articulares. |

Para reducir la influencia de las variaciones instantáneas en
la lectura de los servomotores, cada posición medida se calcula
como el promedio de diez muestras.

$$
q_m=\frac{1}{N}\sum_{i=1}^{N}q_i
$$

Donde $N=10$ corresponde al número de muestras adquiridas.

### Determinación del error articular

El error de posicionamiento se define como:

$$
e_q=q_d-q_m
$$

Donde:

- $q_d$: posición angular deseada.
- $q_m$: posición angular medida.
- $e_q$: error de posicionamiento articular.

Para caracterizar el comportamiento de cada articulación se
calcularon el error absoluto máximo, el error promedio y el
error correspondiente a la posición de referencia de cero.

**Error absoluto máximo:**

$$
e_{max}=\max_{i=1,\ldots,n}|e_{q,i}|
$$

**Error promedio:**

$$
\overline{e}_q=\frac{1}{n}\sum_{i=1}^{n}e_{q,i}
$$

Donde $n=5$ corresponde al número de posiciones evaluadas
para cada articulación.

### Resultados de la calibración inicial

| Articulación | Error absoluto máximo [°] | Error promedio [°] | Error en cero [°] |
| :--- | ---: | ---: | ---: |
| Base | 0.381 | 0.100 | 0.000 |
| Hombro | 1.672 | -0.123 | -0.293 |
| Codo | 0.997 | 0.000 | -0.293 |
| Muñeca | 0.997 | 0.393 | 0.557 |
| Pinza | 0.411 | 0.082 | 0.117 |

**Tabla 6.** Resultados de la calibración inicial.

<img src="./Actividad_05/calibracion.png" alt="Calibración inicial de las articulaciones" width="850" />

**Figura.** Comparación entre las posiciones deseadas y las
posiciones medidas antes de implementar la corrección de cero.

### Corrección de cero

Para compensar el error sistemático de posicionamiento se
utilizó el error promedio obtenido para cada articulación
como desplazamiento angular de corrección.

$$
\Delta q=\overline{e}_q
$$

La posición de mando corregida se establece mediante:

$$
q_{cmd}=q_d+\Delta q
$$

Los valores implementados en el parámetro `zero_offsets_deg`
del controlador corresponden a:

| Articulación | Corrección de cero [°] |
| :--- | ---: |
| Base | 0.10 |
| Hombro | -0.12 |
| Codo | 0.00 |
| Muñeca | 0.39 |
| Pinza | 0.08 |

**Tabla 7.** Desplazamientos angulares de corrección.

### Resultados posteriores a la corrección

Una vez incorporados los desplazamientos de cero, se repitió
el procedimiento de calibración para evaluar su influencia
sobre el posicionamiento articular.

| Articulación | Error absoluto máximo [°] | Error promedio [°] | Error en cero [°] |
| :--- | ---: | ---: | ---: |
| Base | 0.469 | -0.047 | 0.000 |
| Hombro | 1.935 | -0.059 | -0.293 |
| Codo | 0.968 | -0.047 | -0.323 |
| Muñeca | 0.704 | 0.053 | 0.293 |
| Pinza | 0.411 | 0.059 | 0.000 |

**Tabla 8.** Resultados posteriores a la corrección de cero.

<img src="./Actividad_05/calibracion_corregida.png" alt="Calibración corregida de las articulaciones" width="850" />

**Figura.** Comparación entre las posiciones deseadas y medidas
después de implementar la corrección de cero.

### Análisis de resultados

La implementación de la corrección de cero permitió reducir
la magnitud del error promedio en cuatro de las cinco
articulaciones del manipulador.

La muñeca presentó la mejora más significativa, pasando de
un error promedio de 0.393° a 0.053°. Asimismo, la pinza
presentó un error nulo en la posición de referencia de cero
después de implementar la corrección.

Por otra parte, el hombro presentó los mayores errores
absolutos de posicionamiento, alcanzando un valor de 1.935°
después de la corrección.

Estos resultados indican que la compensación de cero permite
reducir el error sistemático, pero no necesariamente disminuye
el error máximo en todo el rango de movimiento. Otros factores,
como la resolución del servomotor, la holgura mecánica, la
carga y la respuesta del controlador, pueden influir sobre
el posicionamiento.

Las mediciones corresponden a las posiciones reportadas por
el sistema de control y no a una medición angular externa
independiente.

### Código fuente y resultados

- [Programa de adquisición de datos](./Actividad_05/calibracion_medir.py)
- [Programa de análisis de calibración](./Actividad_05/calibracion_analisis.py)
- [Datos de calibración inicial](./Actividad_05/calibracion.csv)
- [Datos de calibración corregida](./Actividad_05/calibracion_corregida.csv)

## Actividad 6. Determinación de los límites articulares

Se definieron intervalos de movimiento para cada una de sus articulaciones, considerando las restricciones mecánicas del robot y las posibles interferencias entre sus eslabones y el mastíl que ocupa la cámara del entorno.

Estos límites se tuvieron en cuenta como restricciones en los algoritmos de cinemática inversa y generación de trayectorias desarrollados en las actividades posteriores.

### Límites articulares establecidos

| Articulación | Límite inferior (°) | Límite superior (°) | Rango de movimiento (°) |
|---|---:|---:|---:|
| Base | -150 | 150 | 300 |
| Hombro | -75 | 30 | 105 |
| Codo | -85 | 60 | 145 |
| Muñeca | -80 | 90 | 170 |
| Pinza | -60 | 30 | 90 |

Los valores anteriores están referenciados respecto a la posición cero de cada articulación. Sin embargo, para los siguientes ejercicios, estas restricciones impiden encontrar soluciones para los diferentes ejercicios, por lo tanto se decide ser mas flexible en sus limitaciones, teniendo en cuenta que NO inicen desde su posión de home


| Articulación | Límite inferior (°) | Límite superior (°) | Rango de movimiento (°) |
|---|---:|---:|---:|
| Base | -150 | 150 | 300 |
| Hombro | -75 | 130 | 205 |
| Codo | -85 | 130 | 215 |
| Muñeca | -80 | 90 | 170 |
| Pinza | -60 | 30 | 90 |

### Implementación de las restricciones

Los límites articulares permiten verificar si una configuración calculada se encuentra dentro de los intervalos de operación definidos para el manipulador.

De esta manera, durante el cálculo de la cinemática inversa, es posible descartar aquellas soluciones matemáticamente válidas que excedan las restricciones articulares establecidas.

La implementación de estas restricciones puede consultarse en el siguiente código:

- [Cinemática inversa](Actividad_12/cinematica_inversa.py)

### Análisis de resultados

La articulación de la base presenta el mayor rango de movimiento, mientras que la pinza presentan el intervalo más restringido, esto se debe a su geometría de accionamiento, pues los eslabones que giran en la pinza esta diseñados para moverse en una sola dirección y por lo tanto,  se restringe el movimiento..

Es importante considerar que una configuración que cumple individualmente los límites articulares no garantiza la ausencia de colisiones entre los eslabones, la superficie de trabajo u otros elementos del entorno.

## Actividad 7. Movimiento simultáneo de las articulaciones

Para controlar simultáneamente las articulaciones del manipulador, se crea una rutina para enviar diferentes configuraciones articulares al controlador del robot.

A diferencia del movimiento individual desarrollado en la Actividad 4, en esta rutina se envían las referencias de todas las articulaciones mediante un mismo mensaje, permitiendo su desplazamiento simultáneo hacia la configuración deseada.

### Configuraciones articulares

Las configuraciones programadas en la rutina se presentan en la siguiente tabla:

| Configuración | Base (°) | Hombro (°) | Codo (°) | Muñeca (°) | Pinza (°) |
|---|---:|---:|---:|---:|---:|
| HOME | 0 | 0 | 0 | 0 | 0 |
| 1 | 25 | 25 | 20 | -20 | 0 |
| 2 | -35 | 35 | -30 | 30 | 0 |
| 3 | 85 | -20 | 55 | 25 | 0 |
| 4 | 80 | -35 | 55 | -45 | 0 |

### Descripción de la rutina

La secuencia comienza en la posición HOME y ejecuta sucesivamente las cuatro configuraciones articulares. Entre cada configuración, el manipulador retorna a HOME antes de continuar con el siguiente movimiento.

Se estableció una pausa de 7.5 segundos entre los comandos enviados al robot.

El siguiente diagrama presenta la secuencia programada:

​```mermaid
flowchart TD
    A[Inicio] --> B[HOME]
    B --> C[Configuración 1]
    C --> D[HOME]
    D --> E[Configuración 2]
    E --> F[HOME]
    F --> G[Configuración 3]
    G --> H[HOME]
    H --> I[Configuración 4]
    I --> J[HOME]
    J --> K[Fin]
​```

### Código implementado

El programa utiliza mensajes de tipo JointState para transmitir las referencias articulares al tópico de comandos del manipulador.

- [Código de movimiento simultáneo](Actividad_07/secuencias.py)

### Evidencia

<!-- Insertar video de la ejecución de la rutina -->

### Análisis

El envío simultáneo de referencias permite realizar movimientos coordinados de múltiples articulaciones y alcanzar configuraciones espaciales más complejas que aquellas obtenidas mediante el movimiento individual.

Sin embargo, el envío simultáneo de comandos no garantiza que todas las articulaciones alcancen sus posiciones finales al mismo tiempo. Esto depende de las distancias articulares recorridas, las velocidades y la respuesta de los actuadores.

Para obtener una sincronización temporal de los movimientos es necesario implementar métodos de interpolación articular, los cuales se estudian en las actividades posteriores.

## Actividad 8. Movimiento secuencial de las articulaciones

Se implementó una rutina de movimiento secuencial con el bjetivo de alcanzar una configuración articular determinada mediante el desplazamiento consecutivo de cada articulación, manteniendo las referencias de las demás articulaciones durante cada movimiento.

### Configuración articular seleccionada

| Articulación | Posición HOME (°) | Posición objetivo (°) |
|---|---:|---:|
| Base | 0 | 85 |
| Hombro | 0 | -20 |
| Codo | 0 | 55 |
| Muñeca | 0 | 25 |
| Pinza | 0 | 0 |

### Descripción de la rutina

El manipulador comienza en la posición HOME y ejecuta los movimientos articulares de manera consecutiva, desde la base hasta la pinza.

Una vez alcanzada la configuración objetivo, se realiza el retorno a HOME siguiendo el orden inverso de las articulaciones.

El programa incorpora una tolerancia de posicionamiento de 2° y un tiempo máximo de espera de 10 segundos para cada movimiento. Si se supera este tiempo, el programa genera una advertencia y continúa con la secuencia.

### Diagrama de flujo

```mermaid
flowchart TD
    A[Inicio] --> B[HOME]
    B --> C[Movimiento de la base]
    C --> D[Movimiento del hombro]
    D --> E[Movimiento del codo]
    E --> F[Movimiento de la muñeca]
    F --> G[Comando de la pinza]
    G --> H[Configuración objetivo]
    H --> I[Retorno de la pinza]
    I --> J[Retorno de la muñeca]
    J --> K[Retorno del codo]
    K --> L[Retorno del hombro]
    L --> M[Retorno de la base]
    M --> N[HOME]
    N --> O[Fin]
```

### Código implementado

- [Código de movimiento secuencial](Actividad_08/rutina4.py)

### Evidencia experimental

<!-- Insertar video de la ejecución de la rutina -->

### Comparación con el movimiento simultáneo

| Característica | Movimiento simultáneo | Movimiento secuencial |
|---|---|---|
| Envío de referencias | Todas las articulaciones | Una articulación a la vez |
| Tiempo de ejecución esperado | Menor | Mayor |
| Trayectoria | Movimiento combinado | Movimiento por etapas |
| Observación individual | Menos directa | Más sencilla |
| Configuraciones intermedias | Dependientes de los actuadores | Determinadas por el orden de movimiento |

### Análisis

Aunque los movimientos simultáneo y secuencial permiten alcanzar una misma configuración articular final, las trayectorias descritas por el efector final son diferentes.

El movimiento secuencial facilita la observación del comportamiento individual de las articulaciones, pero puede incrementar el tiempo total de ejecución.

Ninguno de los dos métodos garantiza por sí mismo una trayectoria cartesiana específica del efector final.

## Actividad 9. Interpolación articular lineal y quíntica

Se implementaron dos métodos de interpolación articular para generar trayectorias entre una configuración inicial. Su propósito es comparar el comportamiento de los perfiles de movimiento lineal y polinómico de quinto grado, tanto desde el punto de vista teórico como experimental.

### Interpolación lineal

La interpolación lineal establece una variación de la posición articular proporcional al tiempo:

$$
q(t)=q_i+(q_f-q_i)\frac{t}{T}
$$

Donde:

- $q_i$: posición articular inicial.
- $q_f$: posición articular final.
- $T$: duración de la trayectoria.
- $t$: tiempo transcurrido.

Este método genera un perfil de velocidad constante durante el movimiento, con cambios abruptos de velocidad al inicio y al finalizar la trayectoria.

### Interpolación quíntica

La interpolación quíntica utiliza un polinomio de quinto grado para generar una trayectoria que satisface las condiciones de posición, velocidad y aceleración en sus extremos.

Definiendo el tiempo normalizado:

$$
s=\frac{t}{T}
$$

La posición articular se calcula mediante:

$$
q(t)=q_i+(q_f-q_i)(10s^3-15s^4+6s^5)
$$

Este polinomio permite establecer las siguientes condiciones de frontera:

$$
\dot{q}(0)=\dot{q}(T)=0
$$

$$
\ddot{q}(0)=\ddot{q}(T)=0
$$

De esta manera, las referencias presentan transiciones suaves de velocidad y aceleración al inicio y al final del movimiento.

### Parámetros del ensayo

| Parámetro | Valor |
|---|---:|
| Duración de la trayectoria | 3 s |
| Periodo nominal de actualización | 0.05 s |
| Frecuencia nominal de actualización | 20 Hz |
| Tiempo adicional de estabilización | 2 s |

La configuración articular objetivo utilizada para comparar ambos métodos fue:

| Articulación | Posición objetivo (°) |
|---|---:|
| Base | 50 |
| Hombro | -25 |
| Codo | 25 |
| Muñeca | -40 |

### Códigos implementados

- [Interpolación articular](Actividad_09/interpolacion.py)
- [Implementación de interpolación mediante ROS 2](Actividad_09/interpolacion_ros.py)

### Resultados experimentales

Durante la ejecución de ambas trayectorias se registraron las referencias articulares y las posiciones reportadas por el manipulador.

#### Comparación de posiciones articulares

<p align="center">
  <img src="Actividad_09/resultados_actividad9/comparacion_posiciones.png" width="850">
</p>

#### Comparación de errores de seguimiento

El error de seguimiento se calcula como la diferencia entre la referencia articular y la posición reportada:

$$
e(t)=q_{\mathrm{ref}}(t)-q_{\mathrm{real}}(t)
$$

<p align="center">
  <img src="Actividad_09/resultados_actividad9/comparacion_errores.png" width="850">
</p>

### Error cuadrático medio (RMSE)

Para cuantificar el desempeño de ambos métodos se utilizó la raíz del error cuadrático medio:

$$
RMSE=\sqrt{\frac{1}{N}\sum_{k=1}^{N}(q_{\mathrm{ref},k}-q_{\mathrm{real},k})^2}
$$

Los resultados obtenidos durante los ensayos fueron:

| Articulación | RMSE lineal (°) | RMSE quíntica (°) |
|---|---:|---:|
| Base | 9.901 | 13.350 |
| Hombro | 4.545 | 5.866 |
| Codo | 5.038 | 6.379 |
| Muñeca | 7.128 | 9.729 |

### Error absoluto final

| Articulación | Interpolación lineal (°) | Interpolación quíntica (°) |
|---|---:|---:|
| Base | 0.440 | 0.440 |
| Hombro | 0.513 | 0.513 |
| Codo | 0.953 | 0.953 |
| Muñeca | 0.176 | 0.176 |

### Archivos de resultados

- [Datos experimentales de interpolación lineal](Actividad_09/resultados_actividad9/ensayo_lineal.csv)
- [Datos experimentales de interpolación quíntica](Actividad_09/resultados_actividad9/ensayo_quintica.csv)
- [Resultados RMSE](Actividad_09/resultados_actividad9/rmse.csv)

### Análisis de resultados

La interpolación quíntica presenta un perfil de referencia más suave al inicio y al final del movimiento, debido a las condiciones de velocidad y aceleración impuestas por el polinomio.

Sin embargo, los resultados experimentales muestran que la interpolación lineal presentó menores errores RMSE para las cuatro articulaciones evaluadas.

Este comportamiento puede estar relacionado con la mayor velocidad máxima requerida por la interpolación quíntica en la región intermedia de la trayectoria, así como con las limitaciones dinámicas de los actuadores y el retardo del sistema de control.

A pesar de las diferencias durante el movimiento, ambos métodos alcanzaron errores finales inferiores a 1° en todas las articulaciones evaluadas.

Por lo tanto, una trayectoria matemáticamente más suave no implica necesariamente un menor error de seguimiento en el robot real. También es necesario considerar la duración del movimiento y la capacidad de respuesta de los actuadores.

## Actividad 10. Seguimiento de trayectorias sinusoidales

Se desarrolló una rutina para evaluar la capacidad de seguimiento ante referencias de posición sinusoidales.

El objetivo consiste en analizar la influencia de la amplitud y la frecuencia de la trayectoria sobre el error de seguimiento del actuador.

### Generación de la trayectoria

La referencia de posición articular se define mediante la siguiente expresión:

$$
q(t)=q_0+A\sin(2\pi ft)
$$

Donde:

- $q_0$: posición angular central.
- $A$: amplitud del movimiento en grados.
- $f$: frecuencia de oscilación en Hz.
- $t$: tiempo transcurrido en segundos.

Derivando la expresión anterior se obtiene la velocidad angular:

$$
\dot{q}(t)=2\pi fA\cos(2\pi ft)
$$

Por lo tanto, la velocidad angular máxima requerida para seguir la trayectoria es:

$$
|\dot{q}|_{\max}=2\pi fA
$$

Se observa que el incremento de la amplitud o de la frecuencia aumenta directamente la velocidad requerida por el actuador.

### Parámetros de experimentación

Para los ensayos presentados se seleccionó la articulación del codo.

| Parámetro | Valor |
|---|---|
| Articulación evaluada | Codo |
| Posición central | 0° |
| Amplitudes | 20° y 35° |
| Frecuencias | 0.1 Hz y 0.2 Hz |
| Ciclos por ensayo | 3 |
| Frecuencia nominal de envío de referencias | 50 Hz |
| Periodo nominal de actualización | 0.02 s |

Las combinaciones evaluadas fueron:

| Ensayo | Amplitud (°) | Frecuencia (Hz) | Duración (s) | Velocidad máxima teórica (°/s) |
|---|---:|---:|---:|---:|
| 1 | 20 | 0.1 | 30 | 12.57 |
| 2 | 20 | 0.2 | 15 | 25.13 |
| 3 | 35 | 0.1 | 30 | 21.99 |
| 4 | 35 | 0.2 | 15 | 43.98 |

### Implementación mediante ROS 2

El programa genera periódicamente las referencias sinusoidales y las publica mediante mensajes de tipo `JointState` en el tópico `/pincher/command`.

Simultáneamente, se reciben las posiciones articulares reportadas mediante el tópico `/joint_states`, permitiendo calcular el error de seguimiento durante cada ensayo.

Los datos de tiempo, posición deseada, posición reportada y error se almacenan en archivos CSV para su posterior análisis.

### Código implementado

- [Código de seguimiento sinusoidal](Actividad_10/sinusoidal.py)

### Resultados experimentales

<p align="center">
  <img src="Actividad_10/sinusoidal.png" width="850">
</p>

La figura presenta la comparación entre la trayectoria deseada y la posición reportada por el manipulador para las cuatro combinaciones de amplitud y frecuencia.

### Errores de seguimiento

Para evaluar el desempeño del actuador se calcularon el error absoluto máximo:

$$
e_{\max}=\max_{k}|q_{\mathrm{ref},k}-q_{\mathrm{real},k}|
$$

Y la raíz del error cuadrático medio:

$$
RMSE=\sqrt{\frac{1}{N}\sum_{k=1}^{N}(q_{\mathrm{ref},k}-q_{\mathrm{real},k})^2}
$$

| Ensayo | Amplitud (°) | Frecuencia (Hz) | Error máximo (°) | RMSE (°) |
|---|---:|---:|---:|---:|
| 1 | 20 | 0.1 | 6.095 | 3.729 |
| 2 | 20 | 0.2 | 11.549 | 6.998 |
| 3 | 35 | 0.1 | 10.406 | 6.371 |
| 4 | 35 | 0.2 | 20.293 | 12.415 |

### Archivos de resultados

- [Ensayo 1](Actividad_10/sin_A20_f0.1.csv)
- [Ensayo 2](Actividad_10/sin_A20_f0.2.csv)
- [Ensayo 3](Actividad_10/sin_A35_f0.1.csv)
- [Ensayo 4](Actividad_10/sin_A35_f0.2.csv)
- [Resumen de resultados](Actividad_10/sinusoidal_resumen.csv)
- [Carpeta con todos los registros experimentales](Actividad_10/)

### Análisis de resultados

Los resultados muestran que el error de seguimiento aumenta al incrementar tanto la amplitud como la frecuencia de la trayectoria sinusoidal.

Para una amplitud constante de 20°, al duplicar la frecuencia de 0.1 Hz a 0.2 Hz, el RMSE aumenta de 3.729° a 6.998°.

El mayor error se presenta en el ensayo de amplitud de 35° y frecuencia de 0.2 Hz, correspondiente a la trayectoria con mayor demanda de velocidad angular.

Este comportamiento puede atribuirse a las limitaciones dinámicas del actuador, al retardo del sistema de control y a su capacidad para responder a referencias de posición que varían continuamente.

En consecuencia, la selección de los parámetros de una trayectoria debe considerar no solamente los límites de posición articular, sino también la capacidad de seguimiento dinámico del manipulador.

## Actividad 11. Cinemática directa

Se desarrolló el modelo de cinemática directa con el objetivo de determinar la posición y orientación del efector final a partir de las variables articulares.

Para el modelo cinemático se consideraron las cuatro articulaciones rotacionales responsables del posicionamiento y orientación del efector final. La apertura de la pinza no se incluyó como variable del modelo.

### Dimensiones del manipulador

| Parámetro | Descripción | Magnitud (mm) |
|---|---|---:|
| L1 | Altura desde la base hasta el hombro | 129.77 |
| L2 | Longitud entre hombro y codo | 104.74 |
| L3 | Longitud entre codo y muñeca | 104.50 |
| L4 | Distancia desde la muñeca hasta el TCP | 73.54 |


### Parámetros de Denavit-Hartenberg

A partir de la geometría del manipulador y la asignación de los sistemas de referencia, se establecieron los siguientes parámetros de Denavit-Hartenberg bajo la convención clásica:

| Eslabón | θ | d (mm) | a (mm) | α (°) |
|---|---|---:|---:|---:|
| 1 | q₁ | 129.77 | 0 | -90 |
| 2 | q₂ + 90° | 0 | -104.74 | 0 |
| 3 | q₃ | 0 | -104.50 | 0 |
| 4 | q₄ - 90° | 0 | 0 | 90 |
| Herramienta | 0 | 73.54 | 0 | 0 |

### Matriz de transformación homogénea

La transformación asociada a cada eslabón está dada por:

$$
A_i=
\begin{bmatrix}
\cos\theta_i & -\sin\theta_i\cos\alpha_i & \sin\theta_i\sin\alpha_i & a_i\cos\theta_i\\
\sin\theta_i & \cos\theta_i\cos\alpha_i & -\cos\theta_i\sin\alpha_i & a_i\sin\theta_i\\
0 & \sin\alpha_i & \cos\alpha_i & d_i\\
0 & 0 & 0 & 1
\end{bmatrix}
$$

La transformación homogénea desde la base hasta el centro de la herramienta se obtiene mediante el producto:

$$
{}^{0}T_{\mathrm{TCP}}=A_1A_2A_3A_4T_{\mathrm{herramienta}}
$$

La matriz de transformación resultante contiene la información de posición y orientación del efector final:

$$
{}^{0}T_{\mathrm{TCP}}=
\begin{bmatrix}
R_{3\times3} & P_{3\times1}\\
0_{1\times3} & 1
\end{bmatrix}
$$

### Ecuaciones de posición

Considerando las dimensiones geométricas del manipulador, se define la distancia radial con signo:

$$
r=L_2\sin(q_2)+L_3\sin(q_2+q_3)+L_4\sin(q_2+q_3+q_4)
$$

Las coordenadas cartesianas del TCP están dadas por:

$$
x=r\cos(q_1)
$$

$$
y=r\sin(q_1)
$$

$$
z=L_1+L_2\cos(q_2)+L_3\cos(q_2+q_3)+L_4\cos(q_2+q_3+q_4)
$$

### Implementación 
Se desarrolló un programa que recibe las cuatro variables articulares expresadas en grados y calcula:

- Las matrices de transformación homogénea.
- La posición cartesiana del TCP en milímetros.
- La orientación del efector final mediante ángulos Roll, Pitch y Yaw.

El código también permite evaluar automáticamente las configuraciones articulares correspondientes a la Actividad 7.

- [Código de cinemática directa](Actividad_11/cinematica_directa.py)

Para realizar los cálculos sin controlar el robot físico:

```bash
python3 Actividad_11/cinematica_directa.py
```

Al ingresar `a7` se calculan las posiciones y orientaciones de las cinco configuraciones articulares programadas.

### Resultados
#### Posición cartesiana

| Configuración | q₁ (°) | q₂ (°) | q₃ (°) | q₄ (°) | X (mm) | Y (mm) | Z (mm) |
|---|---:|---:|---:|---:|---:|---:|---:|
| HOME | 0 | 0 | 0 | 0 | 0.00 | 0.00 | 412.55 |
| 1 | 25 | 25 | 20 | -20 | 135.25 | 63.07 | 365.24 |
| 2 | -35 | 35 | -30 | 30 | 91.22 | -63.88 | 379.91 |
| 3 | 85 | -20 | 55 | 25 | 7.65 | 87.47 | 350.56 |
| 4 | 80 | -35 | 55 | -45 | -9.62 | -54.57 | 380.42 |

#### Orientación del efector final
| Configuración | Roll (°) | Pitch (°) | Yaw (°) |
|---|---:|---:|---:|
| HOME | 0 | 0 | 0 |
| 1 | 0 | 25 | 25 |
| 2 | 0 | 35 | -35 |
| 3 | 0 | 60 | 85 |
| 4 | 0 | -25 | 80 |

Los ángulos de orientación se expresan siguiendo la convención:

$$
R=R_z(\mathrm{Yaw})R_y(\mathrm{Pitch})R_x(\mathrm{Roll})
$$

### Análisis

En la configuración HOME, el manipulador presenta una disposición vertical, por lo cual las coordenadas X e Y son iguales a cero y la altura del efector final corresponde a la suma de las dimensiones del modelo.

Los resultados permiten observar que la primera articulación determina la orientación del plano de movimiento del manipulador alrededor del eje vertical, mientras que las articulaciones del hombro, codo y muñeca determinan la posición radial, la altura y la inclinación del efector final.

## Actividad 12. Cinemática inversa

Se desarrolló un algoritmo para determinar las configuraciones articulares necesarias para alcanzar una posición y orientación deseadas del efector final.

Para ello, se implementó un método geométrico basado en las dimensiones del manipulador establecidas en la Actividad 11.

### Modelo geométrico

La pose deseada del efector final se encuentra definida por:

$$
P_d=(x,y,z,\phi)
$$

Donde $\phi$ representa la inclinación del efector final respecto al eje vertical en el plano de movimiento del manipulador.

$$
\phi=q_2+q_3+q_4
$$


### Cálculo de las variables articulares

#### Articulación 1 – Base

La distancia radial del efector final respecto al eje de rotación de la base es:

$$
\rho=\sqrt{x^2+y^2}
$$

Una primera solución para la articulación de la base se obtiene mediante:

$$
q_1=\operatorname{atan2}(y,x)
$$

El algoritmo también considera una configuración alternativa de la base, desplazada 180°, utilizando una distancia radial negativa.

Cuando el objetivo se encuentra sobre el eje vertical de la base, se conserva su posición articular actual.

#### Posición del centro de la muñeca

Para determinar la posición del centro de la muñeca se descuenta la contribución geométrica del último eslabón:

$$
r_w=r-L_4\sin(\phi)
$$

$$
z_w=z-L_1-L_4\cos(\phi)
$$

Donde $r$ corresponde a la distancia radial con signo asociada a la configuración de la base evaluada.

#### Articulación 3 – Codo

Aplicando la ley de cosenos:

$$
C_3=\frac{r_w^2+z_w^2-L_2^2-L_3^2}{2L_2L_3}
$$

Para que exista una solución geométrica real debe cumplirse:

$$
-1\leq C_3\leq1
$$

Las dos posibles configuraciones del codo se obtienen mediante:

$$
q_3=\operatorname{atan2}\left(\pm\sqrt{1-C_3^2},C_3\right)
$$

Estas soluciones corresponden a las configuraciones de codo positivo y codo negativo.

#### Articulación 2 – Hombro

Se definen los ángulos auxiliares:

$$
\beta=\operatorname{atan2}(r_w,z_w)
$$

$$
\alpha=\operatorname{atan2}
\left(L_3\sin(q_3),L_2+L_3\cos(q_3)\right)
$$

Por lo tanto:

$$
q_2=\beta-\alpha
$$

#### Articulación 4 – Muñeca

Finalmente, la posición angular de la muñeca se determina a partir de la orientación deseada del efector final:

$$
q_4=\phi-q_2-q_3
$$

### Validación y selección de soluciones

Debido a la existencia de múltiples soluciones para una misma pose cartesiana, el algoritmo realiza las siguientes verificaciones:

- Alcance geométrico del punto solicitado.
- Cumplimiento de los límites articulares establecidos en la Actividad 6.
- Validación de la solución mediante cinemática directa.
- Selección de la configuración válida más cercana a la posición articular actual.

Para seleccionar la solución se utiliza la distancia articular euclidiana:

$$
D=\sqrt{\sum_{i=1}^{4}(q_i-q_{i,\mathrm{actual}})^2}
$$

La configuración válida que presenta el menor valor de $D$ es seleccionada como referencia para el movimiento.

### Implementación mediante ROS 2

Se desarrolló un nodo de control que permite consultar la posición actual del manipulador, calcular la cinemática inversa y ejecutar movimientos hacia poses cartesianas deseadas.

El programa dispone de las siguientes opciones:

1. Consultar la posición actual.
2. Calcular la cinemática inversa sin ejecutar movimientos.
3. Ejecutar un movimiento hacia la pose cartesiana solicitada.
4. Finalizar el programa.

La trayectoria entre la configuración inicial y la configuración objetivo se genera mediante la interpolación articular quíntica estudiada en la Actividad 9.

| Parámetro | Valor |
|---|---:|
| Duración nominal del movimiento | 5 s |
| Frecuencia nominal de actualización | 10 Hz |
| Tolerancia articular final | 1° |
| Tiempo máximo de espera final | 10 s |
| Error máximo de seguimiento permitido | 5° |
| Desplazamiento articular máximo por prueba | 50° |

Durante el movimiento se conserva la posición de apertura de la pinza.

### Diagrama de flujo

```mermaid
flowchart TD
    A[Inicio] --> B[Lectura de posición articular]
    B --> C[Ingresar pose cartesiana deseada]
    C --> D[Calcular cinemática inversa]
    D --> E[Validar soluciones mediante cinemática directa y límites]
    E --> F{¿Existen soluciones válidas?}
    F -- No --> G[Rechazar objetivo]
    G --> C
    F -- Sí --> H[Seleccionar solución más cercana]
    H --> I{¿Confirmar movimiento?}
    I -- No --> C
    I -- Sí --> J[Generar trayectoria quíntica]
    J --> K[Ejecutar movimiento y supervisar seguimiento]
    K --> L[Consultar posición articular final]
    L --> M[Estimar pose mediante cinemática directa]
    M --> N[Calcular errores y guardar resultados]
```

### Códigos implementados

- [Algoritmo de cinemática inversa](Actividad_12/cinematica_inversa.py)
- [Control del manipulador mediante ROS 2](Actividad_12/actividad_12.py)
- [Modelo cinemático para RViz](Actividad_12/cinematica_rviz.py)

Para evaluar exclusivamente el algoritmo matemático, sin enviar comandos al robot:

```bash
python3 Actividad_12/cinematica_inversa.py
```

### Resultados experimentales

Durante las pruebas se enviaron diferentes poses cartesianas al manipulador. La pose final se estimó aplicando el modelo de cinemática directa a las posiciones angulares reportadas por los actuadores.

#### Comparación de poses deseadas y estimadas

| Ensayo | Pose deseada (X, Y, Z, φ) | Pose estimada (X, Y, Z, φ) | Objetivo confirmado |
|---|---|---|---|
| 1 | (82, 30, 397, 20°) | (81.46, 30.03, 397.18, 19.94°) | Sí |
| 2 | (147, 53, 352, 50°) | (150.13, 53.60, 349.41, 50.73°) | Sí |
| 3 | (134, 77, 343, 60°) | (138.98, 79.01, 338.51, 61.58°) | No |
| 4 | (99, 0, 391, 30°) | (103.99, -0.53, 388.79, 31.09°) | Sí |
| 5 | (93, 33, 391, 30°) | (102.10, 35.87, 386.81, 32.26°) | No |
| 6 | (-66, -24, 400, -20°) | (-71.60, -25.56, 398.55, -21.41°) | Sí |
| 7 | (-147, 12, 365, -45°) | (-152.46, 11.73, 361.56, -46.63°) | Sí |
| 8 | (0, 0, 412, 0°) | (-2.43, 0.17, 411.95, -1.47°) | No |

Las coordenadas cartesianas se expresan en milímetros y las orientaciones en grados.

### Cálculo de errores

El error de posición cartesiana se determina mediante la distancia euclidiana entre la posición deseada y la posición estimada:

$$
e_p=\sqrt{(x_d-x_e)^2+(y_d-y_e)^2+(z_d-z_e)^2}
$$

El error de orientación se calcula mediante la diferencia angular normalizada entre las orientaciones deseada y estimada:

$$
e_{\phi}=|\operatorname{wrap}_{180}(\phi_d-\phi_e)|
$$

| Ensayo | Error cartesiano (mm) | Error de orientación (°) |
|---|---:|---:|
| 1 | 0.572 | 0.059 |
| 2 | 4.106 | 0.733 |
| 3 | 6.998 | 1.584 |
| 4 | 5.481 | 1.085 |
| 5 | 10.421 | 2.258 |
| 6 | 5.988 | 1.408 |
| 7 | 6.459 | 1.628 |
| 8 | 2.434 | 1.466 |

### Resumen general de los ensayos

Considerando la totalidad de los 28 registros almacenados durante la experimentación, se obtuvieron los siguientes resultados:

| Indicador | Resultado |
|---|---:|
| Total de registros | 28 |
| Objetivos articulares confirmados | 25 |
| Objetivos no confirmados | 3 |
| Porcentaje de confirmación | 89.29 % |
| Error cartesiano medio | 3.235 mm |
| Error cartesiano máximo | 10.421 mm |
| Error de orientación medio | 0.687° |
| Error de orientación máximo | 2.258° |

- [Registro completo de resultados experimentales](Actividad_12/resultados_actividad_12.csv)

### Evidencia experimental

<!-- Insertar fotografías o videos del funcionamiento de la cinemática inversa -->

### Análisis de resultados

El algoritmo de cinemática inversa permitió determinar configuraciones articulares para diferentes posiciones y orientaciones cartesianas del efector final.

De los 28 registros experimentales, 25 cumplieron el criterio de confirmación articular establecido en el programa, lo que representa un porcentaje de confirmación del 89.29 %.

Las diferencias entre las poses deseadas y estimadas pueden estar asociadas con los errores de posicionamiento de los actuadores, la resolución de los sensores articulares y las limitaciones del sistema de control.

Asimismo, pequeños errores angulares pueden amplificarse en el espacio cartesiano debido a las dimensiones geométricas del manipulador.

Debe considerarse que la confirmación del objetivo se realiza en el espacio articular y que las posiciones cartesianas se estiman mediante el modelo cinemático. Por lo tanto, los resultados no constituyen una medición cartesiana independiente de la precisión absoluta del robot.

## Actividad 13. Enseñanza y reproducción secuencial de poses (Teach and Repeat)

Se desarrolló una aplicación mediante Python y ROS 2 que permite enseñar, almacenar y reproducir configuraciones articulares del manipulador Phantom X Pincher X100, implementando el principio de programación por enseñanza y repetición (Teach and Repeat).

El sistema permite posicionar el manipulador mediante la interfaz de control articular, registrar las posiciones alcanzadas y ejecutar posteriormente una secuencia automática de movimientos sin necesidad de introducir manualmente los valores angulares.

### Enseñanza y almacenamiento de poses

Cada pose se representa mediante un vector de cinco posiciones articulares:

$$
\mathbf{q}=[q_1,q_2,q_3,q_4,q_5]^T
$$

Donde las variables corresponden a la base, hombro, codo, muñeca y pinza, respectivamente.

El procedimiento de enseñanza consiste en:

1. Posicionar el manipulador mediante la interfaz de control articular.
2. Consultar las posiciones articulares actuales.
3. Asignar un nombre a la pose.
4. Verificar que el manipulador se encuentra en reposo.
5. Almacenar la configuración en un archivo YAML.
6. Repetir el procedimiento para las demás poses.

Las configuraciones almacenadas pueden recuperarse en posteriores ejecuciones del programa.

### Interfaz de usuario

Se implementó un menú interactivo desde la terminal que proporciona las siguientes funcionalidades:

| Opción | Funcionalidad |
| :---: | :--- |
| 1 | Consultar la posición articular actual |
| 2 | Guardar una nueva pose |
| 3 | Mostrar las poses almacenadas |
| 4 | Ejecutar una pose individual |
| 5 | Reproducir todas las poses secuencialmente |
| 6 | Modificar el tiempo de transición |
| 7 | Eliminar una pose |
| 8 | Eliminar todas las poses |
| 9 | Finalizar el programa |

### Planificación del movimiento articular

Para realizar la transición entre dos configuraciones articulares se calcula el desplazamiento angular requerido por cada articulación:

$$
\Delta q_i=|q_{i,f}-q_{i,0}|
$$

A partir del tiempo de transición seleccionado se determina la velocidad articular correspondiente:

$$
\omega_i=\frac{\Delta q_i}{T}
$$

Cuando alguna articulación requiere una velocidad superior al límite configurado, el programa aumenta automáticamente el tiempo de transición.

De esta manera, se busca coordinar la llegada de las articulaciones a la configuración objetivo, aprovechando el control interno de posición y velocidad de los servomotores DYNAMIXEL.

### Parámetros de funcionamiento

| Parámetro | Valor |
| :--- | :---: |
| Tiempo de transición predeterminado | 5 s |
| Tiempo mínimo solicitado | 3 s |
| Velocidad máxima en el robot físico | 12°/s |
| Velocidad máxima en simulación | 35°/s |
| Tolerancia de posicionamiento articular | 2° |
| Tiempo adicional de espera | 5 s |
| Margen de velocidad | 95 % |

### Implementación mediante ROS 2

El programa establece comunicación con el controlador del manipulador mediante los siguientes tópicos:

| Tópico | Funcionalidad |
| :--- | :--- |
| `/pincher/joint_states_raw` | Recepción de las posiciones articulares actuales |
| `/pincher/teach_command` | Envío de posiciones objetivo y velocidades articulares |
| `/pincher/teach_ack` | Confirmación de recepción y aceptación de comandos |

Adicionalmente, el programa consulta los parámetros del controlador para identificar automáticamente si se está trabajando con el manipulador físico o en simulación.

### Supervisión y validación del movimiento

Durante la reproducción de las poses se supervisa continuamente la diferencia entre las posiciones articulares deseadas y las medidas:

$$
e_i=|q_{i,d}-q_{i,m}|
$$

El error máximo de posicionamiento se determina mediante:

$$
e_{\max}=\max(e_1,e_2,e_3,e_4,e_5)
$$

Una configuración se considera alcanzada cuando el error máximo es inferior o igual a 2° durante cinco lecturas consecutivas y se ha completado el tiempo de transición planificado.

El programa también incorpora verificaciones de límites articulares, retroalimentación, progreso del movimiento y detención voluntaria mediante la tecla `Q`.

### Diagrama de flujo

```mermaid
flowchart TD
    A[Inicio] --> B[Inicializar ROS 2]
    B --> C[Consultar posiciones articulares]
    C --> D[Menú interactivo]
    D --> E[Enseñar pose]
    E --> F[Almacenar configuración en YAML]
    F --> D
    D --> G[Reproducir secuencia]
    G --> H[Planificar tiempo y velocidades]
    H --> I[Validar y confirmar ejecución]
    I --> J[Enviar configuración objetivo]
    J --> K[Supervisar movimiento]
    K --> L{¿Pose alcanzada?}
    L -- No --> M[Detener secuencia y solicitar retención]
    L -- Sí --> N[Registrar resultados]
    N --> O{¿Existen más poses?}
    O -- Sí --> H
    O -- No --> D
    M --> D
    D --> P[Finalizar programa]
```

### Código implementado

- [Código de enseñanza y reproducción de poses](Actividad_13/actividad_13.py)

Para iniciar la aplicación, con el controlador ROS 2 correspondiente previamente iniciado, se ejecuta:

```bash
python3 Actividad_13/actividad_13.py
```

El programa genera los siguientes archivos:

- `poses_actividad_13.yaml`: almacenamiento de las configuraciones articulares enseñadas.
- `resultados_actividad_13_v2.csv`: registro de posiciones deseadas, posiciones medidas, errores articulares, tiempos de ejecución y confirmación de las poses.

### Evidencia experimental

En el siguiente video se presenta la reproducción automática de una secuencia de poses previamente enseñadas al manipulador físico Phantom X Pincher X100.

- [Ver video de ejecución secuencial de poses](https://drive.google.com/file/d/16hH8gpBMndPhnZaZyrMR0ExooaOt2L3Z/view?usp=sharing)

### Análisis de resultados

La implementación del método Teach and Repeat permite simplificar la programación del manipulador mediante la enseñanza directa de configuraciones articulares y su posterior reproducción automática.

El almacenamiento de las poses en un archivo YAML permite reutilizar las secuencias de movimiento, mientras que la planificación de velocidades y la supervisión de los errores articulares permiten verificar el cumplimiento de las configuraciones objetivo.

Esta metodología constituye una aproximación a los sistemas de programación por enseñanza utilizados en manipuladores industriales, en los cuales se registran posiciones de trabajo para su posterior ejecución repetitiva.
## Actividad 14. Trazado de figuras geométricas

Se desarrolló una rutina de generación y seguimiento de trayectorias cartesianas integrando los conceptos de interpolación quíntica, cinemática directa y cinemática inversa estudiados en las actividades anteriores.

La implementación permite seleccionar y ejecutar el trazado de tres figuras geométricas en el entorno virtual RViz:

- Cuadrado.
- Triángulo equilátero.
- Círculo.

### Modelo cinemático del robot virtual

Para garantizar la correspondencia entre las posiciones cartesianas calculadas y las transformaciones del modelo URDF utilizado en RViz, se emplearon los siguientes parámetros geométricos:

| Parámetro | Dimensión (mm) |
|---|---:|
| L1 | 54.00 |
| L2 | 99.50 |
| L3 | 99.50 |
| L4 | 83.50 |

Estos parámetros corresponden al modelo virtual y a su sistema de referencia, por lo que presentan diferencias respecto a las dimensiones empleadas en el modelo del manipulador físico.

La posición del TCP se consulta mediante las transformaciones TF de ROS 2 entre los siguientes sistemas de referencia:

- Base: `phantomx_pincher_arm_base_link`.
- Efector final: `phantomx_pincher_end_effector`.

### Parámetros de las figuras

Las tres figuras se definieron sobre un plano horizontal, manteniendo constante la altura y la orientación de la herramienta.

| Parámetro | Valor |
|---|---:|
| Centro en X | 150 mm |
| Centro en Y | 0 mm |
| Altura Z | 274 mm |
| Inclinación del efector final | 45° |
| Periodo nominal de actualización | 0.05 s |
| Frecuencia nominal de actualización | 20 Hz |

| Figura | Dimensión característica | Tiempo de trazado | Puntos de referencia |
|---|---|---:|---:|
| Cuadrado | Lado de 40 mm | 16 s | 321 |
| Triángulo equilátero | Lado de 34 mm | 12 s | 241 |
| Círculo | Radio de 20 mm | 16 s | 321 |

### Generación de trayectorias cartesianas

Para el trazado del cuadrado y del triángulo se realiza una interpolación quíntica entre los vértices consecutivos de cada figura.

Dados dos puntos cartesianos consecutivos, la trayectoria se define mediante:

$$
P(t)=P_A+s(t)(P_B-P_A)
$$

Donde el factor de interpolación está dado por:

$$
s(t)=10u^3-15u^4+6u^5
$$

$$
u=\frac{t}{T}
$$

Este procedimiento permite generar referencias con velocidad y aceleración nulas en los extremos de cada segmento.

Para el círculo se emplea una parametrización angular:

$$
x=x_c+R\cos(\theta)
$$

$$
y=y_c+R\sin(\theta)
$$

$$
z=z_c
$$

Con una variación angular definida mediante:

$$
\theta(t)=\pi+2\pi s(t)
$$

De esta manera, el círculo se recorre de forma continua, sin realizar paradas en cada punto de su discretización.

Para cada punto cartesiano generado se calcula la configuración articular correspondiente mediante cinemática inversa, verificando los límites articulares, la continuidad del movimiento y la solución obtenida mediante cinemática directa.

### Implementación en ROS 2 y RViz

El programa realiza las siguientes operaciones:

1. Verificación del funcionamiento del controlador en modo virtual.
2. Selección de la figura geométrica.
3. Generación y validación de la trayectoria cartesiana.
4. Aproximación al punto inicial mediante interpolación articular quíntica.
5. Ejecución del trazado.
6. Registro de las posiciones del TCP mediante TF.
7. Generación de gráficas y archivos CSV.
8. Retorno a la posición HOME.

La aproximación inicial y el retorno a HOME tienen una duración nominal de 5 segundos cada uno.

Para visualizar el trazado se utilizaron mensajes de tipo `MarkerArray`, publicados en el tópico:

`/actividad14/trazado`

Los elementos visualizados en RViz corresponden a:

- Línea gris: contorno de la figura de referencia.
- Línea verde: trayectoria recorrida por el TCP.
- Punto rojo: posición instantánea del efector final.

### Diagrama de flujo

```mermaid
flowchart TD
    A[Inicio] --> B[Verificar controlador virtual]
    B --> C[Seleccionar figura]
    C --> D[Generar trayectoria cartesiana]
    D --> E[Calcular cinemática inversa]
    E --> F[Validar trayectoria]
    F --> G[Aproximación al punto inicial]
    G --> H[Ejecutar trazado]
    H --> I[Registrar posiciones mediante TF]
    I --> J[Guardar resultados y gráficas]
    J --> K[Retorno a HOME]
    K --> L[Fin]
```

### Códigos implementados

- [Generación de trayectorias cartesianas](Actividad_14/trazado_figura.py)
- [Implementación del trazado mediante ROS 2](Actividad_14/trazado_ros.py)
- [Selección y trazado de figuras](Actividad_14/trazado_ros_figuras.py)
- [Versión final con retorno a HOME](Actividad_14/trazado_ros_figuras_home.py)

Las instrucciones complementarias de ejecución se encuentran en el [README de la actividad](Actividad_14/README.md).

### Resultados obtenidos

#### Trazado del cuadrado

<p align="center">
  <img src="Actividad_14/resultados_actividad14/cuadrado_20261212_172157_482036/comparacion_xy.png" width="400">
  <img src="Actividad_14/resultados_actividad14/cuadrado_20261212_172157_482036/error_cartesiano.png" width="400">
</p>

#### Trazado del triángulo equilátero

<p align="center">
  <img src="Actividad_14/resultados_actividad14/triangulo_20261212_170545_483646/comparacion_xy.png" width="400">
  <img src="Actividad_14/resultados_actividad14/triangulo_20261212_170545_483646/error_cartesiano.png" width="400">
</p>

#### Trazado del círculo

<p align="center">
  <img src="Actividad_14/resultados_actividad14/circulo_20261212_172311_160954/comparacion_xy.png" width="400">
  <img src="Actividad_14/resultados_actividad14/circulo_20261212_172311_160954/error_cartesiano.png" width="400">
</p>

### Error de seguimiento cartesiano

Para evaluar la correspondencia entre la trayectoria deseada y la trayectoria recorrida por el manipulador virtual, se calculó el error cartesiano instantáneo:

$$
e(t)=\sqrt{(x_d-x_{\mathrm{TF}})^2+(y_d-y_{\mathrm{TF}})^2+(z_d-z_{\mathrm{TF}})^2}
$$

El desempeño general de cada trayectoria se cuantificó mediante el RMSE cartesiano:

$$
RMSE=\sqrt{\frac{1}{N}\sum_{k=1}^{N}e_k^2}
$$

| Figura | Puntos de referencia | Muestras TF | RMSE (mm) | Error máximo (mm) |
|---|---:|---:|---:|---:|
| Cuadrado | 321 | 210 | 0.660 | 1.274 |
| Triángulo equilátero | 241 | 169 | 0.595 | 1.101 |
| Círculo | 321 | 207 | 0.645 | 1.474 |

El número de muestras TF es diferente al número de puntos de referencia debido a la frecuencia efectiva de actualización de las transformaciones en ROS 2.

### Archivos de resultados

- [Resultados del cuadrado](Actividad_14/resultados_actividad14/cuadrado_20261212_172157_482036/)
- [Resultados del triángulo](Actividad_14/resultados_actividad14/triangulo_20261212_170545_483646/)
- [Resultados del círculo](Actividad_14/resultados_actividad14/circulo_20261212_172311_160954/)

### Evidencia del funcionamiento en RViz

<!-- Insertar capturas o videos del trazado de las figuras en RViz -->

### Análisis de resultados

Las tres figuras geométricas presentaron errores RMSE inferiores a 0.7 mm, evidenciando una correspondencia adecuada entre las trayectorias de referencia y las posiciones del efector final reportadas mediante TF.

El trazado triangular obtuvo el menor RMSE, mientras que el círculo presentó el mayor error cartesiano instantáneo.

La implementación permitió integrar la generación de trayectorias cartesianas con la resolución sucesiva de la cinemática inversa, obteniendo movimientos coordinados de las articulaciones.

Finalmente, se incorporó una etapa de retorno a HOME mediante interpolación quíntica, sin incluir dicho desplazamiento dentro del registro del contorno de la figura.

Los resultados corresponden al funcionamiento del manipulador virtual y no representan una medición experimental de la precisión del robot físico.

## Actividad 15. Coreografía del manipulador

Como actividad final se desarrolló una coreografía sincronizando los movimientos de sus cinco articulaciones con el ritmo de una pieza musical.

La implementación integra los conceptos de movimiento simultáneo, generación de trayectorias periódicas, restricciones articulares y cinemática directa estudiados durante el laboratorio.

### Parámetros de sincronización musical

Para la coreografía se seleccionó la canción Pedro, utilizando su estructura rítmica para definir diferentes patrones de movimiento articular.

| Parámetro | Valor |
|---|---:|
| Tempo musical | 151 BPM |
| Duración de un pulso | 0.397 s |
| Número de pulsos | 306 |
| Duración de la coreografía | 121.8 s |
| Frecuencia nominal de envío de comandos | 20 Hz |
| Articulaciones controladas | 5 |

La duración de cada pulso musical se calcula mediante:

$$
T_b=\frac{60}{BPM}
$$

El pulso musical correspondiente a un instante determinado se obtiene mediante:

$$
b(t)=\frac{t-t_0}{T_b}
$$

Donde $t_0$ corresponde al desfase inicial utilizado para sincronizar los movimientos con el audio.

### Generación de los movimientos articulares

Cada articulación realiza movimientos periódicos definidos mediante una función cosenoidal:

$$
q_i(b)=c_i+A_i\cos\left(2\pi\left(\frac{b-b_k}{P_i}+\varphi_i\right)\right)
$$

Donde:

- $c_i$: posición angular central.
- $A_i$: amplitud del movimiento.
- $P_i$: periodo expresado en pulsos musicales.
- $\varphi_i$: desfase de la articulación.
- $b_k$: pulso inicial de la sección musical.
- $b$: pulso musical actual.

La variación de estos parámetros permite generar diferentes patrones de movimiento, coordinando las articulaciones según la intensidad y estructura de la canción.

### Estructura de la coreografía

| Sección | Pulso inicial | Tiempo aproximado (s) |
|---|---:|---:|
| Introducción | 0 | 0.18 |
| Verso 1 | 40 | 16.07 |
| Estribillo 1 | 106 | 42.30 |
| Pausa | 137 | 54.62 |
| Continuación del estribillo | 138.4 | 55.17 |
| Verso 2 | 169.2 | 67.41 |
| Calma | 211 | 84.02 |
| Subida | 232 | 92.37 |
| Estribillo final | 238 | 94.75 |
| Fin | 306 | 121.77 |

Para evitar cambios abruptos entre las diferentes secciones, se implementó una función de transición suave:

$$
w(u)=3u^2-2u^3
$$

La combinación entre dos patrones consecutivos se realiza mediante:

$$
q=(1-w)q_{\mathrm{anterior}}+wq_{\mathrm{nuevo}}
$$

También se incorporaron transiciones graduales desde y hacia la posición HOME al inicio y al final de la coreografía.

### Validación de las trayectorias articulares

Antes de ejecutar la coreografía, el programa evalúa las referencias articulares generadas, verificando los intervalos de posición, las velocidades máximas de las referencias y la altura estimada del TCP.

Los resultados de la validación matemática fueron:

| Articulación | Posición mínima (°) | Posición máxima (°) | Velocidad máxima calculada (°/s) | Límite de velocidad configurado (°/s) |
|---|---:|---:|---:|---:|
| Base | -32 | 32 | 126.3 | 150 |
| Hombro | -5 | 20 | 94.3 | 150 |
| Codo | -6 | 22 | 110.0 | 150 |
| Muñeca | -18 | 18 | 141.4 | 150 |
| Pinza | -15 | 30 | 210.1 | 220 |

La referencia de la pinza se limita automáticamente a su intervalo articular permitido.

Adicionalmente, mediante el modelo de cinemática directa incorporado en el código se verificó una altura mínima estimada del efector final de 309 mm, superior al umbral de 150 mm configurado para esta rutina.

La validación matemática de las referencias no reemplaza la verificación física de posibles colisiones.

### Trayectorias articulares programadas

<p align="center">
  <img src="Actividad_15/coreografia.png" width="900">
</p>

La figura presenta las referencias angulares de las cinco articulaciones durante la coreografía. Las líneas verticales indican las transiciones entre las diferentes secciones musicales.

### Implementación mediante ROS 2

El programa se encarga de reproducir el audio y publicar las posiciones articulares correspondientes al instante musical actual.

Para ello, se utilizaron las siguientes interfaces de comunicación:

| Interfaz | Función |
|---|---|
| `/pincher/command` | Envío de referencias articulares |
| `/pincher/profile_velocity` | Configuración del parámetro de velocidad |
| `/pincher/torque_enable` | Habilitación del torque |

### Diagrama de flujo

```mermaid
flowchart TD
    A[Inicio] --> B[Generar referencias de la coreografía]
    B --> C[Validar referencias articulares]
    C --> D{¿Validación correcta?}
    D -- No --> E[Cancelar ejecución]
    D -- Sí --> F[Enviar posición HOME]
    F --> G[Iniciar reproducción musical]
    G --> H[Calcular pulso musical actual]
    H --> I[Generar posiciones articulares]
    I --> J[Enviar comandos mediante ROS 2]
    J --> K{¿Finalizó la coreografía?}
    K -- No --> H
    K -- Sí --> L[Retorno a HOME]
    L --> M[Fin]
```

### Código implementado

- [Código de la coreografía](Actividad_15/coreografia_pedro.py)

El programa dispone de un modo de validación matemática que permite generar las gráficas sin necesidad de establecer comunicación con el manipulador:

```bash
python3 Actividad_15/coreografia_pedro.py --probar
```

### Evidencia experimental

En el siguiente video se presenta la ejecución de la coreografía del manipulador físico, mediante movimientos articulares coordinados y sincronizados con la música.

- [Ver video de funcionamiento de la coreografía](https://drive.google.com/file/d/1hAZz-Waw5WBRj5BXb9lqKhkHp7jtGzi2/view?usp=sharing)

### Análisis de resultados

La rutina desarrollada permite coordinar las cinco articulaciones del manipulador a partir de una referencia temporal común, utilizando el ritmo musical como variable de sincronización.

La incorporación de movimientos periódicos con diferentes amplitudes y fases permite obtener una variedad de patrones articulares, mientras que las transiciones suaves reducen los cambios abruptos entre las secciones de la coreografía.

Con una duración aproximada de 122 segundos, la trayectoria programada supera la duración mínima de 45 segundos requerida.

La actividad integra los conocimientos adquiridos durante el laboratorio y demuestra la aplicación de ROS 2 para la programación de movimientos coordinados y sincronizados de un manipulador robótico.


