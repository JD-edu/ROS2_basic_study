# ros_arm MoveIt 2 example

This package uses `ros_arm/urdf/ros_arm.urdf` and its installed meshes. It adds
mock `ros2_control` hardware for a self-contained MoveIt demo. It does **not**
drive physical servos.

```bash
cd ~/ros2_ws
colcon build --packages-up-to ros_arm_moveit_config
source install/setup.bash
ros2 launch ros_arm_moveit_config demo.launch.py
```

In RViz, select the `arm` planning group and use the position arrows of the
interactive marker, then click **Plan & Execute**. The four-axis arm cannot
track arbitrary end-effector orientation. `position_only_ik: true` enables
position goals, though a requested point still needs to be reachable and
collision-free. `home` is the stored zero-angle pose.

From another sourced terminal, send either a joint target (radians, in the
order base, shoulder, elbow, wrist) or a position-only target (metres, in
`base_sub_assembly`):

```bash
ros2 run ros_arm_moveit_config move_to_target joint 0 0 0 0
ros2 run ros_arm_moveit_config move_to_target position 0.03015 0.00419 0.2164
```

The position target corresponds approximately to a reachable joint pose
`(0, 0.2, 0, 0)`. The mock controller reports joint states and executes
trajectories, so RViz displays the planned motion.

The self-collision matrix was generated with MoveIt's `collisions_updater`
using 2,000 trials. It classified every nonadjacent link pair as `Never`;
the SRDF keeps those checks enabled as a conservative choice and disables
only adjacent pairs. The URDF's mesh collision geometry is detailed and
may make planning slow. The end-effector frame remains
`end_arm_sub_assembly`; adding a physical TCP requires a measured offset.
All four URDF joints are limited to ±90 degrees, matching the SG90 guidance.
