import numpy as np
import matplotlib.pyplot as plt

from cinematica_rviz import (
    cinematica_directa,
    cinematica_inversa
)

from interpolacion import (
    interpolacion_quintica,
    validar
)

# ==========================================
# CONFIGURACION DE LA FIGURA
# ==========================================

CENTRO = np.array([150., 0., 274.])

LADO = 40.0
PHI = 45.0

T_LADO = 4.0
T_APROX = 5.0
DT = 0.05

Q_HOME = np.zeros(5)

NOMBRES = ["Base", "Hombro", "Codo", "Muneca"]


# ==========================================
# DEFINICION DEL CUADRADO
# ==========================================

def generar_cuadrado():

    x, y, z = CENTRO
    h = LADO / 2

    vertices = np.array([
        [x-h, y-h, z],
        [x+h, y-h, z],
        [x+h, y+h, z],
        [x-h, y+h, z],
        [x-h, y-h, z]
    ])

    return vertices


# ==========================================
# INTERPOLACION CARTESIANA QUINTICA
# ==========================================

def generar_trayectoria(vertices, q_inicial):

    tiempos = []
    puntos = []
    articulaciones = []

    q_anterior = list(q_inicial)

    n = int(np.ceil(T_LADO / DT))

    for i in range(len(vertices) - 1):

        PA = vertices[i]
        PB = vertices[i+1]

        tiempo = np.linspace(0, T_LADO, n+1)

        for j, t in enumerate(tiempo):

            # Evitar puntos duplicados entre lados
            if i > 0 and j == 0:
                continue

            # Factor de interpolacion quintica
            u = t / T_LADO

            s = 10*u**3 - 15*u**4 + 6*u**5

            # Posicion cartesiana deseada
            P = PA + s*(PB - PA)

            x, y, z = P

            # Cinematica inversa
            soluciones, mejor = cinematica_inversa(
                x, y, z, PHI, q_anterior
            )

            if mejor is None:
                raise ValueError(
                    f"Punto inalcanzable: {P}"
                )

            q = np.asarray(mejor["q"], dtype=float)

            validar(q[:4])

            # Verificar mediante cinematica directa
            pose = np.array(cinematica_directa(q.tolist()))

            error = np.linalg.norm(P - pose[:3])

            if error > 0.01:
                raise ValueError(
                    f"Error cinematico excesivo: {error} mm"
                )

            # Comprobar continuidad durante el trazado
            if articulaciones:

                salto = np.max(
                    np.abs(q[:4] - articulaciones[-1][:4])
                )

                if salto > 5.0:
                    raise ValueError(
                        f"Salto articular excesivo: {salto} grados"
                    )

            tiempos.append(i*T_LADO + t)
            puntos.append(P)
            articulaciones.append(q)

            q_anterior = q.tolist()

    return (
        np.array(tiempos),
        np.array(puntos),
        np.array(articulaciones)
    )


# ==========================================
# APROXIMACION ARTICULAR QUINTICA
# ==========================================

def generar_aproximacion(q0, qf):

    n = int(np.ceil(T_APROX / DT))

    tiempo = np.linspace(0, T_APROX, n+1)

    trayectoria = []

    for t in tiempo:

        q, dq, ddq = interpolacion_quintica(
            q0[:4], qf[:4], T_APROX, t
        )

        trayectoria.append(
            np.append(q, q0[4])
        )

    return tiempo, np.array(trayectoria)


# ==========================================
# PROGRAMA PRINCIPAL
# ==========================================

def main():

    vertices = generar_cuadrado()

    tiempo, P, Q = generar_trayectoria(
        vertices, Q_HOME
    )

    tiempo_aprox, Q_aprox = generar_aproximacion(
        Q_HOME, Q[0]
    )

    # Reconstruccion mediante cinematica directa

    P_FK = np.array([
        cinematica_directa(q.tolist())[:3]
        for q in Q
    ])

    error = np.linalg.norm(P - P_FK, axis=1)

    print("\nACTIVIDAD 14 - TRAZADO DE FIGURA")
    print("="*50)

    print("Figura: Cuadrado")
    print("Puntos calculados:", len(P))
    print("Tiempo de trazado:", tiempo[-1], "s")
    print("Tiempo de aproximacion:", T_APROX, "s")

    print("\nConfiguracion inicial del trazado:")
    print(Q[0])

    print("\nConfiguracion final del trazado:")
    print(Q[-1])

    print("\nError cinematico maximo:")
    print(np.max(error), "mm")

    print("\nLimites articulares durante el trazado:")

    for i in range(4):

        print(
            f"{NOMBRES[i]}: "
            f"{np.min(Q[:, i]):.2f} a "
            f"{np.max(Q[:, i]):.2f} grados"
        )

    # ======================================
    # GRAFICA 1: TRAYECTORIA CARTESIANA XY
    # ======================================

    plt.figure(figsize=(7, 7))

    plt.plot(
        vertices[:, 0],
        vertices[:, 1],
        "--",
        label="Figura deseada"
    )

    plt.plot(
        P_FK[:, 0],
        P_FK[:, 1],
        ".",
        markersize=3,
        label="Cinematica directa"
    )

    plt.xlabel("X [mm]")
    plt.ylabel("Y [mm]")
    plt.title("Trazado cartesiano del cuadrado")
    plt.axis("equal")
    plt.grid()
    plt.legend()
    plt.tight_layout()

    # ======================================
    # GRAFICA 2: POSICIONES ARTICULARES
    # ======================================

    plt.figure(figsize=(10, 6))

    for i in range(4):

        plt.plot(
            tiempo,
            Q[:, i],
            label=NOMBRES[i]
        )

    plt.xlabel("Tiempo [s]")
    plt.ylabel("Posicion articular [deg]")
    plt.title("Trayectorias articulares del cuadrado")
    plt.grid()
    plt.legend()
    plt.tight_layout()

    # ======================================
    # GRAFICA 3: TRAYECTORIA CARTESIANA 3D
    # ======================================

    fig = plt.figure(figsize=(8, 7))

    ax = fig.add_subplot(111, projection="3d")

    ax.plot(
        P_FK[:, 0],
        P_FK[:, 1],
        P_FK[:, 2],
        label="Trazado"
    )

    ax.set_xlabel("X [mm]")
    ax.set_ylabel("Y [mm]")
    ax.set_zlabel("Z [mm]")

    ax.set_title("Trayectoria cartesiana 3D")

    ax.set_box_aspect([1, 1, 1])

    ax.legend()

    plt.show()


if __name__ == "__main__":
    main()
