#!/bin/bash
# =============================================================================
# Locosim ROS2 native install script
# Target: Ubuntu 24.04 (Noble) + ROS2 Jazzy Jalisco + Gazebo Harmonic
# =============================================================================
set -e

RED='\033[0;31m'; GREEN='\033[1;32m'; YELLOW='\033[1;33m'; CYAN='\033[0;36m'; NC='\033[0m'
info()  { echo -e "${CYAN}[INFO]${NC} $*"; }
ok()    { echo -e "${GREEN}[ OK ]${NC} $*"; }
warn()  { echo -e "${YELLOW}[WARN]${NC} $*"; }
err()   { echo -e "${RED}[FAIL]${NC} $*" >&2; }

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# ----------------------------------------------------------------------------
# 0. Verify Ubuntu 24.04
# ----------------------------------------------------------------------------
if ! command -v lsb_release >/dev/null 2>&1; then
    sudo apt-get update && sudo apt-get install -y lsb-release
fi
UBUNTU_VERSION="$(lsb_release -rs || echo unknown)"
UBUNTU_CODENAME="$(lsb_release -cs || echo unknown)"
if [ "$UBUNTU_VERSION" != "24.04" ]; then
    err "This script targets Ubuntu 24.04 (Noble). Detected: ${UBUNTU_VERSION} (${UBUNTU_CODENAME})."
    err "Aborting. Use the Docker workflow (docker compose build) on other distros."
    exit 1
fi
ok "Ubuntu 24.04 detected."

export DEBIAN_FRONTEND=noninteractive
export ROS_DISTRO=jazzy
export GZ_VERSION=harmonic

# ----------------------------------------------------------------------------
# 1. Locale
# ----------------------------------------------------------------------------
info "Configuring locale..."
sudo apt-get update
sudo apt-get install -y locales curl gnupg lsb-release software-properties-common
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8

# ----------------------------------------------------------------------------
# 2. ROS2 Jazzy apt repository + key
# ----------------------------------------------------------------------------
info "Adding ROS2 Jazzy apt repository..."
sudo add-apt-repository -y universe
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key \
    -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] \
http://packages.ros.org/ros2/ubuntu $(lsb_release -cs) main" \
    | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null

# ----------------------------------------------------------------------------
# 3. Gazebo Harmonic apt repository + key
# ----------------------------------------------------------------------------
info "Adding Gazebo Harmonic apt repository..."
sudo curl https://packages.osrfoundation.org/gazebo.gpg \
    --output /usr/share/keyrings/pkgs-osrf-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/pkgs-osrf-archive-keyring.gpg] \
http://packages.osrfoundation.org/gazebo/ubuntu-stable $(lsb_release -cs) main" \
    | sudo tee /etc/apt/sources.list.d/gazebo-stable.list > /dev/null

# ----------------------------------------------------------------------------
# 4. Install ROS2 + Gazebo + dependencies
# ----------------------------------------------------------------------------
info "Installing ROS2 Jazzy, Gazebo Harmonic and dependencies (this can take a while)..."
sudo apt-get update
sudo apt-get install -y \
    ros-jazzy-desktop \
    ros-jazzy-ros2-control \
    ros-jazzy-ros2-controllers \
    ros-jazzy-controller-manager \
    ros-jazzy-gz-ros2-control \
    ros-jazzy-ros-gz-sim \
    ros-jazzy-ros-gz-bridge \
    ros-jazzy-ros-gz-interfaces \
    ros-jazzy-xacro \
    ros-jazzy-robot-state-publisher \
    ros-jazzy-joint-state-publisher \
    ros-jazzy-joint-state-publisher-gui \
    ros-jazzy-rviz2 \
    ros-jazzy-tf2-ros \
    ros-jazzy-tf2-tools \
    ros-jazzy-tf-transformations \
    ros-jazzy-realtime-tools \
    ros-jazzy-nav-msgs \
    ros-jazzy-geometry-msgs \
    ros-jazzy-sensor-msgs \
    ros-jazzy-control-msgs \
    ros-jazzy-trajectory-msgs \
    ros-jazzy-visualization-msgs \
    gz-harmonic \
    libgz-sim8-dev \
    libeigen3-dev \
    python3-colcon-common-extensions \
    python3-rosdep \
    python3-pip \
    python3-numpy \
    python3-scipy \
    python3-matplotlib \
    python3-transforms3d \
    python3-pin \
    build-essential \
    git

# ----------------------------------------------------------------------------
# 5. Python (pip) dependencies
# ----------------------------------------------------------------------------
info "Installing pip dependencies..."
# Ubuntu 24.04 uses a PEP 668 externally-managed Python environment.
pip3 install --no-cache-dir --break-system-packages \
    eigenpy \
    quadprog \
    osqp \
    cvxpy \
    transforms3d || warn "Some pip packages failed to install; review the output above."

# ----------------------------------------------------------------------------
# 6. rosdep
# ----------------------------------------------------------------------------
info "Running rosdep..."
source /opt/ros/jazzy/setup.bash
sudo rosdep init 2>/dev/null || warn "rosdep already initialized."
rosdep update
rosdep install --from-paths "${SCRIPT_DIR}" --ignore-src -r -y || \
    warn "rosdep install reported unresolved dependencies (often the bundled third-party submodules) — review above."

# ----------------------------------------------------------------------------
# 7. Build instructions
# ----------------------------------------------------------------------------
ok "Dependencies installed."
echo ""
echo -e "${CYAN}=====================================================================${NC}"
echo -e "${GREEN} Next steps — build the workspace with colcon:${NC}"
echo -e "${CYAN}=====================================================================${NC}"
cat <<EOF

  # Create/enter a colcon workspace and symlink this source tree, e.g.:
  mkdir -p ~/ros2_ws/src
  ln -s ${SCRIPT_DIR} ~/ros2_ws/src/locosim
  cd ~/ros2_ws

  source /opt/ros/jazzy/setup.bash
  colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release

  # Source the freshly built overlay:
  source install/setup.bash

  # (add to ~/.bashrc to persist)
  echo 'source /opt/ros/jazzy/setup.bash'          >> ~/.bashrc
  echo 'source ~/ros2_ws/install/setup.bash'       >> ~/.bashrc

EOF
ok "Native install script finished."
