#include <exception>
#include <iostream>
#include <memory>
#include <string>
#include <thread>
#include <vector>

#include <moveit/move_group_interface/move_group_interface.hpp>
#include <rclcpp/rclcpp.hpp>

int main(int argc, char** argv)
{
  rclcpp::init(argc, argv);
  if ((argc != 6 || std::string(argv[1]) != "joint") &&
      (argc != 5 || std::string(argv[1]) != "position")) {
    std::cerr << "Usage: move_to_target joint <base> <shoulder> <elbow> <wrist>\n"
                 "       move_to_target position <x> <y> <z>\n"
                 "Angles are radians; positions are metres in base_sub_assembly.\n";
    rclcpp::shutdown();
    return 2;
  }

  std::vector<double> values;
  try {
    for (int i = 2; i < argc; ++i) {
      const std::string input(argv[i]);
      std::size_t end = 0;
      const double value = std::stod(input, &end);
      if (end != input.size()) throw std::invalid_argument("invalid number");
      values.push_back(value);
    }
  } catch (const std::exception& error) {
    std::cerr << "Invalid target: " << error.what() << '\n';
    rclcpp::shutdown();
    return 2;
  }

  auto node = std::make_shared<rclcpp::Node>("ros_arm_move_to_target");
  rclcpp::executors::SingleThreadedExecutor executor;
  executor.add_node(node);
  std::thread spinner([&executor] { executor.spin(); });

  int result = 1;
  try {
    moveit::planning_interface::MoveGroupInterface arm(node, "arm");
    arm.setPlanningTime(5.0);
    arm.setMaxVelocityScalingFactor(0.3);
    arm.setMaxAccelerationScalingFactor(0.3);

    bool valid_target = false;
    if (std::string(argv[1]) == "joint") {
      valid_target = arm.setJointValueTarget(values);
    } else {
      arm.setPoseReferenceFrame("base_sub_assembly");
      valid_target = arm.setPositionTarget(values[0], values[1], values[2],
                                           "end_arm_sub_assembly");
    }

    if (valid_target) {
      moveit::planning_interface::MoveGroupInterface::Plan plan;
      if (arm.plan(plan) == moveit::core::MoveItErrorCode::SUCCESS &&
          arm.execute(plan) == moveit::core::MoveItErrorCode::SUCCESS) {
        result = 0;
      } else {
        RCLCPP_ERROR(node->get_logger(), "Planning or execution failed");
      }
    } else {
      RCLCPP_ERROR(node->get_logger(), "Target is outside joint limits or IK failed");
    }
  } catch (const std::exception& error) {
    RCLCPP_ERROR(node->get_logger(), "%s", error.what());
  }

  executor.cancel();
  spinner.join();
  rclcpp::shutdown();
  return result;
}
