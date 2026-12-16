from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():

    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                FindPackageShare('nav2_bringup'),
                'launch',
                'bringup_launch.py'
            ])
        ),
        launch_arguments={
            'map': '/home/noha/mini_car/maps/mini_car_map.yaml',
            'params_file': PathJoinSubstitution([
            FindPackageShare('robot_description'),
            'config',
            'nav2_params.yaml'
        ]),
        'use_sim_time': 'True',
        'slam': 'False',
        'use_composition': 'False'
    }.items()
    )

    return LaunchDescription([
        nav2_launch
    ])
