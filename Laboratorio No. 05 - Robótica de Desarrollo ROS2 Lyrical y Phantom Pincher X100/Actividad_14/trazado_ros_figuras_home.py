"""Actividad 14: figuras virtuales del Pincher, con traza TF y registro.
Solo para el controlador local en modo use_hardware=False.
"""
import csv
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.time import Time
from rclpy.qos import QoSProfile, DurabilityPolicy, qos_profile_sensor_data
from rcl_interfaces.srv import GetParameters
from rcl_interfaces.msg import ParameterType
from sensor_msgs.msg import JointState
from geometry_msgs.msg import Point
from visualization_msgs.msg import Marker, MarkerArray
from tf2_ros import Buffer, TransformListener, TransformException

from trazado_figura import (
    generar_cuadrado, generar_trayectoria, generar_aproximacion,
    DT, CENTRO, LADO, PHI, T_LADO
)
from cinematica_rviz import cinematica_inversa, cinematica_directa
from interpolacion import validar, interpolacion_quintica

BASE = 'phantomx_pincher_arm_base_link'
TCP = 'phantomx_pincher_end_effector'
ART = ['waist', 'shoulder', 'elbow', 'wrist', 'gripper']
TOPICO = '/actividad14/trazado'
Q_HOME_ARM = np.zeros(4)  # grados; la pinza conserva su posicion
T_HOME = 5.0
TOL_HOME = 1.0


def seleccionar_figura():
    print('\nACTIVIDAD 14 - TRAZADO DE FIGURAS')
    print('1. Cuadrado\n2. Triangulo equilatero\n3. Circulo\n4. Salir')
    opciones = {'1': 'cuadrado', '2': 'triangulo', '3': 'circulo', '4': None}
    while True:
        opcion = input('Seleccione una figura: ').strip()
        if opcion in opciones:
            return opciones[opcion]
        print('Opcion invalida.')


def puntos_circulo(u):
    # Comenzar por el punto izquierdo; cerrar una vuelta completa.
    theta = np.pi + 2*np.pi*np.asarray(u)
    r = LADO/2.0
    return np.column_stack((CENTRO[0]+r*np.cos(theta),
                            CENTRO[1]+r*np.sin(theta),
                            np.full_like(theta, CENTRO[2], dtype=float)))


def contorno(figura):
    if figura == 'cuadrado':
        return generar_cuadrado()
    if figura == 'triangulo':
        # Centroide en CENTRO; cabe en el rango radial validado.
        # Se usa lado 0.85*LADO para mantener los vertices dentro del cuadrado.
        lado = 0.85*LADO
        h = np.sqrt(3)*lado/2
        x, y, z = CENTRO
        return np.array([[x-h/3, y-lado/2, z],
                         [x+2*h/3, y, z],
                         [x-h/3, y+lado/2, z],
                         [x-h/3, y-lado/2, z]])
    if figura == 'circulo':
        return puntos_circulo(np.linspace(0., 1., 161))
    raise ValueError('Figura desconocida.')


def trayectoria_figura(figura, vertices, q0):
    if figura != 'circulo':
        return generar_trayectoria(vertices, q0)
    # Una sola interpolacion temporal para la vuelta completa: no se detiene
    # en cada punto de la discretizacion del circulo.
    T = 4*T_LADO
    t = np.linspace(0., T, int(np.ceil(T/DT))+1)
    u = t/T
    s = 10*u**3 - 15*u**4 + 6*u**5
    P = puntos_circulo(s)
    Q = []
    anterior = np.asarray(q0, dtype=float).tolist()
    for p in P:
        _, mejor = cinematica_inversa(*p, PHI, anterior)
        if mejor is None:
            raise ValueError(f'Punto inalcanzable: {p}')
        q = np.asarray(mejor['q'], dtype=float)
        if q.shape != (5,) or not np.all(np.isfinite(q)):
            raise ValueError('Solucion articular invalida.')
        validar(q[:4])
        pose = np.asarray(cinematica_directa(q.tolist()), dtype=float)
        if np.linalg.norm(p-pose[:3]) > 0.01:
            raise ValueError('Error cinematico excesivo.')
        if Q and np.max(np.abs(q[:4]-Q[-1][:4])) > 5.0:
            raise ValueError('Salto articular excesivo.')
        Q.append(q)
        anterior = q.tolist()
    return t, P, np.asarray(Q)


def punto(p):
    return Point(x=float(p[0]), y=float(p[1]), z=float(p[2]))


class Trazado(Node):
    def __init__(self):
        super().__init__('trazado_actividad14')
        self.pub = self.create_publisher(JointState, '/pincher/command', 1)
        self.sub = self.create_subscription(JointState, '/pincher/joint_states_raw', self.estado, qos_profile_sensor_data)
        self.markers = self.create_publisher(MarkerArray, TOPICO, QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL))
        self.cli = self.create_client(GetParameters, '/pincher_controller/get_parameters')
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.q = None
        self.ultima = 0.0
        self.vertices = None
        self.figura = None
        self.recorrido = []
        self.actual = None
        self.filas = []
        self.ultimo_tf = None
        self.inicio_ros = None

    def estado(self, msg):
        d = dict(zip(msg.name, msg.position))
        if all(a in d for a in ART):
            q = np.rad2deg([d[a] for a in ART])
            if np.all(np.isfinite(q)):
                self.q = q
                self.ultima = time.monotonic()

    def virtual(self):
        if not self.cli.wait_for_service(timeout_sec=3.0):
            raise RuntimeError('No se encontro el servicio de parametros del controlador.')
        req = GetParameters.Request(names=['use_hardware'])
        futuro = self.cli.call_async(req)
        rclpy.spin_until_future_complete(self, futuro, timeout_sec=3.0)
        res = futuro.result() if futuro.done() else None
        if (not res or len(res.values) != 1 or
                res.values[0].type != ParameterType.PARAMETER_BOOL or res.values[0].bool_value):
            raise RuntimeError('No se pudo confirmar use_hardware=False. No se permite mover.')

    def tf(self):
        try:
            tr = self.buffer.lookup_transform(BASE, TCP, Time())
        except TransformException:
            return None
        stamp = tr.header.stamp.sec * 10**9 + tr.header.stamp.nanosec
        edad = (self.get_clock().now().nanoseconds - stamp) / 1e9
        if not -0.2 <= edad <= 1.0:
            return None
        p = tr.transform.translation
        return np.array([p.x, p.y, p.z]), stamp

    def esperar(self, segundos):
        fin = time.monotonic() + segundos
        while rclpy.ok() and time.monotonic() < fin:
            rclpy.spin_once(self, timeout_sec=min(0.01, max(0., fin-time.monotonic())))

    def comprobar(self):
        if self.pub.get_subscription_count() != 1:
            raise RuntimeError('Se requiere un unico suscriptor de comandos.')
        if self.count_publishers('/pincher/command') != 1:
            raise RuntimeError('Hay otro publicador de comandos. Cierra los sliders.')
        if self.count_publishers('/pincher/joint_states_raw') != 1:
            raise RuntimeError('Se requiere un unico publicador de estados del controlador.')
        if self.q is None or time.monotonic() - self.ultima > 1.0 or self.tf() is None:
            raise RuntimeError('No hay estados articulares o TF recientes.')

    def enviar(self, q):
        self.comprobar()
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = ART
        msg.position = np.deg2rad(q).tolist()
        self.pub.publish(msg)

    def marcador(self, i, tipo, rgb, ancho):
        m = Marker()
        m.header.frame_id = BASE
        # Sello cero: la base es fija, usar la transformacion disponible.
        m.ns = 'actividad14'
        m.id = i
        m.type = tipo
        m.action = Marker.ADD
        m.pose.orientation.w = 1.0
        m.scale.x = m.scale.y = m.scale.z = ancho
        m.color.r, m.color.g, m.color.b = rgb
        m.color.a = 1.0
        return m

    def mostrar(self):
        a = self.marcador(0, Marker.LINE_STRIP, (0.7, 0.7, 0.7), 0.0015)
        a.points = [punto(p/1000.) for p in self.vertices]
        b = self.marcador(1, Marker.LINE_STRIP, (0.1, 1., 0.2), 0.0025)
        b.points = [punto(p) for p in self.recorrido]
        if len(b.points) < 2:
            b.action = Marker.DELETE
        c = self.marcador(2, Marker.SPHERE, (1., 0.1, 0.1), 0.008)
        if self.actual is None:
            c.action = Marker.DELETE
        else:
            c.pose.position = punto(self.actual)
        self.markers.publish(MarkerArray(markers=[a,b,c]))

    def capturar(self, tiempos=None, P=None):
        dato = self.tf()
        if dato is None:
            return
        self.actual, stamp = dato
        if tiempos is not None and stamp != self.ultimo_tf and stamp >= self.inicio_ros:
            t = (stamp-self.inicio_ros)/1e9
            ref = np.array([np.interp(t, tiempos, P[:,i]) for i in range(3)])
            med = self.actual * 1000.
            self.recorrido.append(self.actual.copy())
            self.filas.append([t, *ref, *med, float(np.linalg.norm(ref-med))])
            self.ultimo_tf = stamp
        self.mostrar()

    def ejecutar(self, tiempos, Q, P=None):
        inicio = time.monotonic()
        if P is not None:
            self.inicio_ros = self.get_clock().now().nanoseconds
        for t, q in zip(tiempos, Q):
            self.esperar(max(0., inicio+float(t)-time.monotonic()))
            if not rclpy.ok():
                raise KeyboardInterrupt
            # No enviar una rafaga de comandos si el ejecutor se atrasa.
            if time.monotonic()-inicio-float(t) > 0.5:
                raise RuntimeError('Retraso excesivo en el envio de referencias.')
            self.enviar(q)
            self.capturar(tiempos if P is not None else None, P)

    def estabilizar(self, q, objetivo, tiempo_max=5.0):
        fin = time.monotonic()+tiempo_max
        while rclpy.ok() and time.monotonic() < fin:
            self.esperar(0.1)
            self.comprobar()
            self.capturar()
            if np.max(np.abs(self.q-q)) <= 1.0 and np.linalg.norm(self.actual*1000.-objetivo) <= 5.0:
                return
        raise RuntimeError('El modelo no coincide con el primer vertice (tolerancia TF 5 mm).')

    def regresar_home(self):
        # Solo despues de completar el dibujo; no registrar este recorrido.
        self.virtual()
        self.esperar(0.2)
        self.comprobar()
        q0 = self.q.copy()
        q_home = np.append(Q_HOME_ARM, q0[4])
        validar(q0[:4])
        validar(q_home[:4])
        n = int(np.ceil(T_HOME / DT))
        tiempos = np.linspace(0., T_HOME, n+1)
        Q = []
        for t in tiempos:
            q, _, _ = interpolacion_quintica(q0[:4], q_home[:4], T_HOME, t)
            Q.append(np.append(q, q_home[4]))
        print(f'Regresando a Home mediante interpolacion quintica ({T_HOME:.1f} s)...', flush=True)
        self.ejecutar(tiempos, np.asarray(Q))  # Sin P: no agrega puntos a la figura.
        fin = time.monotonic() + 5.0
        ultima = self.ultima
        consecutivas = 0
        while rclpy.ok() and time.monotonic() < fin:
            self.esperar(0.1)
            self.comprobar()
            self.capturar()  # Actualiza el punto rojo, no la linea verde.
            if self.ultima == ultima:
                continue
            ultima = self.ultima
            if np.max(np.abs(self.q - q_home)) <= TOL_HOME:
                consecutivas += 1
                if consecutivas >= 3:
                    print('Home alcanzado [deg]:', np.round(self.q, 3), flush=True)
                    return
            else:
                consecutivas = 0
        raise RuntimeError('No se confirmo Home dentro de la tolerancia de 1 grado.')

    def guardar(self, P):
        carpeta = Path(__file__).resolve().parent / 'resultados_actividad14' / (self.figura + '_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
        carpeta.mkdir(parents=True, exist_ok=False)
        np.savetxt(carpeta/'referencia.csv', P, delimiter=',', header='x_mm,y_mm,z_mm', comments='')
        with (carpeta/'trazado_tf.csv').open('w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['t_s','x_ref_mm','y_ref_mm','z_ref_mm','x_tf_mm','y_tf_mm','z_tf_mm','error_mm'])
            w.writerows(self.filas)
        print('Resultados:', carpeta, flush=True)
        if not self.filas:
            return
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        a = np.array(self.filas)
        fig, ax = plt.subplots(figsize=(7,7))
        ax.plot(P[:,0],P[:,1],'--',label='Referencia')
        ax.plot(a[:,4],a[:,5],label='Recorrido TF')
        ax.set(xlabel='X [mm]',ylabel='Y [mm]',title=f'Trazado virtual XY - {self.figura}')
        ax.set_aspect('equal'); ax.grid(); ax.legend(); fig.tight_layout()
        fig.savefig(carpeta/'comparacion_xy.png',dpi=200); plt.close(fig)
        fig, ax = plt.subplots(figsize=(8,4))
        ax.plot(a[:,0],a[:,7]); ax.set(xlabel='Tiempo [s]',ylabel='Error [mm]',title='Error cartesiano virtual')
        ax.grid(); fig.tight_layout(); fig.savefig(carpeta/'error_cartesiano.png',dpi=200); plt.close(fig)
        print(f'Muestras TF: {len(a)} | RMSE cartesiano: {np.sqrt(np.mean(a[:,7]**2)):.3f} mm')


def main():
    rclpy.init()
    n = Trazado()
    P = None
    guardado = False
    try:
        n.virtual()
        n.esperar(2.0)
        n.comprobar()
        n.figura = seleccionar_figura()
        if n.figura is None:
            return
        n.vertices = contorno(n.figura)
        n.capturar()
        print('Controlador virtual confirmado. Agrega MarkerArray en RViz:', TOPICO)
        print('Robot fisico desconectado y sin sliders activos.')
        if input('Iniciar trazado virtual? [s/n]: ').strip().lower() != 's':
            return
        n.virtual()
        n.esperar(0.5)
        n.comprobar()
        q0 = n.q.copy()
        t, P, Q = trayectoria_figura(n.figura, n.vertices, q0)
        print(f'Figura: {n.figura} | Puntos: {len(P)} | Duracion: {t[-1]:.1f} s')
        ta, Qa = generar_aproximacion(q0, Q[0])
        print('Aproximacion al primer vertice...')
        n.ejecutar(ta, Qa)
        n.estabilizar(Q[0], P[0])
        print(f'Dibujando {n.figura}...')
        n.ejecutar(t, Q, P)
        # Capturar el asentamiento final sin extender la referencia.
        fin = time.monotonic()+1.5
        while rclpy.ok() and time.monotonic()<fin:
            n.esperar(DT)
            n.capturar(t, P)
        n.guardar(P)
        guardado = True
        print('Figura terminada y resultados guardados.', flush=True)
        n.regresar_home()
        print('Rutina finalizada en Home. Ctrl+C para cerrar el nodo.')
        while rclpy.ok():
            n.esperar(0.2)
            n.capturar()
    except KeyboardInterrupt:
        print('Ejecucion interrumpida.')
    except Exception as e:
        n.get_logger().error(str(e))
    finally:
        if P is not None and n.filas and not guardado:
            try:
                n.guardar(P)
            except Exception as e:
                print('No se pudo guardar el registro parcial:', e)
        n.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
