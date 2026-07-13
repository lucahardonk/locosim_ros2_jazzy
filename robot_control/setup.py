from setuptools import find_packages, setup

# ROS2 migration: locosim's PYTHONPATH-based Python framework is packaged as an
# ament_python package named `base_controllers`. All `base_controllers.*` submodules
# are discovered with find_packages().
package_name = 'base_controllers'

setup(
    name=package_name,
    version='0.0.0',
    # include base_controllers and every base_controllers.* subpackage
    packages=find_packages(include=['base_controllers', 'base_controllers.*']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Michele Focchi',
    maintainer_email='michele.focchi@unitn.it',
    description='Locosim main Python control framework (rclpy).',
    license='BSD',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            # ROS2 migration: primary controller nodes exposed as executables.
            'ur5_generic = base_controllers.ur5_generic:main',
            'base_controller = base_controllers.base_controller:main',
            'base_controller_fixed = base_controllers.base_controller_fixed:main',
            'base_controller_mobile = base_controllers.base_controller_mobile:main',
            'quadruped_controller = base_controllers.quadruped_controller:main',
            'quadruped_jump_controller = base_controllers.quadruped_jump_controller:main',
            'jumpleg_controller = base_controllers.jumpleg_controller:main',
            'mantis_controller = base_controllers.mantis_controller:main',
            'mps_controller = base_controllers.mps_controller:main',
            'starbot_controller = base_controllers.starbot_controller:main',
            'swingup_controller = base_controllers.swingup_controller:main',
            'tractor_simulator = base_controllers.tractor_simulator:main',
            'limo_simulator = base_controllers.limo_simulator:main',
            'generic_simulator_fixed = base_controllers.generic_simulator_fixed:main',
            'generic_simulator_floating = base_controllers.generic_simulator_floating:main',
        ],
    },
)
