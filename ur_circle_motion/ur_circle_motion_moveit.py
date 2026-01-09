#!/usr/bin/env python3
"""
UR5e Circular Motion Controller using MoveIt2

This version uses MoveIt2 for proper Cartesian path planning and
inverse kinematics computation.

Prerequisites:
    - MoveIt2 configured for UR5e
    - ur_moveit_config package installed

Usage:
    ros2 run ur_circle_motion ur_circle_motion_moveit

Parameters:
    radius (float): Circle radius in meters (default: 0.05)
    speed (float): Linear speed in m/s (default: 0.1)
    num_waypoints (int): Points per circle (default: 36)
"""

import math
import signal
import sys
import time

import rclpy
from rclpy.node import Node
from rclpy.callback_groups import ReentrantCallbackGroup

from geometry_msgs.msg import Pose, PoseStamped, Point, Quaternion
from moveit_msgs.srv import GetCartesianPath
from moveit_msgs.msg import RobotTrajectory, MoveItErrorCodes
from trajectory_msgs.msg import JointTrajectory
from control_msgs.action import FollowJointTrajectory
from rclpy.action import ActionClient


class URCircleMotionMoveIt(Node):
    """ROS2 node for circular motion using MoveIt2."""

    PLANNING_GROUP = 'ur_manipulator'  # Standard MoveIt group name for UR
    END_EFFECTOR_LINK = 'tool0'        # UR end-effector link

    def __init__(self):
        super().__init__('ur_circle_motion_moveit')

        # Declare parameters
        self.declare_parameter('radius', 0.05)
        self.declare_parameter('speed', 0.1)
        self.declare_parameter('num_waypoints', 36)

        self.radius = self.get_parameter('radius').value
        self.speed = self.get_parameter('speed').value
        self.num_waypoints = self.get_parameter('num_waypoints').value

        self.running = True
        self.callback_group = ReentrantCallbackGroup()

        # Service client for Cartesian path planning
        self.cartesian_path_client = self.create_client(
            GetCartesianPath,
            '/compute_cartesian_path',
            callback_group=self.callback_group
        )

        # Action client for trajectory execution
        self.trajectory_client = ActionClient(
            self,
            FollowJointTrajectory,
            '/scaled_joint_trajectory_controller/follow_joint_trajectory',
            callback_group=self.callback_group
        )

        self.get_logger().info('UR Circle Motion (MoveIt2) node initialized')
        self.get_logger().info(f'Circle parameters: radius={self.radius}m, speed={self.speed}m/s')
        self.get_logger().info('Press Ctrl+C to stop')

    def generate_circle_waypoints(self, center: Pose, start_angle: float = 0.0) -> list:
        """
        Generate Cartesian waypoints forming a circle in the XZ plane.

        Args:
            center: Center pose of the circle
            start_angle: Starting angle in radians

        Returns:
            List of Pose messages
        """
        waypoints = []
        angle_step = 2 * math.pi / self.num_waypoints

        for i in range(self.num_waypoints + 1):
            angle = start_angle + i * angle_step

            pose = Pose()
            pose.position.x = center.position.x + self.radius * math.cos(angle)
            pose.position.y = center.position.y  # Constant for XZ plane
            pose.position.z = center.position.z + self.radius * math.sin(angle)

            # Keep orientation constant (same as center)
            pose.orientation = center.orientation

            waypoints.append(pose)

        return waypoints

    async def plan_cartesian_path(self, waypoints: list) -> RobotTrajectory:
        """
        Use MoveIt2 to plan a Cartesian path through the waypoints.
        """
        if not self.cartesian_path_client.wait_for_service(timeout_sec=5.0):
            self.get_logger().error('Cartesian path service not available')
            return None

        request = GetCartesianPath.Request()
        request.group_name = self.PLANNING_GROUP
        request.link_name = self.END_EFFECTOR_LINK
        request.waypoints = waypoints
        request.max_step = 0.01  # 1cm resolution
        request.jump_threshold = 0.0  # Disable jump detection
        request.avoid_collisions = True

        future = self.cartesian_path_client.call_async(request)
        rclpy.spin_until_future_complete(self, future, timeout_sec=10.0)

        if future.result() is None:
            self.get_logger().error('Failed to get Cartesian path response')
            return None

        response = future.result()

        if response.error_code.val != MoveItErrorCodes.SUCCESS:
            self.get_logger().error(f'Cartesian path planning failed: {response.error_code.val}')
            return None

        self.get_logger().info(f'Cartesian path planned: {response.fraction * 100:.1f}% achieved')
        return response.solution

    def scale_trajectory_speed(self, trajectory: RobotTrajectory, scale: float) -> RobotTrajectory:
        """Scale the trajectory duration to achieve desired speed."""
        if not trajectory.joint_trajectory.points:
            return trajectory

        for point in trajectory.joint_trajectory.points:
            point.time_from_start.sec = int(point.time_from_start.sec / scale)
            point.time_from_start.nanosec = int(point.time_from_start.nanosec / scale)

        return trajectory

    async def execute_trajectory(self, trajectory: RobotTrajectory) -> bool:
        """Execute a planned trajectory."""
        if not self.trajectory_client.wait_for_server(timeout_sec=5.0):
            self.get_logger().error('Trajectory action server not available')
            return False

        goal_msg = FollowJointTrajectory.Goal()
        goal_msg.trajectory = trajectory.joint_trajectory

        future = await self.trajectory_client.send_goal_async(goal_msg)

        if not future.accepted:
            self.get_logger().error('Trajectory goal rejected')
            return False

        result_future = future.get_result_async()

        while not result_future.done() and self.running:
            await asyncio.sleep(0.1)

        return True

    def stop_motion(self):
        """Stop robot motion."""
        self.running = False
        self.get_logger().info('Motion stopped')

    def run_sync(self):
        """Synchronous main loop for circular motion."""
        self.get_logger().info('Waiting for MoveIt2 services...')

        if not self.cartesian_path_client.wait_for_service(timeout_sec=30.0):
            self.get_logger().error('MoveIt2 Cartesian path service not available')
            self.get_logger().error('Make sure MoveIt2 is running:')
            self.get_logger().error('  ros2 launch ur_moveit_config ur_moveit.launch.py ur_type:=ur5e')
            return

        self.get_logger().info('Services available. Starting circular motion...')

        # Define center pose (adjust based on your robot's workspace)
        center = Pose()
        center.position.x = 0.4
        center.position.y = 0.0
        center.position.z = 0.4
        center.orientation.x = 0.0
        center.orientation.y = 0.707  # Point down
        center.orientation.z = 0.0
        center.orientation.w = 0.707

        angle = 0.0

        while self.running:
            # Generate circle waypoints
            waypoints = self.generate_circle_waypoints(center, angle)

            # Plan Cartesian path
            request = GetCartesianPath.Request()
            request.group_name = self.PLANNING_GROUP
            request.link_name = self.END_EFFECTOR_LINK
            request.waypoints = waypoints
            request.max_step = 0.01
            request.jump_threshold = 0.0
            request.avoid_collisions = True

            future = self.cartesian_path_client.call_async(request)

            # Wait for planning result
            while not future.done() and self.running:
                rclpy.spin_once(self, timeout_sec=0.1)

            if not self.running:
                break

            if future.result() is None:
                self.get_logger().warn('Path planning failed, retrying...')
                time.sleep(1.0)
                continue

            response = future.result()
            if response.fraction < 0.9:
                self.get_logger().warn(f'Path only {response.fraction*100:.0f}% complete, retrying...')
                time.sleep(1.0)
                continue

            # Execute trajectory
            if self.trajectory_client.wait_for_server(timeout_sec=2.0):
                goal_msg = FollowJointTrajectory.Goal()
                goal_msg.trajectory = response.solution.joint_trajectory

                goal_future = self.trajectory_client.send_goal_async(goal_msg)

                while not goal_future.done() and self.running:
                    rclpy.spin_once(self, timeout_sec=0.1)

                if goal_future.result() is not None and goal_future.result().accepted:
                    result_future = goal_future.result().get_result_async()

                    while not result_future.done() and self.running:
                        rclpy.spin_once(self, timeout_sec=0.1)

                    self.get_logger().info('Circle completed')

            # Continue to next circle
            angle += 2 * math.pi


def main(args=None):
    """Main entry point."""
    rclpy.init(args=args)
    node = URCircleMotionMoveIt()

    def signal_handler(sig, frame):
        print('\nCtrl+C detected, stopping...')
        node.stop_motion()
        node.destroy_node()
        rclpy.shutdown()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)

    try:
        node.run_sync()
    except KeyboardInterrupt:
        pass
    finally:
        node.stop_motion()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
