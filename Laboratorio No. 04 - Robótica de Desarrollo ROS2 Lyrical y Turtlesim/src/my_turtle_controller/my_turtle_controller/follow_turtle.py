"""Make turtle2 follow turtle1 using pose feedback."""

from math import atan2, cos, hypot, pi
from time import monotonic

from geometry_msgs.msg import Twist
import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from turtlesim_msgs.msg import Pose
from turtlesim_msgs.srv import Spawn


class TurtleFollower(Node):
    """Spawn the follower and control its distance from turtle1."""

    FOLLOW_DISTANCE = 1.0
    POSE_TIMEOUT = 0.5
    SPAWN_RETRY_DELAY = 2.0

    def __init__(self):
        super().__init__('turtle_follower')
        self.leader_pose = None
        self.follower_pose = None
        self.spawn_request = None
        self.next_spawn_at = 0.0
        self.create_subscription(Pose, '/turtle1/pose', self.update_leader, 10)
        self.create_subscription(Pose, '/turtle2/pose', self.update_follower, 10)
        self.publisher = self.create_publisher(Twist, '/turtle2/cmd_vel', 10)
        self.spawn_client = self.create_client(Spawn, '/spawn')
        self.timer = self.create_timer(0.05, self.update)

    def update_leader(self, pose):
        """Save the leader pose and its reception time."""
        self.leader_pose = (pose, monotonic())

    def update_follower(self, pose):
        """Save the follower pose and its reception time."""
        self.follower_pose = (pose, monotonic())

    def update(self):
        """Follow when both poses are recent, otherwise stop."""
        now = monotonic()
        if not self.is_recent(self.leader_pose, now):
            self.stop()
            return
        if not self.is_recent(self.follower_pose, now):
            self.stop()
            self.ensure_follower(now)
            return

        leader = self.leader_pose[0]
        follower = self.follower_pose[0]
        dx = leader.x - follower.x
        dy = leader.y - follower.y
        distance_error = hypot(dx, dy) - self.FOLLOW_DISTANCE
        if distance_error <= 0.0:
            self.stop()
            return

        # Wrap to the shortest turn in the range [-pi, pi).
        heading_error = (atan2(dy, dx) - follower.theta + pi) % (2.0 * pi) - pi
        command = Twist()
        command.angular.z = max(-2.5, min(2.5, 4.0 * heading_error))
        # Slow down during turns and as the follower approaches its target distance.
        command.linear.x = min(2.5, 1.8 * distance_error) * max(0.0, cos(heading_error))
        self.publisher.publish(command)

    def is_recent(self, sample, now):
        """Check whether a pose is available and recent enough to use."""
        return sample is not None and now - sample[1] <= self.POSE_TIMEOUT

    def ensure_follower(self, now):
        """Ask Turtlesim to create turtle2 when its pose is missing."""
        if now < self.next_spawn_at or not self.spawn_client.service_is_ready():
            return
        if self.spawn_request is not None:
            self.spawn_client.remove_pending_request(self.spawn_request)
        self.next_spawn_at = now + self.SPAWN_RETRY_DELAY
        request = Spawn.Request(x=2.0, y=2.0, theta=0.0, name='turtle2')
        self.spawn_request = self.spawn_client.call_async(request)
        self.spawn_request.add_done_callback(self.finish_spawn)

    def finish_spawn(self, future):
        """Report the result of the asynchronous spawn request."""
        self.spawn_request = None
        error = future.exception()
        if error is not None:
            self.get_logger().warning(f'Error en /spawn: {error}')
        elif future.result().name == 'turtle2':
            self.get_logger().info('turtle2 creada. Esperando su posición.')

    def stop(self):
        """Publish zero linear and angular velocity."""
        self.publisher.publish(Twist())


def main(args=None):
    """Run the follower and stop turtle2 on Ctrl+C."""
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = TurtleFollower()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        try:
            if node.context.ok():
                node.stop()
        finally:
            node.destroy_node()
            rclpy.try_shutdown()


if __name__ == '__main__':
    main()
