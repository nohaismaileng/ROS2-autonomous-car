"""Gazebo Harmonic simulation of the mobile robot (ROS 2 Jazzy).

Starts: Gazebo + world, robot_state_publisher, robot spawn, ROS<->Gazebo bridge.

    ros2 launch robot_description gazebo_gz.launch.py
    ros2 launch robot_description gazebo_gz.launch.py gui:=false     # headless

Topics provided to ROS:
    /clock  /scan  /imu  /odom  /joint_states  /tf   (Gazebo -> ROS)
    /cmd_vel                                           (ROS -> Gazebo)
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node


def generate_launch_description():
    description = get_package_share_directory("robot_description")
    ros_gz_sim = get_package_share_directory("ros_gz_sim")

    world = LaunchConfiguration("world")
    gui = LaunchConfiguration("gui")
    x = LaunchConfiguration("x")
    y = LaunchConfiguration("y")
    yaw = LaunchConfiguration("yaw")

    with open(os.path.join(description, "urdf", "mobile_robot.urdf"), "r") as f:
        robot_description = f.read()

    args = [
        DeclareLaunchArgument("world", default_value="robotics_lab.sdf",
                              description="world file name inside robot_description/worlds"),
        DeclareLaunchArgument("gui", default_value="true",
                              description="show the Gazebo GUI (false = headless server only)"),
        DeclareLaunchArgument("x", default_value="0.0", description="spawn x"),
        DeclareLaunchArgument("y", default_value="0.0", description="spawn y"),
        DeclareLaunchArgument("yaw", default_value="0.0", description="spawn yaw (rad)"),
    ]

    world_path = PathJoinSubstitution([description, "worlds", world])

    # Gazebo (GUI + server)  /  server only (-s) when gui:=false.  "-r" = run immediately.
    gz_gui = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(ros_gz_sim, "launch", "gz_sim.launch.py")),
        launch_arguments={"gz_args": ["-r ", world_path]}.items(),
        condition=IfCondition(gui),
    )
    gz_headless = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(ros_gz_sim, "launch", "gz_sim.launch.py")),
        launch_arguments={"gz_args": ["-r -s ", world_path]}.items(),
        condition=UnlessCondition(gui),
    )

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="screen",
        parameters=[{"robot_description": robot_description, "use_sim_time": True}],
    )

    # wheel centre is 0.4 m below base_link -> spawn a little above that
    spawn_robot = Node(
        package="ros_gz_sim",
        executable="create",
        output="screen",
        arguments=["-name", "mobile_robot",
                   "-topic", "robot_description",
                   "-x", x, "-y", y, "-z", "0.5", "-Y", yaw],
    )

    # [ = Gazebo -> ROS,  ] = ROS -> Gazebo
    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        name="ros_gz_bridge",
        output="screen",
        arguments=[
            "/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock",
            "/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan",
            "/imu@sensor_msgs/msg/Imu[gz.msgs.IMU",
            "/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model",
            "/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry",
            "/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V",
            "/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist",
        ],
        parameters=[{"use_sim_time": True}],
    )

    return LaunchDescription(args + [gz_gui, gz_headless, robot_state_publisher, spawn_robot, bridge])
