cmake_minimum_required(VERSION 3.8)
project(robot_description)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
# uncomment the following section in order to fill in
# further dependencies manually.
# find_package(<dependency> REQUIRED)
find_package(rclcpp REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(tf2 REQUIRED)
find_package(tf2_ros REQUIRED)  
find_package(nav_msgs REQUIRED)  


install(
  DIRECTORY urdf/
  DESTINATION share/${PROJECT_NAME}/urdf
)

install(
  DIRECTORY launch/
  DESTINATION share/${PROJECT_NAME}/launch
)

install(
  DIRECTORY worlds/
  DESTINATION share/${PROJECT_NAME}/worlds
)

install(
  DIRECTORY config/
  DESTINATION share/${PROJECT_NAME}/config
)

install(
  DIRECTORY rviz/
  DESTINATION share/${PROJECT_NAME}/rviz
)

add_executable(wheel_tf2_broadcaster src/rotate_wheels_tf.cpp)
ament_target_dependencies(
    wheel_tf2_broadcaster
    geometry_msgs
    rclcpp
    tf2
    tf2_ros
    
)
install(TARGETS
    wheel_tf2_broadcaster
    DESTINATION lib/${PROJECT_NAME})

    add_executable(tf_to_odom src/TF_to_odom.cpp)
    ament_target_dependencies(
      tf_to_odom
        geometry_msgs
        rclcpp
        tf2
        tf2_ros
        nav_msgs
        )
    install(TARGETS
      tf_to_odom
      DESTINATION lib/${PROJECT_NAME})


ament_package()
