cmake_minimum_required(VERSION 3.8)
project(ros_arm_moveit_config)

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(moveit_ros_planning_interface REQUIRED)

add_executable(move_to_target src/move_to_target.cpp)
ament_target_dependencies(move_to_target rclcpp moveit_ros_planning_interface)
target_compile_features(move_to_target PUBLIC cxx_std_17)

install(TARGETS move_to_target DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY config launch DESTINATION share/${PROJECT_NAME})
install(FILES .setup_assistant DESTINATION share/${PROJECT_NAME})
ament_package()
