"""One command: Gazebo + RViz + localisation (map_server + AMCL) + full Nav2.

    ros2 launch navigation_lab navigation.launch.py

Then in RViz click "2D Goal Pose" and drag on the map.  Nav2 plans a path and drives the robot.

Options:
    gui:=false          headless Gazebo (no Gazebo window)
    rviz:=false         do not start RViz
    slam:=true          do NOT use a saved map: build one live with slam_toolbox while navigating
    map:=/path/map.yaml use another map (default: navigation_lab/maps/robotics_lab_map.yaml)
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    nav_pkg = get_package_share_directory("navigation_lab")
    desc_pkg = get_package_share_directory("robot_description")

    params_file = os.path.join(nav_pkg, "config", "nav2_params.yaml")
    slam_params = os.path.join(nav_pkg, "config", "mapper_params.yaml")
    rviz_config = os.path.join(desc_pkg, "rviz", "nav2.rviz")

    gui = LaunchConfiguration("gui")
    use_rviz = LaunchConfiguration("rviz")
    slam = LaunchConfiguration("slam")
    map_yaml = LaunchConfiguration("map")
    world = LaunchConfiguration("world")

    sim_time = {"use_sim_time": True}

    declare = [
        DeclareLaunchArgument("gui", default_value="true"),
        DeclareLaunchArgument("rviz", default_value="true"),
        DeclareLaunchArgument("slam", default_value="false"),
        DeclareLaunchArgument("world", default_value="robotics_lab.sdf"),
        DeclareLaunchArgument("map", default_value=os.path.join(nav_pkg, "maps", "robotics_lab_map.yaml")),
    ]

    # ---------------------------------------------------------------- simulation
    simulation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(desc_pkg, "launch", "gazebo_gz.launch.py")),
        launch_arguments={"gui": gui, "world": world}.items(),
    )

    # ---------------------------------------------------------------- localisation (saved map)
    map_server = Node(
        package="nav2_map_server", executable="map_server", name="map_server", output="screen",
        parameters=[params_file, sim_time, {"yaml_filename": map_yaml}],
        condition=UnlessCondition(slam),
    )
    amcl = Node(
        package="nav2_amcl", executable="amcl", name="amcl", output="screen",
        parameters=[params_file, sim_time],
        condition=UnlessCondition(slam),
    )
    lifecycle_localization = Node(
        package="nav2_lifecycle_manager", executable="lifecycle_manager",
        name="lifecycle_manager_localization", output="screen",
        parameters=[sim_time, {"autostart": True, "bond_timeout": 0.0,
                               "node_names": ["map_server", "amcl"]}],
        condition=UnlessCondition(slam),
    )

    # ---------------------------------------------------------------- SLAM instead (slam:=true)
    # slam_toolbox's own launch file (handles its lifecycle correctly); only resolved when slam:=true
    slam_toolbox = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(PathJoinSubstitution(
            [FindPackageShare("slam_toolbox"), "launch", "online_async_launch.py"])),
        launch_arguments={"use_sim_time": "true", "slam_params_file": slam_params}.items(),
        condition=IfCondition(slam),
    )

    # ---------------------------------------------------------------- Nav2 servers
    nav_nodes = [
        Node(package="nav2_controller", executable="controller_server", output="screen",
             parameters=[params_file, sim_time], remappings=[("cmd_vel", "cmd_vel_nav")]),
        Node(package="nav2_smoother", executable="smoother_server", name="smoother_server",
             output="screen", parameters=[params_file, sim_time]),
        Node(package="nav2_planner", executable="planner_server", name="planner_server",
             output="screen", parameters=[params_file, sim_time]),
        Node(package="nav2_behaviors", executable="behavior_server", name="behavior_server",
             output="screen", parameters=[params_file, sim_time],
             remappings=[("cmd_vel", "cmd_vel_nav")]),
        Node(package="nav2_bt_navigator", executable="bt_navigator", name="bt_navigator",
             output="screen", parameters=[params_file, sim_time]),
        Node(package="nav2_waypoint_follower", executable="waypoint_follower",
             name="waypoint_follower", output="screen", parameters=[params_file, sim_time]),
        # controller -> cmd_vel_nav -> velocity_smoother -> /cmd_vel -> Gazebo
        Node(package="nav2_velocity_smoother", executable="velocity_smoother",
             name="velocity_smoother", output="screen", parameters=[params_file, sim_time],
             remappings=[("cmd_vel", "cmd_vel_nav"), ("cmd_vel_smoothed", "cmd_vel")]),
        Node(package="nav2_lifecycle_manager", executable="lifecycle_manager",
             name="lifecycle_manager_navigation", output="screen",
             parameters=[sim_time, {"autostart": True, "bond_timeout": 0.0,
                                    "node_names": ["controller_server", "smoother_server",
                                                   "planner_server", "behavior_server",
                                                   "bt_navigator", "waypoint_follower",
                                                   "velocity_smoother"]}]),
    ]

    rviz = Node(
        package="rviz2", executable="rviz2", name="rviz2", output="screen",
        arguments=["-d", rviz_config], parameters=[sim_time],
        condition=IfCondition(use_rviz),
    )

    return LaunchDescription(
        declare + [simulation, map_server, amcl, lifecycle_localization, slam_toolbox]
        + nav_nodes + [rviz]
    )
