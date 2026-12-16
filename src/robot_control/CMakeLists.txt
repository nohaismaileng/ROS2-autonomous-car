cmake_minimum_required(VERSION 3.8)
project(robot_control)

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
find_package(geometry_msgs REQUIRED)
find_package(std_msgs REQUIRED)
find_package(rclcpp REQUIRED)
find_package(tf2 REQUIRED)
find_package(tf2_ros REQUIRED)
find_package(nav_msgs REQUIRED)

add_executable(differential_drive src/differential_drive.cpp)
ament_target_dependencies(
    differential_drive
    geometry_msgs
    std_msgs
    rclcpp
    tf2
    tf2_ros
    nav_msgs

)
install(TARGETS
    differential_drive
    DESTINATION lib/${PROJECT_NAME})  


ament_package()
