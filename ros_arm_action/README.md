# ros_arm 액션 실습

`ros_arm` URDF의 4개 관절을 액션 목표로 움직이는 교육용 예제입니다. 서버가
`/joint_states`를 발행하므로 RViz에서 이동을 볼 수 있습니다. 시리얼 장치나
실제 로봇 하드웨어는 사용하지 않습니다.

## 빌드

```bash
cd ~/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build --packages-up-to ros_arm_action
source install/setup.bash
```

## 실행

첫 번째 터미널에서 서버, 로봇 모델, RViz를 함께 실행합니다.

```bash
source ~/ros2_ws/install/setup.bash
ros2 launch ros_arm_action demo.launch.py
```

두 번째 터미널에서 목표를 보냅니다. 클라이언트는 진행률을 출력하고 이동이
끝나면 결과를 받은 뒤 종료합니다.

```bash
source ~/ros2_ws/install/setup.bash
ros2 run ros_arm_action client ready
ros2 run ros_arm_action client left --duration 5
ros2 run ros_arm_action client home
ros2 run ros_arm_action client joint 0.2 0.3 -0.4 0.1 --duration 4
```

관절 순서는 `base_shoulder`, `shoulder_arm1`, `arm1_arm2`, `arn2_end_arm`입니다.
각도 단위는 라디안이고 각 관절 범위는 ±π/2입니다. `duration`은 초 단위이며
기본값은 3초입니다. 이동 중 새 목표를 보내면 거절됩니다.

## 액션 구조

- `ros_arm_action_interfaces/action/MoveArm.action`: 목표 각도 4개와 이동 시간,
  성공 여부, 진행률을 정의합니다.
- `server.py`: 목표를 받아 관절 위치를 조금씩 바꾸고 `/joint_states`를 발행합니다.
- `client.py`: 목표를 보내고 피드백 및 완료 결과를 기다립니다.
- `launch/demo.launch.py`: 액션 서버, `robot_state_publisher`, RViz를 실행합니다.

표준 ROS 2 명령으로도 목표를 보낼 수 있습니다.

```bash
ros2 action send_goal /move_arm ros_arm_action_interfaces/action/MoveArm \
  "{positions: [0.0, 0.35, -0.55, 0.2], duration: 3.0}" --feedback
```

이 서버의 `Target reached`는 시간에 따른 RViz 모의 이동 완료를 뜻합니다.
실제 모터의 도달 여부를 측정하는 피드백은 없습니다. 기존 `ros_arm`의
`display_launch.py`는 시리얼 연결 노드를 실행하므로 이 실습에는 사용하지 마세요.
