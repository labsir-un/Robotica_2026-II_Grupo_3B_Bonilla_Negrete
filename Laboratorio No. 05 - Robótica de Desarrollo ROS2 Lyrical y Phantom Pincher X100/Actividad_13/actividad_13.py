#!/usr/bin/env python3

# ============================================================
# LABORATORIO DE ROBOTICA
# ACTIVIDAD 13 - TEACH AND REPEAT
# Control interno de posicion y velocidad DYNAMIXEL
# ============================================================

import csv
import math
import os
import select
import sys
import termios
import tty
import time

from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

import yaml
import rclpy

from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import String
from rcl_interfaces.srv import GetParameters


# ============================================================
# 1. CONFIGURACION GENERAL
# ============================================================

NAMES = [
    'waist',
    'shoulder',
    'elbow',
    'wrist',
    'gripper'
]

LABELS = [
    'Base',
    'Hombro',
    'Codo',
    'Muneca',
    'Pinza'
]

LIMITS = [
    (-150, 150),
    (-75, 30),
    (-85, 65),
    (-80, 90),
    (-60, 30)
]

ROOT = Path(__file__).resolve().parent

YAML_FILE = ROOT / 'poses_actividad_13.yaml'

CSV_FILE = ROOT / 'resultados_actividad_13_v2.csv'

# Parametros generales

DEFAULT_TIME = 5.0

MIN_TIME = 3.0

TOL = 2.0

MAX_HW_SPEED = 12.0

MAX_SIM_SPEED = 35.0

TIMEOUT_STATE = 1.0

EXTRA_WAIT = 5.0

MAX_DIVERGENCE = 5.0

STALL_TIME = 3.0

# Margen para cuantizacion y pequenas variaciones.

SPEED_MARGIN = 0.95


# ============================================================
# 2. FUNCIONES AUXILIARES
# ============================================================

def validate(q):

    if not isinstance(q, (list, tuple)) or len(q) != 5:

        raise ValueError(
            'Se requieren cinco posiciones articulares.'
        )

    for name, value, limits in zip(
        LABELS, q, LIMITS
    ):

        lo, hi = limits

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            or not lo <= value <= hi
        ):

            raise ValueError(
                f'{name}: {value} fuera de [{lo}, {hi}].'
            )

    return list(q)


def delta(a, b):

    return max(
        abs(x - y)
        for x, y in zip(a, b)
    )


def display(q):

    for name, value in zip(LABELS, q):

        print(
            f'{name:10s}: {value:9.3f} grados'
        )


def valid_time(T):

    if not math.isfinite(T) or T < MIN_TIME:

        raise ValueError(
            f'Tiempo minimo: {MIN_TIME} segundos.'
        )

    return float(T)


# ============================================================
# 3. ARCHIVO YAML
# ============================================================

def load():

    if not YAML_FILE.exists():

        return {
            'robot': 'PhantomX_Pincher_X100',
            'units': 'degrees',
            'joint_names': NAMES.copy(),
            'transition_time': DEFAULT_TIME,
            'poses': []
        }

    data = yaml.safe_load(
        YAML_FILE.read_text(encoding='utf-8')
    )

    if (
        not isinstance(data, dict)
        or data.get('units') != 'degrees'
        or data.get('joint_names') != NAMES
        or not isinstance(data.get('poses'), list)
    ):

        raise ValueError(
            'Formato YAML incompatible.'
        )

    valid_time(
        float(data.get('transition_time', DEFAULT_TIME))
    )

    seen = set()

    for pose in data['poses']:

        if (
            not isinstance(pose.get('name'), str)
            or not pose['name'].strip()
            or pose['name'] in seen
        ):

            raise ValueError(
                'Nombre de pose invalido o duplicado.'
            )

        seen.add(pose['name'])

        validate(pose['positions'])

    return data


def save(data):

    temp = YAML_FILE.with_suffix('.yaml.tmp')

    temp.write_text(
        yaml.safe_dump(
            data,
            sort_keys=False,
            allow_unicode=True
        ),
        encoding='utf-8'
    )

    os.replace(temp, YAML_FILE)


# ============================================================
# 4. TECLADO NO BLOQUEANTE
# ============================================================

@contextmanager
def keyboard():

    if not sys.stdin.isatty():

        raise RuntimeError(
            'Ejecute desde una terminal interactiva.'
        )

    fd = sys.stdin.fileno()

    old = termios.tcgetattr(fd)

    try:

        tty.setcbreak(fd)

        yield

    finally:

        termios.tcsetattr(
            fd,
            termios.TCSADRAIN,
            old
        )


def stop_pressed():

    if select.select(
        [sys.stdin], [], [], 0
    )[0]:

        return (
            os.read(sys.stdin.fileno(), 1).lower()
            == b'q'
        )

    return False


class Stopped(Exception):

    pass


# ============================================================
# 5. NODO ROS 2
# ============================================================

class Teach(Node):

    def __init__(self):

        super().__init__('actividad_13')

        self.pub = self.create_publisher(
            JointState,
            '/pincher/teach_command',
            10
        )

        self.sub = self.create_subscription(
            JointState,
            '/pincher/joint_states_raw',
            self.state_callback,
            1
        )

        self.ack_sub = self.create_subscription(
            String,
            '/pincher/teach_ack',
            self.ack_callback,
            10
        )

        self.param_client = self.create_client(
            GetParameters,
            '/pincher_controller/get_parameters'
        )

        self.q = None

        self.seq = 0

        self.acks = {}

        self.last_stamp = None

        self.hardware = None

        self.get_logger().info(
            'Actividad 13 iniciada.'
        )


    # ========================================================
    # DETECTAR MODO DE FUNCIONAMIENTO
    # ========================================================

    def detect_mode(self):

        if not self.param_client.wait_for_service(
            timeout_sec=3.0
        ):

            raise RuntimeError(
                'No se encuentra el controlador.'
            )

        request = GetParameters.Request()

        request.names = ['use_hardware']

        future = self.param_client.call_async(request)

        rclpy.spin_until_future_complete(
            self,
            future,
            timeout_sec=3.0
        )

        if (
            not future.done()
            or future.result() is None
            or len(future.result().values) != 1
            or future.result().values[0].type != 1
        ):

            raise RuntimeError(
                'No se pudo verificar el modo del controlador.'
            )

        self.hardware = (
            future.result().values[0].bool_value
        )

        print(
            '\nMODO:',
            'HARDWARE REAL'
            if self.hardware
            else 'SIMULACION'
        )


    # ========================================================
    # RECEPCION DE ESTADOS
    # ========================================================

    def state_callback(self, msg):

        positions = dict(
            zip(msg.name, msg.position)
        )

        if not all(
            name in positions
            and math.isfinite(positions[name])
            for name in NAMES
        ):

            return

        stamp = (
            msg.header.stamp.sec,
            msg.header.stamp.nanosec
        )

        if stamp == self.last_stamp:

            return

        self.last_stamp = stamp

        self.q = [
            math.degrees(positions[name])
            for name in NAMES
        ]

        self.seq += 1


    def ack_callback(self, msg):

        parts = msg.data.split('|', 2)

        if len(parts) == 3:

            token, ok, text = parts

            self.acks[token] = (
                ok == '1',
                text
            )


    def read(self, timeout=TIMEOUT_STATE, interrupt=False):

        old = self.seq

        end = time.monotonic() + timeout

        while rclpy.ok() and time.monotonic() < end:

            if interrupt and stop_pressed():

                raise Stopped()

            rclpy.spin_once(
                self,
                timeout_sec=0.02
            )

            if self.seq != old:

                return validate(
                    self.q.copy()
                )

        raise RuntimeError(
            'No hay retroalimentacion articular valida.'
        )


    # ========================================================
    # ENVIO DE POSICION Y VELOCIDAD
    # ========================================================

    def send(self, q, speeds):

        validate(q)

        if self.pub.get_subscription_count() != 1:

            raise RuntimeError(
                'Debe existir exactamente un controlador Teach.'
            )

        msg = JointState()

        msg.header.stamp = (
            self.get_clock().now().to_msg()
        )

        token = (
            f'{msg.header.stamp.sec}:'
            f'{msg.header.stamp.nanosec}'
        )

        msg.name = NAMES.copy()

        msg.position = list(
            map(math.radians, q)
        )

        msg.velocity = list(
            map(math.radians, speeds)
        )

        self.acks.clear()

        self.pub.publish(msg)

        end = time.monotonic() + 2.0

        while rclpy.ok() and time.monotonic() < end:

            rclpy.spin_once(
                self,
                timeout_sec=0.02
            )

            if token in self.acks:

                ok, text = self.acks.pop(token)

                if not ok:

                    raise RuntimeError(text)

                return

        raise RuntimeError(
            'El controlador no confirmo el comando.'
        )


    # ========================================================
    # SOLICITAR RETENCION
    # ========================================================

    def hold(self):

        try:

            q = self.read(timeout=0.5)

            speeds = [5.0] * 5

            self.send(q, speeds)

            print(
                '\nSolicitada retencion de la posicion actual.'
            )

        except Exception as error:

            print(
                f'\nNo se pudo solicitar retencion: {error}'
            )

            print(
                'Compruebe fisicamente el robot.'
            )


    # ========================================================
    # PLANIFICACION DE VELOCIDADES
    # ========================================================

    def plan(self, start, goal, requested_time):

        validate(start)

        validate(goal)

        vmax = (

            MAX_HW_SPEED

            if self.hardware

            else MAX_SIM_SPEED
        )

        distances = [

            abs(b - a)

            for a, b in zip(start, goal)
        ]

        # Si la transicion requiere una velocidad superior
        # a la permitida, aumentar automaticamente el tiempo.

        minimum_time = (
            max(distances) / (vmax * SPEED_MARGIN)
        )

        T = max(
            requested_time,
            minimum_time
        )

        speeds = [
            distance / T
            for distance in distances
        ]

        return T, speeds


    # ========================================================
    # EJECUTAR MOVIMIENTO
    # ========================================================

    def move(self, goal, requested_time):

        goal = validate(goal)

        start = self.read(
            interrupt=True
        )

        T, speeds = self.plan(
            start,
            goal,
            requested_time
        )

        print('\nTiempo solicitado:', requested_time, 's')

        print(f'Tiempo planificado: {T:.2f} s')

        print('\nVelocidades articulares:')

        for name, speed in zip(
            LABELS, speeds
        ):

            print(
                f'{name:10s}: {speed:7.2f} grados/s'
            )

        if T > requested_time + 0.01:

            print(
                '\nTiempo ampliado para respetar '
                'la velocidad maxima configurada.'
            )

        if stop_pressed():

            raise Stopped()

        # ====================================================
        # ENVIAR UNA SOLA CONFIGURACION OBJETIVO
        # ====================================================

        begin = time.monotonic()

        self.send(goal, speeds)

        # ====================================================
        # SUPERVISION DEL MOVIMIENTO
        # ====================================================

        best_errors = [

            abs(a - b)

            for a, b in zip(start, goal)
        ]

        last_progress = [begin] * 5

        consecutive = 0

        measured = start

        end = begin + T + EXTRA_WAIT

        while rclpy.ok():

            if stop_pressed():

                raise Stopped()

            measured = self.read(
                timeout=0.5,
                interrupt=True
            )

            now = time.monotonic()

            elapsed = now - begin

            errors = [

                abs(a - b)

                for a, b in zip(measured, goal)
            ]

            error_max = max(errors)

            # Supervisar que las articulaciones se acerquen
            # al objetivo, sin exigir seguimiento quintico.

            for i, error in enumerate(errors):

                if error > best_errors[i] + MAX_DIVERGENCE:

                    raise RuntimeError(
                        f'{LABELS[i]} se aleja del objetivo.'
                    )

                if error < best_errors[i] - 0.25:

                    best_errors[i] = error

                    last_progress[i] = now

                if (
                    error > TOL
                    and now - last_progress[i] > STALL_TIME
                ):

                    raise RuntimeError(
                        f'{LABELS[i]} sin progreso suficiente.'
                    )

            progress = min(
                100.0,
                100.0 * elapsed / T
            )

            print(

                f'\rTiempo: {elapsed:5.2f} s | '

                f'Progreso: {progress:6.1f}% | '

                f'Error restante: {error_max:6.2f} grados',

                end='',

                flush=True
            )

            if error_max <= TOL:

                consecutive += 1

            else:

                consecutive = 0

            # No iniciar la siguiente pose antes de
            # completar el tiempo planificado.

            if elapsed >= T and consecutive >= 5:

                print()

                return measured, True, elapsed, T

            if now >= end:

                print()

                return measured, False, elapsed, T

        raise RuntimeError(
            'Comunicacion ROS 2 interrumpida.'
        )


# ============================================================
# 6. REGISTRO CSV
# ============================================================

def log_result(
    pose,
    requested,
    planned,
    elapsed,
    measured,
    confirmed
):

    new = (
        not CSV_FILE.exists()
        or CSV_FILE.stat().st_size == 0
    )

    goal = pose['positions']

    errors = [

        abs(a - b)

        for a, b in zip(goal, measured)
    ]

    with CSV_FILE.open(
        'a',
        newline='',
        encoding='utf-8'
    ) as file:

        writer = csv.writer(file)

        if new:

            writer.writerow([

                'fecha',
                'pose',
                'tiempo_solicitado_s',
                'tiempo_planificado_s',
                'tiempo_real_s',

                *[n + '_d_deg' for n in NAMES],

                *[n + '_m_deg' for n in NAMES],

                *[n + '_error_deg' for n in NAMES],

                'error_max_deg',
                'confirmado'
            ])

        writer.writerow([

            datetime.now().isoformat(
                timespec='seconds'
            ),

            pose['name'],

            requested,
            planned,
            elapsed,

            *goal,
            *measured,
            *errors,

            max(errors),
            confirmed
        ])


# ============================================================
# 7. MOSTRAR POSES
# ============================================================

def list_poses(data):

    print('\nPOSES ALMACENADAS')

    print('=' * 65)

    for i, pose in enumerate(data['poses'], 1):

        values = ', '.join(

            f'{v:.3f}'

            for v in pose['positions']
        )

        print(
            f"{i:2d}. {pose['name']}: {values}"
        )

    if not data['poses']:

        print('No hay poses almacenadas.')


def pick(data):

    list_poses(data)

    i = int(
        input('Numero de pose: ')
    ) - 1

    if not 0 <= i < len(data['poses']):

        raise ValueError(
            'Numero de pose invalido.'
        )

    return i


# ============================================================
# 8. REPRODUCIR SECUENCIA
# ============================================================

def replay(node, poses, T):

    if not poses:

        print('No hay poses para reproducir.')

        return

    start = node.read()

    previous = start

    print('\nPLANIFICACION DE LA SECUENCIA')

    print('=' * 65)

    for i, pose in enumerate(poses, 1):

        goal = validate(
            pose['positions']
        )

        planned, speeds = node.plan(
            previous,
            goal,
            T
        )

        print(

            f"{i:2d}. {pose['name']:20s} | "

            f"Tiempo: {planned:6.2f} s | "

            f"Vel. max: {max(speeds):6.2f} grados/s"
        )

        previous = goal

    print('\nPresione Q para detener la reproduccion.')

    print(
        'Cierre la GUI de sliders y verifique '
        'que todo el recorrido este despejado.'
    )

    confirmation = input(
        '\nEjecutar secuencia? [S/N]: '
    ).strip().upper()

    if confirmation != 'S':

        return

    if delta(node.read(), start) > TOL:

        raise RuntimeError(
            'La posicion inicial cambio. '
            'Vuelva a planificar.'
        )

    try:

        with keyboard():

            for i, pose in enumerate(poses, 1):

                print('\n' + '=' * 65)

                print(
                    f"Pose {i}/{len(poses)}: {pose['name']}"
                )

                print('=' * 65)

                measured, ok, elapsed, planned = node.move(
                    pose['positions'],
                    T
                )

                log_result(
                    pose,
                    T,
                    planned,
                    elapsed,
                    measured,
                    ok
                )

                print('\nConfiguracion alcanzada:')

                display(measured)

                print('\nErrores articulares:')

                for name, desired, actual in zip(
                    LABELS,
                    pose['positions'],
                    measured
                ):

                    print(
                        f'{name:10s}: '
                        f'{abs(desired - actual):.3f} grados'
                    )

                if not ok:

                    print(
                        '\nObjetivo no confirmado.'
                        '\nSecuencia cancelada.'
                    )

                    node.hold()

                    return

                print(
                    '\nOBJETIVO CONFIRMADO'
                )

        print('\nSECUENCIA COMPLETADA')

    except (Stopped, KeyboardInterrupt):

        print('\nReproduccion detenida por el usuario.')

        node.hold()

    except (RuntimeError, ValueError, OSError) as error:

        print(
            f'\nSecuencia interrumpida: {error}'
        )

        node.hold()


# ============================================================
# 9. PROGRAMA PRINCIPAL
# ============================================================

def main():

    try:

        data = load()

    except (
        OSError,
        ValueError,
        yaml.YAMLError
    ) as error:

        print(
            f'Error cargando YAML: {error}'
        )

        return

    rclpy.init()

    node = Teach()

    try:

        node.detect_mode()

        print('\nEsperando retroalimentacion...')

        node.read(timeout=3.0)

        print('Comunicacion establecida.')

        while rclpy.ok():

            print('\n' + '=' * 65)

            print('ACTIVIDAD 13 - TEACH AND REPEAT')

            print('PHANTOMX PINCHER X100')

            print('=' * 65)

            print(

                'Modo: '

                + (
                    'HARDWARE'
                    if node.hardware
                    else 'SIMULACION'
                )
            )

            print(
                f"Poses guardadas: {len(data['poses'])}"
            )

            print(
                f"Tiempo solicitado: "
                f"{data['transition_time']:.2f} s"
            )

            print('\n1. Consultar posicion actual')

            print('2. Guardar pose actual')

            print('3. Mostrar poses almacenadas')

            print('4. Ejecutar una pose individual')

            print('5. Reproducir todas las poses')

            print('6. Modificar tiempo de transicion')

            print('7. Eliminar una pose')

            print('8. Eliminar todas las poses')

            print('9. Salir')

            option = input(
                '\nSeleccione una opcion: '
            ).strip()

            try:

                # CONSULTAR POSICION

                if option == '1':

                    display(node.read())

                # GUARDAR POSE

                elif option == '2':

                    name = input(
                        'Nombre de la pose: '
                    ).strip()

                    if (
                        not name
                        or any(
                            p['name'] == name
                            for p in data['poses']
                        )
                    ):

                        raise ValueError(
                            'Nombre vacio o repetido.'
                        )

                    first = node.read()

                    time.sleep(0.4)

                    second = node.read()

                    if delta(first, second) > 0.6:

                        raise RuntimeError(
                            'El robot aun esta en movimiento.'
                        )

                    data['poses'].append({

                        'name': name,

                        'positions': second

                    })

                    save(data)

                    print('\nPose guardada correctamente.')

                    display(second)

                # MOSTRAR POSES

                elif option == '3':

                    list_poses(data)

                # EJECUTAR UNA POSE

                elif option == '4':

                    i = pick(data)

                    replay(
                        node,
                        [data['poses'][i]],
                        data['transition_time']
                    )

                # REPRODUCIR SECUENCIA

                elif option == '5':

                    replay(
                        node,
                        data['poses'],
                        data['transition_time']
                    )

                # MODIFICAR TIEMPO

                elif option == '6':

                    T = float(
                        input('Tiempo [s]: ')
                    )

                    data['transition_time'] = valid_time(T)

                    save(data)

                    print('Tiempo actualizado.')

                # ELIMINAR UNA POSE

                elif option == '7':

                    i = pick(data)

                    if input(
                        'Eliminar pose? [S/N]: '
                    ).strip().upper() == 'S':

                        del data['poses'][i]

                        save(data)

                # ELIMINAR TODAS

                elif option == '8':

                    if input(
                        'Escriba BORRAR para confirmar: '
                    ) == 'BORRAR':

                        data['poses'].clear()

                        save(data)

                # SALIR

                elif option == '9':

                    break

                else:

                    print('Opcion invalida.')

            except (
                ValueError,
                RuntimeError,
                OSError
            ) as error:

                print(f'\nError: {error}')

    except (KeyboardInterrupt, EOFError):

        print('\nPrograma finalizado.')

    except (RuntimeError, ValueError) as error:

        print(f'\nError: {error}')

    finally:

        node.destroy_node()

        if rclpy.ok():

            rclpy.shutdown()


if __name__ == '__main__':

    main()