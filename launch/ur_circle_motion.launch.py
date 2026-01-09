"""
Launch file for UR Circle Motion node.

This launches the circle motion controller with configurable parameters.

Usage:
    ros2 launch ur_circle_motion ur_circle_motion.launch.py
    ros2 launch ur_circle_motion ur_circle_motion.launch.py radius:=0.1 speed:=0.05
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # Declare launch arguments
    radius_arg = DeclareLaunchArgument(
        'radius',
        default_value='0.05',
        description='Circle radius in meters'
    )

    speed_arg = DeclareLaunchArgument(
        'speed',
        default_value='0.1',
        description='Linear speed in m/s'
    )

    num_waypoints_arg = DeclareLaunchArgument(
        'num_waypoints',
        default_value='36',
        description='Number of waypoints per circle'
    )

    center_x_arg = DeclareLaunchArgument(
        'center_x',
        default_value='0.4',
        description='Circle center X coordinate (meters)'
    )

    center_y_arg = DeclareLaunchArgument(
        'center_y',
        default_value='0.0',
        description='Circle center Y coordinate (meters)'
    )

    center_z_arg = DeclareLaunchArgument(
        'center_z',
        default_value='0.4',
        description='Circle center Z coordinate (meters)'
    )

    use_moveit_arg = DeclareLaunchArgument(
        'use_moveit',
        default_value='false',
        description='Use MoveIt2 for path planning (requires MoveIt2 running)'
    )

    # Circle motion node
    circle_motion_node = Node(
        package='ur_circle_motion',
        executable='ur_circle_motion',
        name='ur_circle_motion',
        output='screen',
        parameters=[{
            'radius': LaunchConfiguration('radius'),
            'speed': LaunchConfiguration('speed'),
            'num_waypoints': LaunchConfiguration('num_waypoints'),
            'center_x': LaunchConfiguration('center_x'),
            'center_y': LaunchConfiguration('center_y'),
            'center_z': LaunchConfiguration('center_z'),
        }]
    )

    return LaunchDescription([
        radius_arg,
        speed_arg,
        num_waypoints_arg,
        center_x_arg,
        center_y_arg,
        center_z_arg,
        use_moveit_arg,
        circle_motion_node,
    ])
