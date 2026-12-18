"""Actividad 9: ensayos de interpolacion y registro articular del Pincher."""
import argparse
import time
from pathlib import Path

import numpy as np
from interpolacion import interpolacion_quintica, interpolacion_lineal, validar

# Configuracion del primer ensayo (grados y segundos).
Q_FINAL = np.array([50., -25., 25., -40.])
T = 3.0
DT = 0.05
ESPERA_FINAL = 2.0
TOL_INICIAL = 1.0
MAX_DESPLAZAMIENTO = 55.0

ARTICULACIONES = ['waist', 'shoulder', 'elbow', 'wrist', 'gripper']
NOMBRES = ['Base', 'Hombro', 'Codo', 'Muñeca']
CARPETA = Path(__file__).resolve().parent / 'resultados_actividad9'
METODOS = {'quintica': interpolacion_quintica, 'lineal': interpolacion_lineal}
CABECERA = ','.join(['t_s'] + [f'q{i}_ref_deg' for i in range(1, 5)] +
                    [f'q{i}_real_deg' for i in range(1, 5)] +
                    ['pinza_real_deg', 'T_s', 'dt_s'])


def archivo(modo):
    return CARPETA / f'ensayo_{modo}.csv'


def cargar(modo):
    if not archivo(modo).is_file():
        raise RuntimeError(f'Primero debes obtener {archivo(modo).name}')
    datos = np.loadtxt(archivo(modo), delimiter=',', skiprows=1, ndmin=2)
    if datos.shape[0] < 2 or datos.shape[1] != 12 or not np.isfinite(datos).all():
        raise RuntimeError(f'Archivo de datos invalido: {archivo(modo)}')
    return datos


def graficar():
    import matplotlib.pyplot as plt

    a, b = cargar('quintica'), cargar('lineal')
    if (np.max(np.abs(a[0, 1:5] - b[0, 1:5])) > TOL_INICIAL or
            not np.allclose(a[-1, 1:5], b[-1, 1:5], atol=1e-4) or
            not np.allclose(a[0, 10:12], b[0, 10:12]) or
            abs(a[0, 9] - b[0, 9]) > TOL_INICIAL):
        raise RuntimeError('Los ensayos no tienen condiciones comparables.')

    fig, axs = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
    fig_e, axs_e = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
    print('\nRMSE durante el movimiento [grados]')
    print(f'{"Articulacion":<15}{"Quintica":>12}{"Lineal":>12}')
    metricas = []
    for i, nombre in enumerate(NOMBRES):
        ax, ae = axs.flat[i], axs_e.flat[i]
        rms = []
        for d, metodo, color in [(a, 'Quintica', 'tab:blue'),
                                  (b, 'Lineal', 'tab:orange')]:
            t, ref, real = d[:, 0], d[:, 1+i], d[:, 5+i]
            error = ref - real
            ax.plot(t, ref, '--', color=color, label=f'{metodo}: referencia')
            ax.plot(t, real, '-', color=color, label=f'{metodo}: real')
            ae.plot(t, error, color=color, label=metodo)
            mascara = t <= d[0, 10]
            rms.append(float(np.sqrt(np.mean(error[mascara]**2))))
        for eje in (ax, ae):
            eje.axvline(a[0, 10], color='0.5', linestyle=':', label='Fin referencia')
            eje.set_title(nombre)
            eje.set_xlabel('Tiempo [s]')
            eje.grid(alpha=0.3)
            eje.legend(fontsize=8)
        ax.set_ylabel('Posicion [deg]')
        ae.set_ylabel('Error [deg]')
        ae.axhline(0, color='0.5', linewidth=0.7)
        print(f'{nombre:<15}{rms[0]:>12.3f}{rms[1]:>12.3f}')
        metricas.append(rms)

    fig.suptitle('Comparacion de posiciones articulares')
    fig_e.suptitle('Error de seguimiento articular')
    fig.tight_layout()
    fig_e.tight_layout()
    fig.savefig(CARPETA / 'comparacion_posiciones.png', dpi=200)
    fig_e.savefig(CARPETA / 'comparacion_errores.png', dpi=200)
    with (CARPETA / 'rmse.csv').open('w', encoding='utf-8') as f:
        f.write('articulacion,rmse_quintica_deg,rmse_lineal_deg\n')
        for nombre, valores in zip(NOMBRES, metricas):
            f.write(f'{nombre},{valores[0]:.6f},{valores[1]:.6f}\n')
    print(f'\nResultados: {CARPETA}')
    plt.show()


def ejecutar(modo):
    import rclpy
    from rclpy.node import Node
    from rclpy.qos import qos_profile_sensor_data
    from sensor_msgs.msg import JointState

    previo = cargar('quintica') if modo in ('lineal', 'regreso') else None
    objetivo = (Q_FINAL.copy() if previo is None else
                previo[0, 1:5].copy() if modo == 'regreso' else
                previo[-1, 1:5].copy())
    duracion = T if previo is None else float(previo[0, 10])
    periodo = DT if previo is None else float(previo[0, 11])
    metodo = 'lineal' if modo == 'lineal' else 'quintica'
    calcular = METODOS[metodo]
    validar(objetivo)
    if not np.isfinite([duracion, periodo]).all() or not 0 < periodo <= duracion:
        raise ValueError('Duracion o periodo invalidos')

    class Interpolador(Node):
        def __init__(self):
            super().__init__('interpolador_pincher')
            self.pub = self.create_publisher(JointState, '/pincher/command', 1)
            self.sub = self.create_subscription(
                JointState, '/pincher/joint_states_raw', self.leer,
                qos_profile_sensor_data)
            self.actual = None
            self.ultima_lectura = None
            self.activo = False
            self.terminado = False
            self.exito = False
            self.filas = []
            self.fin_envio = None

        def leer(self, msg):
            p = dict(zip(msg.name, msg.position))
            if not all(a in p for a in ARTICULACIONES):
                return
            q = np.rad2deg([p[a] for a in ARTICULACIONES])
            if not np.isfinite(q).all():
                return
            ahora = time.monotonic()
            self.actual = q
            self.ultima_lectura = ahora
            if self.activo:
                t = ahora - self.inicio
                ref, _, _ = calcular(self.q0, objetivo, duracion, min(t, duracion))
                self.filas.append([t, *ref, *q[:4], q[4], duracion, periodo])

        def publicar(self, ref):
            msg = JointState()
            msg.header.stamp = self.get_clock().now().to_msg()
            msg.name = ARTICULACIONES
            msg.position = np.deg2rad(np.append(ref, self.pinza)).tolist()
            self.pub.publish(msg)

        def iniciar(self):
            if self.pub.get_subscription_count() == 0:
                raise RuntimeError('No hay controlador conectado')
            if self.count_publishers('/pincher/command') > 1:
                raise RuntimeError('Hay otro publicador de comandos; cierra los sliders')
            self.q0 = self.actual[:4].copy()
            self.pinza = float(self.actual[4])
            validar(self.q0)
            if not -60 <= self.pinza <= 30:
                raise RuntimeError('Pinza fuera de rango')
            if np.any(np.abs(objetivo - self.q0) > MAX_DESPLAZAMIENTO):
                raise RuntimeError('Desplazamiento superior a 25 grados; revisa la postura')
            if modo == 'lineal':
                if np.max(np.abs(self.q0 - previo[0, 1:5])) > TOL_INICIAL:
                    raise RuntimeError('Primero ejecuta regreso y comprueba la posicion inicial')
                if abs(self.pinza - previo[0, 9]) > TOL_INICIAL:
                    raise RuntimeError('La pinza no coincide con el primer ensayo')
            if modo != 'regreso' and np.max(np.abs(objetivo - self.q0)) < 2.0:
                raise RuntimeError('El robot ya esta cerca del objetivo; cambia la postura inicial')
            self.filas.append([0., *self.q0, *self.q0, self.pinza, duracion, periodo])
            self.inicio = time.monotonic()
            self.activo = True
            self.publicar(self.q0)
            self.timer = self.create_timer(periodo, self.tick)

        def tick(self):
            ahora = time.monotonic()
            if ahora - self.ultima_lectura > 1.0 or self.pub.get_subscription_count() == 0:
                self.get_logger().error('Comunicacion perdida; envio interrumpido')
                self.finalizar(False)
                return
            t = ahora - self.inicio
            if self.fin_envio is None:
                if t >= duracion:
                    self.publicar(objetivo)
                    self.fin_envio = ahora
                else:
                    ref, _, _ = calcular(self.q0, objetivo, duracion, t)
                    self.publicar(ref)
            elif ahora - self.fin_envio >= ESPERA_FINAL:
                self.finalizar(True)

        def finalizar(self, exito):
            self.timer.cancel()
            self.activo = False
            self.exito = exito
            self.terminado = True

    def esperar_estado(nodo):
        nodo.actual = None
        inicio = time.monotonic()
        while rclpy.ok() and time.monotonic() - inicio < 5.0:
            rclpy.spin_once(nodo, timeout_sec=0.1)
            if (nodo.actual is not None and time.monotonic() - inicio >= 0.4 and
                    time.monotonic() - nodo.ultima_lectura < 0.3):
                return nodo.actual.copy()
        raise RuntimeError('No hay realimentacion reciente del robot')

    rclpy.init()
    nodo = Interpolador()
    try:
        inicial = esperar_estado(nodo)
        print(f'Modo: {modo} | Metodo: {metodo} | Duracion: {duracion} s')
        print('Posicion actual [deg]:', np.round(inicial, 2))
        print('Objetivo [deg]:', objetivo)
        if modo != 'regreso' and archivo(modo).exists():
            print(f'AVISO: un ensayo completado reemplazara {archivo(modo).name}')
        if input('Trayectoria despejada e iniciar movimiento? [s/n]: ').strip().lower() != 's':
            return
        actualizada = esperar_estado(nodo)
        if np.max(np.abs(actualizada - inicial)) > TOL_INICIAL:
            raise RuntimeError('La postura cambio durante la confirmacion; vuelve a ejecutar')
        nodo.iniciar()
        while rclpy.ok() and not nodo.terminado:
            rclpy.spin_once(nodo, timeout_sec=0.1)
        if nodo.exito:
            print('Referencia completada. Posicion final medida:', np.round(nodo.actual[:4], 2))
            print('Error final [deg]:', np.round(objetivo - nodo.actual[:4], 2))
            if modo != 'regreso':
                CARPETA.mkdir(exist_ok=True)
                np.savetxt(archivo(modo), nodo.filas, delimiter=',', header=CABECERA,
                           comments='', fmt='%.8f')
                print(f'Datos guardados: {archivo(modo)} ({len(nodo.filas)} filas)')
            else:
                print('Verifica que el error de regreso sea menor o igual a 1 grado por articulacion.')
        else:
            print('Ensayo incompleto: no se guardaron datos como ensayo valido.')
    except KeyboardInterrupt:
        print('Envio interrumpido por el usuario; no equivale a parada de emergencia.')
    finally:
        nodo.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('modo', choices=['quintica', 'regreso', 'lineal', 'graficar'])
    args = parser.parse_args()
    try:
        if args.modo == 'graficar':
            graficar()
        else:
            ejecutar(args.modo)
    except (RuntimeError, ValueError, OSError) as error:
        parser.exit(1, f'Error: {error}\n')


if __name__ == '__main__':
    main()
