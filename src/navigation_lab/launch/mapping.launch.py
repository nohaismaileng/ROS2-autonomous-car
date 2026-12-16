"""Build a map: Gazebo + slam_toolbox + RViz.  Drive with the keyboard, then save the map.

    ros2 launch navigation_lab mapping.launch.py
    ros2 run teleop_twist_keyboard teleop_twist_keyboard          # 2nd terminal; drive slowly
    ros2 run nav2_map_server map_saver_cli -f ~/my_lab_map        # 3rd terminal, when finished

Then navigate with it:
    ros2 launch navigation_lab navigation.launch.py map:=$HOME/my_lab_map.yaml
(note: a map built by SLAM has its origin where you started, which is also the spawn point (0,0),
 so the AMCL initial pose in nav2_params.yaml (0,0,0) is still right.)
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    nav_pkg = get_package_share_directory("navigation_lab")
    desc_pkg = get_package_share_directory("robot_description")

    gui = LaunchConfiguration("gui")
    use_rviz = LaunchConfiguration("rviz")

    simulation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(desc_pkg, "launch", "gazebo_gz.launch.py")),
        launch_arguments={"gui": gui}.items(),
    )

    slam = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(PathJoinSubstitution(
            [FindPackageShare("slam_toolbox"), "launch", "online_async_launch.py"])),
        launch_arguments={
            "use_sim_time": "true",
            "slam_params_file": os.path.join(nav_pkg, "config", "mapper_params.yaml"),
        }.items(),
    )

    rviz = Node(
        package="rviz2", executable="rviz2", name="rviz2", output="screen",
        arguments=["-d", os.path.join(desc_pkg, "rviz", "nav2.rviz")],
        parameters=[{"use_sim_time": True}],
        condition=IfCondition(use_rviz),
    )

    return LaunchDescription([
        DeclareLaunchArgument("gui", default_value="true"),
        DeclareLaunchArgument("rviz", default_value="true"),
        simulation, slam, rviz,
    ])
