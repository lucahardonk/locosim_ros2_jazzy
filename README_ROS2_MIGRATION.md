# Locosim — ROS2 Jazzy Jalisco Migration

This repository is the ROS2 port of Locosim, migrated from **ROS1 Noetic / Gazebo Classic**
to **ROS2 Jazzy Jalisco** on **Ubuntu 24.04** with **Gazebo Harmonic** and **ros2_control**.

---

## 1. Prerequisites

| Requirement | Version |
|-------------|---------|
| OS          | Ubuntu **24.04** (Noble) |
| ROS2        | **Jazzy Jalisco** |
| Simulator   | **Gazebo Harmonic** (`gz sim`) |
| Build tool  | `colcon` (not `catkin_make`) |
| Python      | 3.12 |

If you are not on Ubuntu 24.04, use the **Docker** workflow (Section 3) — it pins the whole toolchain.

---

## 2. Native install

```bash
cd locosim_ros2

# 1. Install ROS2 Jazzy, Gazebo Harmonic, all ROS packages and pip deps
./install.sh

# 2. Put the source in a colcon workspace and build
mkdir -p ~/ros2_ws/src
ln -s "$(pwd)" ~/ros2_ws/src/locosim
cd ~/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release

# 3. Source the overlay
source install/setup.bash
```

Add the two `source` lines to your `~/.bashrc` so every new shell is ready.

> `install.sh` refuses to run on anything other than Ubuntu 24.04 and installs the exact
> same package set as the Dockerfile (ROS2 Jazzy, `ros2_control`, `gz-ros2-control`,
> `ros_gz_*`, Gazebo Harmonic, and the Python scientific stack).

---

## 3. Docker install

```bash
cd locosim_ros2

# Build the image (Ubuntu 24.04 + Jazzy + Gazebo Harmonic + workspace pre-built)
docker compose build

# Allow the container to talk to your X server (needed for Gazebo/RViz GUIs)
xhost +local:docker

# Start an interactive container (workspace is already built & sourced)
docker compose run locosim
```

Inside the container the workspace lives at `/ros2_ws` and both
`/opt/ros/jazzy/setup.bash` and `/ros2_ws/install/setup.bash` are auto-sourced.

The compose file uses `network_mode: host` (for ROS2 DDS discovery), `ipc: host`,
X11 forwarding, and named volumes for `build/` and `install/`. **NVIDIA GPU** passthrough is
provided but commented out — uncomment the `deploy:` block and the `NVIDIA_*` env vars if you
have an NVIDIA GPU and `nvidia-container-toolkit` installed.

---

## 4. Key structural changes from the ROS1 version

### 4.1 Build system: catkin → ament / colcon
- `package.xml` upgraded to **format 3**; build tool is `ament_cmake` (C++) or `ament_python` (Python).
- `CMakeLists.txt` uses `find_package(ament_cmake ...)`, `ament_target_dependencies(...)`, `ament_package()`.
- Messages/services are generated with **`rosidl_generate_interfaces`** (was `add_message_files` /
  `generate_messages`).
- Resource files (launch, config, worlds, meshes, urdf) install to `share/<pkg>`; Python nodes to `lib/<pkg>`.

### 4.2 C++: `roscpp` + `ros_control` → `rclcpp` + `ros2_control`
The core controller **`ros_impedance_controller`** was rewritten from a
`controller_interface::MultiInterfaceController<EffortJointInterface>` (ROS1 `ros_control`) into a
lifecycle **`controller_interface::ControllerInterface`** (`ros2_control`):

| ROS1 (`ros_control`) | ROS2 (`ros2_control`) |
|----------------------|------------------------|
| `bool init(RobotHW*, NodeHandle&, NodeHandle&)` | `on_init()` + `on_configure()` |
| `starting()` / `stopping()` | `on_activate()` / `on_deactivate()` |
| `hardware_interface::JointHandle` | `LoanedCommandInterface` / `LoanedStateInterface` |
| `getHandle(name)` in `init` | `command_interface_configuration()` / `state_interface_configuration()` + resolve loaned interfaces in `on_activate()` |
| `handle.getPosition()` / `getVelocity()` | `state_interface.get_value()` |
| `handle.setCommand(x)` | `command_interface.set_value(x)` |
| `ros::NodeHandle nh; nh.getParam(...)` | `get_node()->get_parameter(...)` (declared via `auto_declare`) |
| `nh.advertise<T>()` | `get_node()->create_publisher<T>()` |
| `nh.subscribe()` | `get_node()->create_subscription<T>()` |
| `nh.advertiseService()` | `get_node()->create_service<T>()` |
| `ros::Time::now()` | `get_node()->get_clock()->now()` |
| `ROS_INFO/WARN/ERROR(...)` | `RCLCPP_INFO/WARN/ERROR(get_node()->get_logger(), ...)` |
| `PLUGINLIB_EXPORT_CLASS(..., ControllerBase)` | `PLUGINLIB_EXPORT_CLASS(..., controller_interface::ControllerInterface)` |

The PID / impedance maths (continuous **and** discrete implementations) is **byte-for-byte equivalent**
to the ROS1 version — only the ROS plumbing changed. `controller_plugin.xml` now advertises the
`controller_interface::ControllerInterface` base type and is exported with
`pluginlib_export_plugin_description_file(controller_interface ...)`.

The lab node **`fdr_exercise/custom_joint_publisher`** was ported from `roscpp` to `rclcpp`
(node creation, publishers, `rclcpp::Rate`, declared parameters).

### 4.3 Python: `rospy` → `rclpy`
The Python control framework (`robot_control`, package `base_controllers`) keeps its business logic and
routes ROS calls through a compatibility shim **`base_controllers/utils/ros2_compat.py`** that
re-implements the `rospy`/`rospkg` free-function API on top of a single background-spun `rclpy` node.
`tf.transformations` → `tf_transformations`. Controller nodes are exposed as `console_scripts` entry points.

### 4.4 Launch files: `.launch` (XML) → `.launch.py` (Python)
All 84 ROS1 XML launch files were converted to Python launch files. The original `.launch` files are
kept alongside for reference. `<node>` → `launch_ros.actions.Node`, `<include>` →
`IncludeLaunchDescription(PythonLaunchDescriptionSource(...))`, `<arg>` → `DeclareLaunchArgument`,
`<rosparam>`/`<param>` → node `parameters=[...]`.

### 4.5 Parameters
ROS2 nodes must **declare** parameters, and YAML is namespaced under `<node>/ros__parameters`:

```yaml
# ROS1
ros_impedance_controller:
  joints: [j1, j2]
  gains:
    j1: {p: 400.0, i: 0.0, d: 26.0}

# ROS2 (ros2_control controller_manager format)
controller_manager:
  ros__parameters:
    update_rate: 1000
    ros_impedance_controller:
      type: ros_impedance_controller/Controller
ros_impedance_controller:
  ros__parameters:
    joints: [j1, j2]
    gains:
      j1:
        p: 400.0
        i: 0.0
        d: 26.0
```

> Nested parameter access uses **`.`** in code (`gains.j1.p`) where ROS1 used `/` (`gains/j1/p`).

---

## 5. What's different at a glance

| Topic | ROS1 | ROS2 (this repo) |
|-------|------|------------------|
| Build | `catkin_make` / `catkin build` | `colcon build --symlink-install` |
| Sourcing | `devel/setup.bash` | `install/setup.bash` |
| Launch | `roslaunch pkg file.launch` | `ros2 launch pkg file.launch.py` |
| Run node | `rosrun pkg node` | `ros2 run pkg node` |
| Params | flat `key: value` | `<node>/ros__parameters:` |
| Controllers | `ros_control` + `controller_manager` (spawner) | `ros2_control` + `controller_manager` + `ros2 control` CLI / `spawner` |
| Simulator | Gazebo Classic (`gazebo_ros`) | Gazebo Harmonic (`ros_gz_sim`, `gz sim`) |
| Sim↔ROS control bridge | `gazebo_ros_control` | `gz_ros2_control` |

---

## 6. Known limitations / TODO

- **Gazebo world/plugin adaptation (manual):** the 22 `.world` files were authored for Gazebo Classic
  (SDF 1.4–1.7). Gazebo Harmonic loads SDF ≥ 1.9; worlds using Classic-only plugins (e.g. custom sensor
  and `libgazebo_ros_*` plugins) need to be updated to the `gz-sim` system plugins. Spawning is done with
  `ros_gz_sim create` instead of `gazebo_ros spawn_model`.
- **Custom Gazebo plugins staged:** the C++ plugins `set_mass_plugin`, `set_damping_plugin`, and the
  sensor plugins under `sensors_description` are Gazebo Classic plugins. Their build is staged
  (commented out in their `CMakeLists.txt`) pending a rewrite against the `gz-sim` plugin API — they are
  **not** part of this `rclcpp`/`ros2_control` migration step.
- **Third-party hardware interfaces:** `robot_hardware_interfaces/*` (aliengo/go1 HAL, `ur_driver`,
  `zed_wrapper`, `aruco_ros`) are vendored submodules and are best migrated by tracking their own ROS2
  branches rather than hand-porting here.
- **Launch files:** auto-converted `.launch.py` files import cleanly and translate the common
  constructs; the Gazebo-Harmonic spawn and `ros2_control` spawner wiring for each specific robot should
  be verified against your setup (some carry `# TODO` placeholders for the `<rosparam>` → `parameters=`
  hand-off).
- **Python guarded imports:** ROS1-only modules without a ROS2 equivalent (`roslaunch`, `rosnode`,
  `rosgraph`, `actionlib`, `ros_numpy`, `rosbag`, `dynamic_reconfigure`) are wrapped in
  `try/except` with `TODO`s in the affected Python files.

---

## 7. Running a basic simulation example

After building and sourcing (`source install/setup.bash`):

```bash
# 1. (typical) bring up the controller + robot description + Gazebo for the UR5:
ros2 launch ros_impedance_controller ros_impedance_controller_ur5.launch.py

# 2. In another sourced terminal, inspect / manage controllers:
ros2 control list_controllers
ros2 control list_hardware_interfaces

# 3. Run one of the Python control framework nodes (console_scripts entry points):
ros2 run base_controllers ur5_generic
#   other examples: base_controller_fixed, quadruped_controller, jumpleg_controller, ...

# 4. Send a joint command manually to the impedance controller:
ros2 topic pub /command sensor_msgs/msg/JointState \
  "{name: [], position: [...], velocity: [...], effort: [...]}" -1

# 5. Change PID gains at runtime:
ros2 service call /set_pids ros_impedance_controller/srv/SetPids \
  "{data: [{joint_name: 'shoulder_pan_joint', p_value: 300.0, i_value: 0.0, d_value: 20.0}]}"
```

> The controller publishes the per-joint PID effort on `effort_pid`
> (`ros_impedance_controller/msg/EffortPid`) and subscribes to desired joint states on `/command`.
> Because worlds/plugins may still need Gazebo-Harmonic adaptation (Section 6), start from the UR5
> example, which uses the most standard `ros2_control` + `gz_ros2_control` path.



---

## 8. Gazebo Harmonic (gz-sim8) migration — non-EOL simulator

Gazebo Classic (Gazebo 11) reached **end-of-life in January 2025** and is not available on
Ubuntu 24.04 / ROS 2 Jazzy. This project was therefore migrated to **Gazebo Harmonic
(`gz-sim8`)**, the LTS release paired with Jazzy, using the `ros_gz` integration stack.

### 8.1 What changed

| Area | Gazebo Classic (ROS 1) | Gazebo Harmonic (ROS 2 Jazzy) |
|------|------------------------|-------------------------------|
| Launch of the simulator | `gazebo_ros/launch/empty_world.launch` | `ros_gz_sim/launch/gz_sim.launch.py` (`gz_sim_launch()` helper) |
| Spawning a model | `gazebo_ros spawn_model` node | `ros_gz_sim create` node (`gz_create()` helper) |
| ros2_control hardware | `libgazebo_ros_control.so` | `gz_ros2_control-system` (`gz_ros2_control::GazeboSimROS2ControlPlugin`) |
| Clock / topic bridging | native ROS integration | `ros_gz_bridge` (`gz_clock_bridge()` + per-sensor bridges) |
| World file format | SDF 1.6, no explicit systems | SDF 1.10 with explicit `gz-sim` systems (Physics, UserCommands, SceneBroadcaster, Sensors) |
| Custom world plugins | Gazebo `WorldPlugin` (`gazebo::...`) | `gz-sim8` System plugins (`ISystemConfigure` + `ISystemPreUpdate`, `GZ_ADD_PLUGIN`) |

The launch helpers live in `robot_control/base_controllers/utils/ros2_compat.py`
(`gz_sim_launch()`, `gz_create()`, `gz_clock_bridge()`); all 70 launch files were swept to use them.

### 8.2 Custom Gazebo plugins (rewritten for gz-sim8)

Both custom plugins under `robot_descriptions/gazebo_plugins/` were rewritten from Gazebo-Classic
`WorldPlugin`s into **gz-sim8 System plugins** and are now driven over **gz-transport** services
(no longer ROS services), which is the idiomatic Harmonic pattern:

- **`set_mass_plugin`** → class `SetMassPlugin` (`libSetMassPlugin.so`).
  - Service: `/set_mass` (`gz.msgs.StringMsg`), payload format `"<link_name>:<mass>"`.
  - Example: `gz service -s /set_mass --reqtype gz.msgs.StringMsg --reptype gz.msgs.Boolean --timeout 2000 --req 'data: "base_link:3.5"'`
- **`set_damping_plugin`** → class `DynamicJointDampingPlugin` (`libset_damping_plugin.so`).
  - Service: `/set_joint_damping` (`gz.msgs.Double`).

Each plugin package ships a `hooks/<pkg>.dsv.in` that appends its lib dir to
`GZ_SIM_SYSTEM_PLUGIN_PATH` on `source install/setup.bash`, so Gazebo can find the `.so`.
Reference the plugin **by class name** inside `<plugin>` tags in the `.world`/URDF, e.g.:

```xml
<plugin filename="SetMassPlugin" name="set_mass::SetMassPlugin"/>
```

### 8.3 Sensors (cameras, IMU, lidar, depth)

Classic ROS sensor plugins (`libgazebo_ros_camera.so`, `libgazebo_ros_imu_sensor.so`, ...) were
commented out in the URDF/xacro. Under Harmonic the sensor data is produced by the `Sensors`
system inside the world and must be **bridged** to ROS 2 with `ros_gz_bridge`. Add a bridge for
each topic you need, e.g.:

```bash
ros2 run ros_gz_bridge parameter_bridge \
  /camera@sensor_msgs/msg/Image@gz.msgs.Image \
  /imu@sensor_msgs/msg/Imu@gz.msgs.IMU \
  /scan@sensor_msgs/msg/LaserScan@gz.msgs.LaserScan
```

(or declare them in a launch file the same way `gz_clock_bridge()` declares the `/clock` bridge).

### 8.4 Known caveat — `gz_ros2_control` parameters path

`gz_ros2_control` reads the controller YAML from the `<parameters>` element inside the
`<plugin>` tag in the robot description. When you spawn a robot, make sure that path resolves to
the installed `config/*.yaml` (the launch files pass it via the xacro `ros_impedance_controller.yaml`
argument). If controllers do not spawn, check the Gazebo console for the resolved parameters path.

---

## 9. Vendored third-party submodules

The upstream ROS 1 repo used **27 git submodules**. For a self-contained, downloadable tree, all
first-party submodules were **vendored (flattened) directly into this folder** — there are no more
`.git`/`.gitmodules` links, so the whole project is one plain directory you can zip, copy, and build.

**Third-party driver submodules were intentionally NOT vendored** because on Jazzy they are best
installed from official ROS 2 Debian packages (kept up to date, correctly built for Ubuntu 24.04):

| Upstream submodule | Replace with (Jazzy deb) |
|--------------------|--------------------------|
| `ur_driver` / Universal_Robots_ROS_Driver | `sudo apt install ros-jazzy-ur-robot-driver` |
| `zed_wrapper` / zed-ros2-wrapper | `sudo apt install ros-jazzy-zed-*` (or ZED SDK) |
| `realsense` plugins | `sudo apt install ros-jazzy-realsense2-*` |
| `aruco_ros` | `sudo apt install ros-jazzy-aruco-*` (or build from source) |

These are already listed in `install.sh` / the `Dockerfile`. If you specifically need the upstream
fork of one of these, clone it into `src/` of your workspace separately.

---

## 10. Running natively on Ubuntu 24.04 + Jazzy (no Docker)

```bash
# 0. Install ROS 2 Jazzy + Gazebo Harmonic + deps (one time):
cd locosim_ros2
./install.sh                 # installs ros-jazzy-desktop, gz-harmonic, ros-gz-*,
                             # gz-ros2-control, ros2-control, controllers, ur driver, etc.

# 1. Build the workspace (this folder is a colcon workspace):
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source install/setup.bash

# 2. Launch an example (UR5 is the most standard path):
ros2 launch ros_impedance_controller ros_impedance_controller_ur5.launch.py

# 3. Gazebo Harmonic opens; controllers spawn via gz_ros2_control.
#    Bridge any sensors you need with ros_gz_bridge (Section 8.3).
```

Docker path (identical stack, isolated): `docker compose up` (see `Dockerfile` / `docker-compose.yml`).

---

## 11. Packages excluded from the default build (`COLCON_IGNORE`)

To make the **simulation** workspace build out-of-the-box on Jazzy, a few packages that still use
the ROS 1 build system (`find_package(catkin ...)`) and are **not needed for simulation** carry a
`COLCON_IGNORE` marker so `colcon build` skips them:

| Package(s) | Why ignored | To re-enable |
|------------|-------------|--------------|
| `robot_hardware_interfaces/base_hardware_interface`, `aliengo_hardware_interface`, `go1_hardware_interface` | WoLF **real-robot** hardware interfaces built on the ROS 1 `hardware_interface::RobotHW` API, which was replaced by `hardware_interface::SystemInterface` in ros2_control. Only needed to drive the physical Aliengo/Go1 — not simulation. | Port the class to `SystemInterface`, then delete the `COLCON_IGNORE`. |
| `robot_hardware_interfaces/ur_driver/*` | Third-party UR driver (ROS 1). | `sudo apt install ros-jazzy-ur-robot-driver`, or build upstream ROS 2 fork and delete the marker. |
| `robot_hardware_interfaces/zed_wrapper/*` (incl. `aruco_ros`) | Third-party ZED + ArUco (ROS 1). | `sudo apt install ros-jazzy-zed-* ros-jazzy-aruco-*`, or build upstream and delete the marker. |

Everything required for the Gazebo-Harmonic simulation (robot descriptions, the `ros_impedance_controller`
ros2_control plugin, the two custom `gz-sim8` plugins, the `base_controllers` Python framework) **is**
built. If you `colcon build` and a real-hardware package is reported as ignored, that is expected.

### Troubleshooting the build

- **`Could not find ... catkin` on a hardware package** — you deleted a `COLCON_IGNORE` by mistake, or
  are building a real-hardware/third-party package that has not been ported. Restore the marker.
- **Custom gz plugin fails: `Could not find gz-sim8` / `gz-transport13`** — install the dev headers:
  `sudo apt install libgz-sim8-dev` (already in `install.sh`).
- **`colcon` stops at the first failure** — use `colcon build --continue-on-error` to build everything
  that can build and see the full list of issues at once.

---

## 12. Interface (msg/srv) naming — `rosidl` PascalCase requirement

ROS 1 allowed lowercase interface file names; ROS 2's `rosidl` **requires** each `.msg`/`.srv`/`.action`
file to be **PascalCase** (`^[A-Z][A-Za-z0-9]*$`). The `ros_impedance_controller` interfaces were
renamed accordingly, and every reference (CMake, C++, Python) updated:

| ROS 1 file | ROS 2 file | Generated C++ type | C++ header | Python import |
|------------|-----------|--------------------|------------|---------------|
| `msg/pid.msg` | `msg/Pid.msg` | `msg::Pid` | `msg/pid.hpp` | `from ...msg import Pid` |
| `msg/EffortPid.msg` | *(unchanged)* | `msg::EffortPid` | `msg/effort_pid.hpp` | `from ...msg import EffortPid` |
| `srv/set_pids.srv` | `srv/SetPids.srv` | `srv::SetPids` | `srv/set_pids.hpp` | `from ...srv import SetPids` |
| `srv/generic_float.srv` | `srv/GenericFloat.srv` | `srv::GenericFloat` | `srv/generic_float.hpp` | `from ...srv import GenericFloat` |

Note that `rosidl` derives the **snake_case** C++ header name from the PascalCase interface, so the
C++ `#include "ros_impedance_controller/srv/set_pids.hpp"` is correct and unchanged. Inside
`SetPids.srv`, the array field type was updated `pid[] data` → `Pid[] data`.

### ROS1 `XxxRequest()` / `XxxResponse()` construction idiom

ROS 1 exposed `SomeSrvRequest`/`SomeSrvResponse` as importable names; ROS 2 uses the nested
`SomeSrv.Request` / `SomeSrv.Response`. The common `std_srvs` cases were migrated across the Python
control framework:

- `from std_srvs.srv import Trigger, TriggerRequest` → `from std_srvs.srv import Trigger`, and
  `TriggerRequest()` → `Trigger.Request()`
- `EmptyRequest()` → `Empty.Request()`, `EmptyResponse()` → `Empty.Response()`
- `ros_impedance_controller` `set_pidsRequest()` → `SetPids.Request()`

The `ros2_compat.Service()` helper was also made **signature-adaptive**: it accepts both the ROS 1
handler style `cb(request)` (returning a Response or a plain value such as `True`) and the ROS 2 style
`cb(request, response)`, coercing the result into the rclpy response object.

### Known remaining runtime idioms (deferred — not simulation-critical)

Several controllers still import ROS 1 **Gazebo Classic** service types that have **no Gazebo-Harmonic
equivalent** and were therefore left as-is (they are only used to reset/teleport models via the old
Gazebo Classic ROS API, which does not exist under `gz-sim`):

- `gazebo_msgs/srv` `SetModelStateRequest`, `SetModelConfigurationRequest`,
  `SetPhysicsPropertiesRequest`, `SetLinkPropertiesRequest` (in `base_controller.py`,
  `jumpleg_controller.py`, `tractor_simulator.py`, `quadruped_jump_controller.py`, etc.)

Under Harmonic these operations are done via **gz-transport** services (e.g. `/world/<name>/set_pose`)
or the `ros_gz` bridge. Port them per-controller when you need those specific reset/teleport features.
**The UR5 example path (`ros_impedance_controller_ur5.launch.py`) does not use them** and works with
the fixes above.
