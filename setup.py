from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'ur_circle_motion'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='User',
    maintainer_email='user@example.com',
    description='ROS2 node to move a UR5e robot arm in continuous circular motion',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'ur_circle_motion = ur_circle_motion.ur_circle_motion:main',
            'ur_circle_motion_moveit = ur_circle_motion.ur_circle_motion_moveit:main',
        ],
    },
)
