import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import GroupAction, IncludeLaunchDescription
from launch_ros.actions import SetRemap
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():

    nav2_dir = get_package_share_directory('nav2_bringup')
    navigation_dir = get_package_share_directory('navigation_lab')

    params_file = os.path.join(
        navigation_dir,
        'config',
        'robotics_lab_nav2.yaml'
    )

    map_file = os.path.join(
        navigation_dir,
        'maps',
        'robotics_lab_map.yaml'
    )

    localization_launch = os.path.join(
        nav2_dir,
        'launch',
        'localization_launch.py'
    )

    navigation_launch = os.path.join(
        navigation_dir,
        'launch',
        'navigation_no_docking_launch.py'
    )

    localization = GroupAction(
        actions=[
            SetRemap(src='/clock', dst='/fast_clock'),

            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(localization_launch),
                launch_arguments={
                    'map': map_file,
                    'params_file': params_file,
                    'use_sim_time': 'True',
                    'autostart': 'True',
                    'use_composition': 'False',
                }.items()
            ),
        ]
    )

    navigation = GroupAction(
        actions=[
            SetRemap(src='/clock', dst='/fast_clock'),

            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(navigation_launch),
                launch_arguments={
                    'params_file': params_file,
                    'use_sim_time': 'True',
                    'autostart': 'True',
                    'use_composition': 'False',
                }.items()
            ),
        ]
    )

    return LaunchDescription([
        localization,
        navigation,
    ])
