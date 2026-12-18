import numpy as np

# Limites articulares en grados
Q_MIN = np.array([-150, -75, -85, -80])
Q_MAX = np.array([150, 30, 60, 90])

NOMBRES = ["Base", "Hombro", "Codo", "Muneca"]

def validar(q):

    q = np.asarray(q, dtype=float)

    if q.shape != (4,) or not np.all(np.isfinite(q)):
        raise ValueError("Configuracion articular invalida")

    if np.any(q < Q_MIN) or np.any(q > Q_MAX):
        raise ValueError("Limites articulares excedidos")

def interpolacion_quintica(q0, qf, T, t):

    q0 = np.asarray(q0, dtype=float)
    qf = np.asarray(qf, dtype=float)

    validar(q0)
    validar(qf)

    if T <= 0:
        raise ValueError("El tiempo debe ser positivo")

    t = np.clip(t, 0, T)

    # Matriz obtenida en el desarrollo matematico
    A = np.array([
        [T**3,   T**4,    T**5],
        [3*T**2, 4*T**3,  5*T**4],
        [6*T,    12*T**2, 20*T**3]
    ])

    # Una columna por articulacion
    b = np.array([
        qf - q0,
        np.zeros(4),
        np.zeros(4)
    ])

    # Coeficientes de las cuatro articulaciones
    c3, c4, c5 = np.linalg.solve(A, b)

    # Posicion
    q = q0 + c3*t**3 + c4*t**4 + c5*t**5

    # Velocidad
    dq = 3*c3*t**2 + 4*c4*t**3 + 5*c5*t**4

    # Aceleracion
    ddq = 6*c3*t + 12*c4*t**2 + 20*c5*t**3

    return q, dq, ddq

def interpolacion_lineal(q0, qf, T, t):

    q0 = np.asarray(q0, dtype=float)
    qf = np.asarray(qf, dtype=float)

    validar(q0)
    validar(qf)

    if T <= 0:
        raise ValueError("El tiempo debe ser positivo")

    t = np.clip(t, 0, T)

    q = q0 + (qf - q0)*t/T
    dq = (qf - q0)/T
    ddq = np.zeros(4)

    return q, dq, ddq

if __name__ == "__main__":

    import matplotlib.pyplot as plt

    q0 = np.array([0, 0, 0, 0])
    qf = np.array([60, -30, 40, -20])

    T = 10
    dt = 0.05

    tiempo = np.linspace(0, T, int(T/dt) + 1)

    Q = []
    QL = []
    V = []
    ACC = []

    for t in tiempo:

        q, dq, ddq = interpolacion_quintica(
            q0, qf, T, t
        )

        ql, _, _ = interpolacion_lineal(
            q0, qf, T, t
        )

        Q.append(q)
        QL.append(ql)
        V.append(dq)
        ACC.append(ddq)

    Q = np.array(Q)
    QL = np.array(QL)
    V = np.array(V)
    ACC = np.array(ACC)

    fig, ax = plt.subplots(4, 1, figsize=(10, 10))

    for i in range(4):

        ax[i].plot(tiempo, Q[:, i],
                   label="Quintica")

        ax[i].plot(tiempo, QL[:, i], "--",
                   label="Lineal")

        ax[i].set_title(NOMBRES[i])
        ax[i].set_ylabel("Posicion [deg]")
        ax[i].grid()
        ax[i].legend()

    ax[3].set_xlabel("Tiempo [s]")
    plt.tight_layout()

    plt.figure()

    for i in range(4):
        plt.plot(tiempo, V[:, i], label=NOMBRES[i])

    plt.title("Velocidades articulares")
    plt.xlabel("Tiempo [s]")
    plt.ylabel("Velocidad [deg/s]")
    plt.grid()
    plt.legend()

    plt.figure()

    for i in range(4):
        plt.plot(tiempo, ACC[:, i], label=NOMBRES[i])

    plt.title("Aceleraciones articulares")
    plt.xlabel("Tiempo [s]")
    plt.ylabel("Aceleracion [deg/s²]")
    plt.grid()
    plt.legend()

    plt.show()

