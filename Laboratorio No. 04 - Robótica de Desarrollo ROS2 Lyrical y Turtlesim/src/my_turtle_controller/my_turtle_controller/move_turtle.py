"""Drive turtle1 from the terminal keyboard."""

from collections import deque
import curses # Para leer el teclado
from math import atan2, hypot, pi
import sys # Para validar en la terminal
from time import monotonic # para medir cuanto dura cada pulsación

from geometry_msgs.msg import Twist
import rclpy
from rclpy.node import Node
from turtlesim_msgs.msg import Pose
from turtlesim_msgs.srv import SetPen, TeleportAbsolute


class TurtleController(Node):
    """Translate arrow keys into velocity commands."""

    KEY_VELOCITIES = {
        curses.KEY_UP: (2.0, 0.0),
        curses.KEY_DOWN: (-2.0, 0.0),
        curses.KEY_LEFT: (0.0, 1.5),
        curses.KEY_RIGHT: (0.0, -1.5),
    }
    MOVE_DURATION = 0.20

    def __init__(self, keyboard):
        super().__init__('turtle_controller')
        self.keyboard = keyboard
        self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.stop_at = None
        self.pose = None
        self.segments = deque()
        self.waypoints = deque()
        self.waypoint_tolerance = 0.12
        self.segment_end = None
        self.segment_velocity = (0.0, 0.0)
        self.pen_off = False
        self.pen_request = None
        self.create_subscription(Pose, '/turtle1/pose', self.update_pose, 10)
        self.pen_client = self.create_client(SetPen, '/turtle1/set_pen')
        self.reset_client = self.create_client(TeleportAbsolute, '/turtle1/teleport_absolute')
        self.actions = {
            's': self.draw_square,
            't': self.draw_triangle,
            'r': self.reset_position,
            'p': self.toggle_pen,
            'a': self.start_bounded_route,
            'n': self.draw_n,
            'e': self.draw_e,
            'q': self.stop,
        }
        self.timer = self.create_timer(0.02, self.update)

    def update(self):
        """Handle one key press and advance any active movement."""
        now = monotonic()
        key = self.keyboard.getch()
        if key in self.KEY_VELOCITIES:
            self.cancel_movement()
            self.publish_velocity(*self.KEY_VELOCITIES[key])
            self.stop_at = now + self.MOVE_DURATION
        elif 0 <= key < 128:
            action = self.actions.get(chr(key).lower())
            if action is not None:
                action()

        if self.stop_at is not None and now >= self.stop_at:
            self.stop()
        if self.waypoints:
            self.advance_waypoints()
        elif self.segments or self.segment_end is not None:
            self.advance_polygon(now)

    def update_pose(self, pose):
        """Keep the latest reported position and orientation."""
        self.pose = pose

    def draw_square(self):
        """Draw four equal sides with 90-degree turns."""
        self.start_polygon(4)

    def draw_triangle(self):
        """Draw three equal sides with 120-degree turns."""
        self.start_polygon(3)

    def start_polygon(self, sides):
        """Queue straight segments and turns using constant speeds."""
        self.stop()
        linear_speed = 1.5
        angular_speed = 1.5
        side_length = 2.0
        turn_angle = 2.0 * pi / sides
        for _ in range(sides):
            self.segments.append((linear_speed, 0.0, side_length / linear_speed))
            self.segments.append((0.0, angular_speed, turn_angle / angular_speed))

    def advance_polygon(self, now):
        """Publish the next timed segment once the previous one ends."""
        if self.segment_end is None or now >= self.segment_end:
            if not self.segments:
                self.stop()
                return
            linear, angular, duration = self.segments.popleft()
            self.segment_velocity = (linear, angular)
            self.segment_end = now + duration
        # Turtlesim expires velocity commands if they are not refreshed.
        self.publish_velocity(*self.segment_velocity)

    def start_bounded_route(self):
        """Visit points inside the default Turtlesim window."""
        self.stop()
        if self.pose is None:
            self.get_logger().warning('Esperando la posición de turtle1.')
            return
        self.waypoints.extend(((2.0, 2.0), (9.0, 2.0), (8.0, 8.0), (3.0, 8.0)))

    def draw_n(self):
        """Draw N for Negrete with two vertical strokes and a diagonal."""
        self.start_letter(((0.0, 2.4), (1.8, 0.0), (1.8, 2.4)))

    def draw_e(self):
        """Draw E for Emmanuel, retracing the lower and middle bars."""
        self.start_letter((
            (1.8, 0.0), (0.0, 0.0), (0.0, 1.2), (1.5, 1.2),
            (0.0, 1.2), (0.0, 2.4), (1.8, 2.4),
        ))

    def start_letter(self, offsets):
        """Translate letter vertices from the current pose into window coordinates."""
        self.stop()
        if self.pose is None:
            self.get_logger().warning('Esperando la posición de turtle1.')
            return

        # Offsets use the window axes so the letters stay upright.
        points = [(self.pose.x + dx, self.pose.y + dy) for dx, dy in offsets]
        if any(x > 10.5 or y > 10.5 for x, y in points):
            self.get_logger().warning('Falta espacio para la letra. Pulsa R y vuelve a intentar.')
            return

        self.waypoint_tolerance = 0.05
        self.waypoints.extend(points)

    def advance_waypoints(self):
        """Turn toward the current waypoint and approach it using pose feedback."""
        target_x, target_y = self.waypoints[0]
        dx = target_x - self.pose.x
        dy = target_y - self.pose.y
        distance = hypot(dx, dy)
        if distance < self.waypoint_tolerance:
            self.waypoints.popleft()
            self.publish_velocity()
            return

        heading_error = (atan2(dy, dx) - self.pose.theta + pi) % (2.0 * pi) - pi
        angular = max(-2.0, min(2.0, 4.0 * heading_error))
        linear = min(1.5, 2.0 * distance) if abs(heading_error) < 0.08 else 0.0
        self.publish_velocity(linear, angular)

    def reset_position(self):
        """Stop and return turtle1 to the default starting pose."""
        self.stop()
        request = TeleportAbsolute.Request(x=5.544445, y=5.544445, theta=0.0)
        self.call_service(self.reset_client, request)

    def toggle_pen(self):
        """Toggle drawing once the simulator confirms the service call."""
        if self.pen_request is not None:
            return
        request = SetPen.Request(r=179, g=184, b=255, width=3, off=int(not self.pen_off))
        self.pen_request = self.call_service(self.pen_client, request)
        if self.pen_request is not None:
            self.pen_request.add_done_callback(self.finish_pen_toggle)

    def finish_pen_toggle(self, future):
        """Update the local pen state only after a successful response."""
        self.pen_request = None
        if future.exception() is None:
            self.pen_off = not self.pen_off

    def call_service(self, client, request):
        """Call a Turtlesim service without blocking the keyboard."""
        if not client.service_is_ready():
            self.get_logger().warning(f'Servicio no disponible: {client.srv_name}')
            return None
        future = client.call_async(request)
        future.add_done_callback(self.report_service_error)
        return future

    def report_service_error(self, future):
        """Report failures from asynchronous service calls."""
        if future.exception() is not None:
            self.get_logger().error(str(future.exception()))

    def publish_velocity(self, linear=0.0, angular=0.0):
        """Send linear and angular velocity to turtle1."""
        command = Twist()
        command.linear.x = linear
        command.angular.z = angular
        self.publisher.publish(command)

    def stop(self):
        """Cancel the current movement and publish zero velocity."""
        self.cancel_movement()
        self.publish_velocity()

    def cancel_movement(self):
        """Clear the active manual or automatic movement."""
        self.stop_at = None
        self.segment_end = None
        self.segments.clear()
        self.waypoints.clear()
        self.waypoint_tolerance = 0.12


def run_controller(keyboard):
    """Configure terminal input and spin the controller."""
    keyboard.addstr(0, 0, 'Flechas: mover | Q: detener | Ctrl+C: salir')
    keyboard.addstr(1, 0, 'S: cuadrado | T: triángulo | R: reiniciar | P: lápiz | A: recorrido')
    keyboard.addstr(2, 0, 'N: Negrete | E: Emmanuel')
    keyboard.refresh()
    keyboard.nodelay(True)

    node = TurtleController(keyboard)
    try:
        rclpy.spin(node)
    finally:
        try:
            if node.context.ok():
                node.stop()
        finally:
            node.destroy_node()


def main(args=None):
    """Start ROS and restore the terminal when the program exits."""
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        raise SystemExit('Ejecuta move_turtle en una terminal interactiva.')

    # Keep ROS active during Ctrl+C cleanup so the node can publish a stop.
    from rclpy.signals import SignalHandlerOptions
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    try:
        curses.wrapper(run_controller)
    except KeyboardInterrupt:
        pass
    finally:
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
