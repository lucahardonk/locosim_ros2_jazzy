# =============================================================================
# Locosim ROS2 — Ubuntu 24.04 + ROS2 Jazzy Jalisco + Gazebo Harmonic
# =============================================================================
FROM ubuntu:24.04

ARG DEBIAN_FRONTEND=noninteractive
ENV ROS_DISTRO=jazzy
ENV GZ_VERSION=harmonic
ENV LANG=en_US.UTF-8

# ----------------------------------------------------------------------------
# Locale
# ----------------------------------------------------------------------------
RUN apt-get update && apt-get install -y locales \
    && locale-gen en_US en_US.UTF-8 \
    && update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8

# ----------------------------------------------------------------------------
# ROS2 Jazzy apt repository
# ----------------------------------------------------------------------------
RUN apt-get update && apt-get install -y software-properties-common curl gnupg lsb-release \
    && add-apt-repository universe \
    && curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key \
       -o /usr/share/keyrings/ros-archive-keyring.gpg \
    && echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] \
       http://packages.ros.org/ros2/ubuntu $(lsb_release -cs) main" \
       > /etc/apt/sources.list.d/ros2.list

# ----------------------------------------------------------------------------
# Gazebo Harmonic apt repository
# ----------------------------------------------------------------------------
RUN curl https://packages.osrfoundation.org/gazebo.gpg \
       --output /usr/share/keyrings/pkgs-osrf-archive-keyring.gpg \
    && echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/pkgs-osrf-archive-keyring.gpg] \
       http://packages.osrfoundation.org/gazebo/ubuntu-stable $(lsb_release -cs) main" \
       > /etc/apt/sources.list.d/gazebo-stable.list

# ----------------------------------------------------------------------------
# ROS2 + Gazebo + build/runtime dependencies
# ----------------------------------------------------------------------------
RUN apt-get update && apt-get install -y \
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
    git \
    && rm -rf /var/lib/apt/lists/*

# ----------------------------------------------------------------------------
# Python (pip) dependencies of the Locosim control framework
# Ubuntu 24.04 ships a PEP 668 "externally managed" Python; use --break-system-packages.
# ----------------------------------------------------------------------------
RUN pip3 install --no-cache-dir --break-system-packages \
    eigenpy \
    quadprog \
    osqp \
    cvxpy

# ----------------------------------------------------------------------------
# Copy the workspace source and build it
# ----------------------------------------------------------------------------
WORKDIR /ros2_ws
COPY . src/locosim

RUN /bin/bash -c "source /opt/ros/jazzy/setup.bash \
    && (rosdep init || true) && rosdep update \
    && rosdep install --from-paths src --ignore-src -r -y || true"

RUN /bin/bash -c "source /opt/ros/jazzy/setup.bash \
    && colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release"

# ----------------------------------------------------------------------------
# Environment sourcing
# ----------------------------------------------------------------------------
SHELL ["/bin/bash", "-c"]
RUN echo 'source /opt/ros/jazzy/setup.bash' >> ~/.bashrc \
    && echo '[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash' >> ~/.bashrc

CMD ["/bin/bash"]
