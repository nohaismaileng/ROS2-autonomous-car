import os

from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node


def generate_launch_description():
    here = os.path.dirname(os.path.realpath(__file__))
    urdf_path = os.path.join(here, 'small_car.urdf')

    with open(urdf_path, 'r') as f:
        robot_description = f.read()

    # Start Gazebo with an empty world and run immediately
    gazebo = ExecuteProcess(
        cmd=['gz', 'sim', '-r', 'empty.sdf'],
        output='screen',
    )

    # Publish TF for the robot's links from the URDF
    rsp = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description,
                     'use_sim_time': True}],
        output='screen',
    )

    # Spawn the robot into the running world
    spawn = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-name', 'small_car',
                   '-file', urdf_path,
                   '-z', '0.06'],
        output='screen',
    )

    # Bridge Gazebo <-> ROS 2 topics
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
            '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
            '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
        ],
        parameters=[{'use_sim_time': True}],
        output='screen',
    )

    return LaunchDescription([gazebo, rsp, spawn, bridge])
