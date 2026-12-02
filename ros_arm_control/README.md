# ros_arm 4축 ros2_control 실습

`ros_arm/urdf/ros_arm.urdf`의 네 관절을 `joint_trajectory_controller`로
제어합니다. `so101_arm_control`의 URDF 제어 태그 생성, 컨트롤러 설정,
`FollowJointTrajectory` 포즈 클라이언트 구성을 4축 로봇에 맞게 적용했습니다.

## 빌드

ROS 2 Jazzy 기준입니다. `ros_arm`과 `ros2_controllers`, `joint_trajectory_controller`,
`joint_state_broadcaster`, `controller_manager`가 필요합니다.
Gazebo 실습에는 `ros_gz_sim`, `ros_gz_bridge`, `gz_ros2_control`도 필요합니다.

```bash
cd ~/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build --packages-up-to ros_arm_control
source install/setup.bash
```

## 1. 모의 하드웨어에서 실행

첫 터미널:

```bash
ros2 launch ros_arm_control mock.launch.py
```

둘째 터미널에서도 `source ~/ros2_ws/install/setup.bash` 후:

```bash
ros2 service call /controller_manager/list_controllers controller_manager_msgs/srv/ListControllers '{}'
ros2 run ros_arm_control poses ready
ros2 run ros_arm_control poses demo
ros2 run ros_arm_control poses joint 0.2 0.3 -0.4 0.1 --duration 3
ros2 topic echo /joint_states
```

관절 순서는 `base_shoulder`, `shoulder_arm1`, `arm1_arm2`,
`arn2_end_arm`입니다. 모든 목표값의 단위는 라디안이며 범위는 ±π/2입니다.
`demo`는 home → ready → left → right → home 순서로 이동합니다.
모의 하드웨어는 명령 위치를 상태로 되돌려 주므로 실물 서보는 움직이지 않습니다.

## 2. Gazebo에서 실행

```bash
ros2 launch ros_arm_control gazebo.launch.py
```

다른 터미널에서 위와 같은 `poses` 명령을 사용할 수 있습니다. Gazebo에서는
`gz_ros2_control`이 로봇 관절의 상태를 읽고 위치 명령을 적용합니다.
원본 CAD URDF의 질량은 링크당 `1e-9 kg`이고 충돌 메쉬가 여러 개 겹칩니다.
Gazebo 실행 시에만 시각 메쉬를 유지하면서 질량과 충돌 형상을 교육용 값으로
단순화합니다. 따라서 이 모델의 물리 거동은 실물과 동일하지 않습니다.

## 구성 살펴보기

- `model.py`: 원본 URDF에 네 관절의 position 명령 및 position/velocity 상태 인터페이스를 추가합니다.
- `config/controllers.yaml`: joint state broadcaster와 arm trajectory controller를 정의합니다.
- `launch/mock.launch.py`: 모의 하드웨어와 controller manager를 실행합니다.
- `launch/gazebo.launch.py`: Gazebo 모델을 생성하고 Gazebo용 controller manager를 실행합니다.
- `poses.py`: FollowJointTrajectory 액션으로 예제 포즈 또는 직접 입력한 각도를 보냅니다.

기존 `ros_arm` Arduino 스케치는 시리얼 명령을 받지만 관절 위치 피드백을
제공하지 않습니다. 이 패키지는 해당 스케치를 하드웨어 인터페이스로 연결하지
않으며, 실제 로봇에는 위치 피드백과 보정값을 갖춘 별도 하드웨어 플러그인이
필요합니다. 기존 `ros_arm`의 `/joint_states` 시리얼 브리지와 이 패키지의
joint state broadcaster를 동시에 실행하지 마세요.
