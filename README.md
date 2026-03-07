# Crater Simulation

This is a ROS 2 Jazzy workspace to simulate a Mars rover for the European Rover Challenge (ERC) using Gazebo.

## Prerequisites & Installation

This project is built and tested with **ROS 2 Jazzy**.

You will need the `leo_simulator` packages installed on your system. You can install the binaries via `apt`:

```bash
sudo apt update
sudo apt install ros-jazzy-leo-simulator
```

Make sure that you also have the necessary packages cloned in the `src/` directory of your workspace (such as `leo_simulator-ros2`, which is a work in progress).

Before building, you should also install any remaining dependencies specified in the packages' `package.xml` files using `rosdep`:

```bash
# Initialize rosdep (only needed once per machine)
sudo rosdep init
rosdep update
rosdep install --from-paths src --ignore-src -r -y
```

## Building the Workspace

Once your dependencies are installed, you can build the workspace using `colcon`. Navigate to the root of the workspace (where the `src/` directory is located) and run:

```bash
colcon build --symlink-install
```

After a successful build, source the newly built workspace:

```bash
source install/setup.bash
```

## Running the Simulation

The main entry point for the simulation is the `rover.launch.py` launch file in the `crater_bringup` package.

To start the Gazebo simulator, robot state publisher, bridge, and RViz, simply run:

```bash
ros2 launch crater_bringup rover.launch.py
```

### Running without RViz

By default, the launch file opens RViz for visualization. If you prefer to run the simulation without RViz, you can pass the `rviz:=false` argument:

```bash
ros2 launch crater_bringup rover.launch.py rviz:=false
```

## Customization (Work in Progress)

### Changing the Map

Currently, map switching is a work in progress. To change the environment, you must manually edit the launch file located at `src/crater_gazebo/crater_bringup/launch/rover.launch.py`. You will need to change the hardcoded world file `marsyard.sdf` to another `.sdf` map. In a future update, this will be made into a launch argument parameter.

### Changing the Robot Model (URDF/SDF)

The rover model is also a work in progress. The current SDF and configuration files are located under:

```
src/crater_gazebo/crater_description/models/rover/
```

When the new custom rover model is complete, it will replace these files in the `models/rover/` directory. For now, you can modify `model.sdf` or `model.config` in that directory if you need to make changes.
