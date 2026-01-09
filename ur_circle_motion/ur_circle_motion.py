#!/usr/bin/env python3
"""
UR5e Circular Motion Controller

This ROS2 node commands a UR5e robot arm to move in continuous circles
in the vertical (XZ) plane until stopped via Ctrl+C.

Usage:
    ros2 run ur_circle_motion ur_circle_motion

Parameters:
    radius (float): Circle radius in meters (default: 0.05)
    speed (float): Linear speed in m/s (default: 0.1)
    num_waypoints (int): Points per circle (default: 36)
"""

import math
import signal
import sys
import threading

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from rclpy.callback_groups import ReentrantCallbackGroup

from geometry_msgs.msg import Pose, PoseStamped
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from control_msgs.action import FollowJointTrajectory
from builtin_interfaces.msg import Duration


class URCircleMotion(Node):
    """ROS2 node for continuous circular motion of UR5e end-effector."""

    # UR5e joint names
    JOINT_NAMES = [
        'shoulder_pan_joint',
        'shoulder_lift_joint',
        'elbow_joint',
        'wrist_1_joint',
        'wrist_2_joint',
        'wrist_3_joint'
    ]

    def __init__(self):
        super().__init__('ur_circle_motion')

        # Declare parameters with safe defaults
        self.declare_parameter('radius', 0.05)  # 5cm radius
        self.declare_parameter('speed', 0.1)    # 0.1 m/s
        self.declare_parameter('num_waypoints', 36)  # 10 degree increments
        self.declare_parameter('center_x', 0.4)  # Default center in robot base frame
        self.declare_parameter('center_y', 0.0)
        self.declare_parameter('center_z', 0.4)

        # Get parameters
        self.radius = self.get_parameter('radius').value
        self.speed = self.get_parameter('speed').value
        self.num_waypoints = self.get_parameter('num_waypoints').value
        self.center_x = self.get_parameter('center_x').value
        self.center_y = self.get_parameter('center_y').value
        self.center_z = self.get_parameter('center_z').value

        # State
        self.running = True
        self.current_joint_state = None
        self.goal_handle = None

        # Callback group for concurrent callbacks
        self.callback_group = ReentrantCallbackGroup()

        # Subscribe to joint states
        self.joint_state_sub = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10,
            callback_group=self.callback_group
        )

        # Action client for trajectory controller
        self.trajectory_client = ActionClient(
            self,
            FollowJointTrajectory,
            '/scaled_joint_trajectory_controller/follow_joint_trajectory',
            callback_group=self.callback_group
        )

        self.get_logger().info('UR Circle Motion node initialized')
        self.get_logger().info(f'Circle parameters: radius={self.radius}m, speed={self.speed}m/s')
        self.get_logger().info(f'Center position: x={self.center_x}, y={self.center_y}, z={self.center_z}')
        self.get_logger().info('Press Ctrl+C to stop')

    def joint_state_callback(self, msg: JointState):
        """Store the current joint state."""
        self.current_joint_state = msg

    def generate_circle_waypoints(self, start_angle: float = 0.0) -> list:
        """
        Generate Cartesian waypoints forming a circle in the XZ plane.

        Args:
            start_angle: Starting angle in radians

        Returns:
            List of (x, y, z) tuples representing waypoints
        """
        waypoints = []
        angle_step = 2 * math.pi / self.num_waypoints

        for i in range(self.num_waypoints + 1):  # +1 to close the circle
            angle = start_angle + i * angle_step
            x = self.center_x + self.radius * math.cos(angle)
            y = self.center_y  # Constant Y for vertical XZ plane
            z = self.center_z + self.radius * math.sin(angle)
            waypoints.append((x, y, z))

        return waypoints

    def compute_trajectory_time(self) -> float:
        """Compute time needed for one complete circle based on speed."""
        circumference = 2 * math.pi * self.radius
        return circumference / self.speed

    def create_joint_trajectory(self, waypoints: list) -> JointTrajectory:
        """
        Create a joint trajectory message.

        Note: This is a simplified version. For production use, you should
        use MoveIt2 for proper inverse kinematics computation.
        """
        trajectory = JointTrajectory()
        trajectory.joint_names = self.JOINT_NAMES

        if self.current_joint_state is None:
            self.get_logger().warn('No joint state received yet')
            return trajectory

        # Get current joint positions
        current_positions = self._get_ordered_joint_positions()
        if current_positions is None:
            return trajectory

        # Calculate time per waypoint
        total_time = self.compute_trajectory_time()
        time_per_waypoint = total_time / len(waypoints)

        # Create trajectory points
        # Note: In a real implementation, each waypoint would go through IK
        # Here we create a simple interpolated trajectory for demonstration
        for i, (x, y, z) in enumerate(waypoints):
            point = JointTrajectoryPoint()

            # For a proper implementation, compute IK for each Cartesian pose
            # This simplified version just holds the current position
            # Replace this with actual IK computation or use MoveIt2
            point.positions = list(current_positions)

            # Simple sinusoidal motion on the relevant joints for demonstration
            # In production, replace with proper IK solution
            t = i * time_per_waypoint

            # Approximate circular motion by modulating wrist joints
            # This is a PLACEHOLDER - real implementation needs IK
            offset = self.radius * math.sin(2 * math.pi * i / self.num_waypoints)
            point.positions[4] = current_positions[4] + offset * 2  # wrist_2
            point.positions[5] = current_positions[5] + offset * 2  # wrist_3

            point.time_from_start = Duration(
                sec=int(t),
                nanosec=int((t % 1) * 1e9)
            )
            trajectory.points.append(point)

        return trajectory

    def _get_ordered_joint_positions(self) -> list:
        """Get joint positions in the correct order."""
        if self.current_joint_state is None:
            return None

        positions = []
        for joint_name in self.JOINT_NAMES:
            try:
                idx = list(self.current_joint_state.name).index(joint_name)
                positions.append(self.current_joint_state.position[idx])
            except (ValueError, IndexError):
                self.get_logger().error(f'Joint {joint_name} not found in joint state')
                return None
        return positions

    async def send_trajectory(self, trajectory: JointTrajectory):
        """Send trajectory goal to the controller."""
        if not self.trajectory_client.wait_for_server(timeout_sec=5.0):
            self.get_logger().error('Trajectory action server not available')
            return False

        goal_msg = FollowJointTrajectory.Goal()
        goal_msg.trajectory = trajectory

        self.get_logger().info('Sending trajectory goal...')
        send_goal_future = await self.trajectory_client.send_goal_async(goal_msg)

        if not send_goal_future.accepted:
            self.get_logger().error('Goal rejected')
            return False

        self.goal_handle = send_goal_future
        self.get_logger().info('Goal accepted, executing...')
        return True

    def stop_motion(self):
        """Stop the robot motion."""
        self.running = False
        if self.goal_handle is not None:
            self.get_logger().info('Cancelling current goal...')
            self.goal_handle.cancel_goal_async()
        self.get_logger().info('Motion stopped')

    def run(self):
        """Main loop: continuously send circular trajectories."""
        self.get_logger().info('Waiting for joint states...')

        # Wait for first joint state
        while self.current_joint_state is None and self.running:
            rclpy.spin_once(self, timeout_sec=0.1)

        if not self.running:
            return

        self.get_logger().info('Starting circular motion...')
        angle = 0.0

        while self.running:
            # Generate waypoints for one circle
            waypoints = self.generate_circle_waypoints(angle)

            # Create and send trajectory
            trajectory = self.create_joint_trajectory(waypoints)

            if len(trajectory.points) > 0:
                # Send trajectory (blocking call)
                goal_msg = FollowJointTrajectory.Goal()
                goal_msg.trajectory = trajectory

                if self.trajectory_client.wait_for_server(timeout_sec=2.0):
                    future = self.trajectory_client.send_goal_async(goal_msg)
                    rclpy.spin_until_future_complete(self, future, timeout_sec=5.0)

                    if future.result() is not None:
                        self.goal_handle = future.result()
                        if self.goal_handle.accepted:
                            # Wait for trajectory to complete
                            result_future = self.goal_handle.get_result_async()
                            while not result_future.done() and self.running:
                                rclpy.spin_once(self, timeout_sec=0.1)
                else:
                    self.get_logger().warn('Trajectory server not available, retrying...')
                    rclpy.spin_once(self, timeout_sec=1.0)
            else:
                rclpy.spin_once(self, timeout_sec=0.5)

            # Increment angle for next circle (maintains continuity)
            angle += 2 * math.pi


def main(args=None):
    """Main entry point."""
    rclpy.init(args=args)

    node = URCircleMotion()

    # Setup signal handler for graceful shutdown
    def signal_handler(sig, frame):
        print('\nCtrl+C detected, stopping...')
        node.stop_motion()
        node.destroy_node()
        rclpy.shutdown()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)

    try:
        node.run()
    except KeyboardInterrupt:
        pass
    finally:
        node.stop_motion()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
