import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    navigation_dir = get_package_share_directory('navigation_lab')

    slam_params = os.path.join(
        navigation_dir,
        'config',
        'slam_params.yaml'
    )

    slam_node = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        output='screen',
        parameters=[
            slam_params,
            {'use_sim_time': True}
        ],
        remappings=[
            ('/clock', '/fast_clock')
        ]
    )

    return LaunchDescription([
        slam_node
    ])