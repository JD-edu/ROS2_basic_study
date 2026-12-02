"""Attach a ros2_control system to the existing ros_arm URDF."""

from xml.etree import ElementTree as ET


ARM_JOINTS = ('base_shoulder', 'shoulder_arm1', 'arm1_arm2', 'arn2_end_arm')
JOINT_LIMIT = 1.5707963267948966


def controlled_urdf(source: str, backend: str, controllers_yaml: str = '') -> str:
    if backend not in ('mock', 'gazebo'):
        raise ValueError(f'Unknown backend: {backend}')
    root = ET.fromstring(source)
    if root.tag != 'robot' or root.find('ros2_control') is not None:
        raise ValueError('Expected a robot URDF without ros2_control')
    joints = {joint.get('name'): joint for joint in root.findall('joint')}
    missing = set(ARM_JOINTS) - joints.keys()
    if missing:
        raise ValueError(f'Arm joints missing from URDF: {sorted(missing)}')

    if backend == 'gazebo':
        # The CAD export uses 1e-9 kg inertias and dozens of overlapping
        # collision meshes per link. DART's contact solver aborts on them.
        # Keep the visual meshes, but use teaching-scale mass and collision.
        for link in root.findall('link'):
            for collision in link.findall('collision'):
                link.remove(collision)
            inertial = link.find('inertial')
            if inertial is not None:
                inertial.find('mass').set(
                    'value', '1.0' if link.get('name') == 'base_sub_assembly' else '0.1')
                inertia = inertial.find('inertia')
                for axis in ('ixx', 'iyy', 'izz'):
                    inertia.set(axis, '0.0001')
            collision = ET.SubElement(link, 'collision', {
                'name': f"{link.get('name')}_teaching_collision",
            })
            geometry = ET.SubElement(collision, 'geometry')
            if link.get('name') == 'base_sub_assembly':
                ET.SubElement(collision, 'origin', {'xyz': '0 0 -0.01'})
                ET.SubElement(geometry, 'box', {'size': '0.08 0.08 0.02'})
            else:
                ET.SubElement(geometry, 'sphere', {'radius': '0.008'})

    control = ET.SubElement(root, 'ros2_control', {
        'name': 'RosArmSystem', 'type': 'system',
    })
    hardware = ET.SubElement(control, 'hardware')
    plugin = ('mock_components/GenericSystem' if backend == 'mock'
              else 'gz_ros2_control/GazeboSimSystem')
    ET.SubElement(hardware, 'plugin').text = plugin
    for name in ARM_JOINTS:
        joint = ET.SubElement(control, 'joint', {'name': name})
        ET.SubElement(joint, 'command_interface', {'name': 'position'})
        position = ET.SubElement(joint, 'state_interface', {'name': 'position'})
        ET.SubElement(position, 'param', {'name': 'initial_value'}).text = '0.0'
        ET.SubElement(joint, 'state_interface', {'name': 'velocity'})

    if backend == 'gazebo':
        gazebo = ET.SubElement(root, 'gazebo')
        gz_plugin = ET.SubElement(gazebo, 'plugin', {
            'filename': 'libgz_ros2_control-system.so',
            'name': 'gz_ros2_control::GazeboSimROS2ControlPlugin',
        })
        ET.SubElement(gz_plugin, 'parameters').text = controllers_yaml
    return ET.tostring(root, encoding='unicode')
