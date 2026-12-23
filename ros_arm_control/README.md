# ros_arm ros2_control 실습

`ros_arm`의 4개 관절을 `joint_trajectory_controller`로 제어합니다.
`ros_arm`의 원본 모델에서 만든 일반 URDF 두 개에 `ros2_control` 태그를
직접 넣었습니다. xacro나 모델 생성용 Python 코드는 사용하지 않습니다.
런치는 Gazebo용과 실제 Arduino 서보용으로 하나씩 있습니다.

## 준비

ROS 2 Jazzy, `ros_arm`, `ros2_controllers`, `controller_manager`,
`joint_trajectory_controller`, `joint_state_broadcaster`가 필요합니다.
Gazebo에는 `ros_gz_sim`, `ros_gz_bridge`, `gz_ros2_control`도 필요합니다.
실제 로봇에는 `python3-serial`과 `ros_arm/arduino/ros_control/ros_control.ino`를
업로드한 Arduino가 필요합니다.

```bash
source /opt/ros/jazzy/setup.bash
cd ~/ros2_ws
colcon build --packages-up-to ros_arm_control
source install/setup.bash
```

## Gazebo

```bash
ros2 launch ros_arm_control gazebo.launch.py
```

Gazebo 런치는 `urdf/ros_arm.gazebo.urdf`를 사용합니다. 원본 CAD 모델의
충돌 메시와 극히 작은 질량 때문에 이 URDF에는 단순한 충돌 형상과 질량을
넣었습니다. `@CONTROLLERS_FILE@` 표시는 런치가 설치된 설정 파일 경로로
바꿉니다. `ros_arm` 원본 URDF 파일은 수정하지 않았습니다.

## 실제 로봇

```bash
ros2 launch ros_arm_control real.launch.py port:=/dev/ttyUSB0
```

`port`는 Arduino가 연결된 시리얼 장치로 바꿀 수 있습니다. Arduino와 ROS
프로세스가 같은 컴퓨터에 연결되어 있어야 합니다. 이 런치는
`urdf/ros_arm.real.urdf`를 사용합니다.
`mock_components/GenericSystem`이 관절 명령을 상태로 되돌리고,
`serial_bridge`가 해당 관절 상태를 Arduino 명령 `a...b...c...d...e`로
전송합니다. Arduino 스케치는 실제 관절 위치를 돌려주지 않으므로 `/joint_states`는
측정값이 아닌 명령값입니다. 실물의 위치 피드백이나 폐회로 제어가 필요하면
센서와 별도의 ros2_control 하드웨어 인터페이스가 필요합니다.

관절 0 rad는 서보 90도에 대응하고, ±π/2 rad는 0~180도에 대응합니다.
서보의 방향과 기구학적 영점은 조립 상태에 따라 확인하고 보정해야 합니다.
기존 `ros_arm`의 `ros_arm_control` 실행 파일은 함께 실행하지 마세요.

## 관절 명령 보내기

다른 터미널에서 `source ~/ros2_ws/install/setup.bash`를 실행한 후:

```bash
ros2 run ros_arm_control pose ready
```

`pose.py`는 `joint_trajectory_controller`에 3초짜리 관절 목표를 하나
보내는 간단한 예제입니다. 명령을 보낸 뒤에도 실행 상태를 유지하므로
`rqt_graph`에서 `/ros_arm_pose`와 컨트롤러의 토픽 연결을 볼 수 있습니다.
종료할 때는 Ctrl+C를 누르세요. 다른 자세를 보내려면 다시 실행합니다:

```bash
ros2 run ros_arm_control pose home
```

원하는 각도를 직접 보내려면:

```bash
ros2 topic pub --once /arm_controller/joint_trajectory \
  trajectory_msgs/msg/JointTrajectory \
  '{joint_names: [base_shoulder, shoulder_arm1, arm1_arm2, arn2_end_arm], points: [{positions: [0.0, 0.2, -0.2, 0.0], time_from_start: {sec: 3}}]}'
```

각도 단위는 라디안이고 위 명령은 3초 동안 지정한 관절 위치로 이동합니다.
실제 로봇에서 처음 시험할 때는 로봇이 걸리지 않는 작은 각도를 사용하세요.
