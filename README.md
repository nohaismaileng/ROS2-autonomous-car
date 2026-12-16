[README.md](https://github.com/user-attachments/files/36461361/README.md)
# Autonomous Mini Car

A simulated autonomous mobile robot that localizes itself on a map,
plans a path to a goal, and drives to that goal while avoiding
obstacles.

The project runs on **ROS 2 Jazzy** and **Gazebo Harmonic**. It uses
**SLAM Toolbox** for mapping, **AMCL** for localization, and **Nav2**
for autonomous navigation.

> **Current sensor status:** The robot uses a 360° LiDAR only. A camera
> has not been added yet. All mapping, localization, and
> obstacle-avoidance functions described here work without a camera.

------------------------------------------------------------------------

## Table of Contents

-   [Project Overview](#project-overview)
-   [System Architecture](#system-architecture)
-   [Workspace Packages](#workspace-packages)
-   [Robot Model](#robot-model)
-   [Camera Status](#camera-status)
-   [Simulation Environment](#simulation-environment)
-   [ROS 2 Topics](#ros-2-topics)
-   [Mapping and Localization](#mapping-and-localization)
-   [Navigation and Obstacle
    Avoidance](#navigation-and-obstacle-avoidance)
-   [Installation and Build](#installation-and-build)
-   [Running the Robot](#running-the-robot)
-   [Creating a New Map](#creating-a-new-map)
-   [Problems Solved](#problems-solved)
-   [Verification](#verification)
-   [Limitations](#limitations)
-   [Future Work](#future-work)

------------------------------------------------------------------------

## Project Overview

The robot can operate in two mapping modes:

1.  **Saved-map navigation:** The robot uses an existing map of the
    simulation environment and AMCL to estimate its position.
2.  **Live SLAM mapping:** SLAM Toolbox builds a map from LiDAR scans
    while the robot is driven using keyboard teleoperation.

A single launch command starts the simulator, localization, navigation,
and RViz. The user can then select a goal in RViz using **2D Goal Pose**
or send a goal from a terminal.

## System Architecture

The sensor and control data flow is:

1.  Gazebo simulates the robot, LiDAR, wheel motion, and environment.
2.  `ros_gz_bridge` transfers sensor data and simulation information
    between Gazebo and ROS 2.
3.  Localization estimates the robot's pose on the map.
4.  Nav2's planner calculates a path to the selected goal.
5.  The controller follows the path and generates velocity commands.
6.  The velocity smoother limits acceleration before commands are sent
    back to Gazebo.
7.  Gazebo applies the drive commands to the robot's wheels.

### Main navigation components

  -----------------------------------------------------------------------
  Component                           Responsibility
  ----------------------------------- -----------------------------------
  Gazebo Harmonic                     Simulates the robot and laboratory
                                      world

  LiDAR                               Provides 360° laser scans

  `ros_gz_bridge`                     Bridges Gazebo topics to and from
                                      ROS 2

  Map server                          Provides the saved map

  AMCL                                Estimates the robot's position on
                                      the map

  Costmaps                            Represent walls and obstacles for
                                      navigation

  NavFn planner                       Calculates a global path using A\*

  Regulated Pure Pursuit              Follows the planned path

  Velocity smoother                   Limits acceleration and smooths
                                      velocity commands

  RViz                                Displays the map, robot, and
                                      navigation goal
  -----------------------------------------------------------------------

## Workspace Packages

The workspace contains five packages. Two are used to run the current
system:

  -----------------------------------------------------------------------
  Package                             Contents
  ----------------------------------- -----------------------------------
  `robot_description`                 Robot model, Gazebo worlds, and
                                      simulation launch file

  `navigation_lab`                    Maps, SLAM and Nav2 settings, and
                                      mapping/navigation launch files

  `robot_control`                     Left over from an earlier
                                      development stage; not launched

  `def_controller`                    Left over from an earlier
                                      development stage; not launched

  `mini_car`                          Left over from an earlier
                                      development stage; not launched
  -----------------------------------------------------------------------

## Robot Model

The robot is a **differential-drive platform**. Two driven wheels
control its movement by rotating at different speeds, while two
low-friction casters (front and rear) support the chassis.

The model is defined in `mobile_robot.urdf` inside the
`robot_description` package.

### Robot specifications

  -----------------------------------------------------------------------
  Part                                Specification
  ----------------------------------- -----------------------------------
  Chassis                             2.0 × 1.0 × 0.5 m, 5 kg

  Drive wheels                        Radius: 0.4 m; width: 0.2 m;
                                      separation: 1.2 m

  Casters                             Front and rear; radius: 0.2 m

  LiDAR                               360°; 720 samples; range: 0.12--10
                                      m; 10 Hz; mounted 0.9 m above the
                                      floor

  IMU                                 50 Hz; published on `/imu`, but not
                                      currently used by navigation

  Odometry                            50 Hz, provided by Gazebo's
                                      DiffDrive plugin

  Camera                              Not added yet
  -----------------------------------------------------------------------

### Differential-drive wheel speed

For a forward speed (v), turning rate (`\omega`{=tex}), wheel radius
(r), and wheel separation (L), the wheel angular velocities are:

\[ `\omega`{=tex}\_R = `\frac{v + \frac{L}{2}\omega}{r}`{=tex} \]

\[ `\omega`{=tex}\_L = `\frac{v - \frac{L}{2}\omega}{r}`{=tex} \]

At the cruising speed of **0.5 m/s** in a straight line, each wheel
rotates at **1.25 rad/s**.

## Camera Status

The camera is not included in the current version:

-   The robot model has no camera link or sensor.
-   No camera image topic is bridged to ROS 2.
-   Navigation does not depend on a camera because Nav2 and SLAM Toolbox
    use LiDAR scans, odometry, and transforms.

Without a camera, the robot has no visual perception: it cannot
recognize objects visually, read signs, or stream video.

### Planned camera integration

Adding a camera later requires these changes:

1.  Add a camera link and fixed joint to the URDF.
2.  Add a Gazebo camera sensor to the link. The world already loads the
    required Sensors plugin.
3.  Bridge the image and camera-info topics in `gazebo_gz.launch.py`.
4.  Add an Image display to the RViz configuration.

## Simulation Environment

The test world is `robotics_lab.sdf`. It contains a walled room, three
boxes, and one barrier. All obstacles are taller than the LiDAR's 0.9 m
scanning height, allowing the robot to detect them.

The robot starts at the centre of a **12 × 10 m** laboratory.

### Environment objects

  Object         Dimensions / Description
  -------------- --------------------------
  Laboratory     12 × 10 m
  Box 1          1.5 × 0.8 m
  Box 2          1.2 × 1.2 m
  Box 3          0.8 × 1.5 m
  Barrier        3 m long
  Entrance       2 m wide
  Example goal   (4, 3)

## ROS 2 Topics

The Gazebo--ROS 2 bridge passes the following topics:

  -----------------------------------------------------------------------
  Topic                   Direction               Purpose
  ----------------------- ----------------------- -----------------------
  `/scan`                 Gazebo → ROS 2          LiDAR data for mapping,
                                                  AMCL, and costmaps

  `/odom`                 Gazebo → ROS 2          Robot odometry

  `/tf`                   Gazebo → ROS 2          Coordinate transforms

  `/joint_states`         Gazebo → ROS 2          Wheel rotation display

  `/imu`                  Gazebo → ROS 2          IMU data; published but
                                                  not currently used

  `/clock`                Gazebo → ROS 2          Shared simulation time

  `/cmd_vel`              ROS 2 → Gazebo          Robot drive commands
  -----------------------------------------------------------------------

## Mapping and Localization

The robot supports saved-map navigation and live mapping with SLAM.

### 1. Saved map

The default map covers the laboratory at **5 cm per cell**, with a
resolution of **264 × 224 cells**.

The script `make_map_from_sdf.py` generates the map directly from the
Gazebo world file. Therefore, the walls and obstacles match their
simulated positions. This map was generated from the world description,
not recorded by driving the robot.

### 2. SLAM Toolbox

SLAM Toolbox builds a map from LiDAR scans while the robot is driven
using keyboard teleoperation.

It matches each new scan with previous scans and performs loop closure
when the robot returns to a previously visited location.

SLAM settings described in the project:

-   Map resolution: 5 cm per cell.
-   A scan is added after 0.2 m of travel or 0.2 rad of rotation.

### 3. AMCL

When using a saved map, AMCL estimates the robot's pose on that map.

-   Particle count: 500--2,000.
-   Up to 120 LiDAR beams are compared with the map per scan.
-   Initial pose: `(0, 0, 0)`, corresponding to the robot's spawn point.
-   No manual initial pose estimate is required for this configured
    starting position.

## Navigation and Obstacle Avoidance

Nav2 plans a global path using **A**\* through the NavFn planner. The
Regulated Pure Pursuit controller follows the path and slows down on
tight curves.

### Navigation parameters

  Setting                                Value
  -------------------------------------- ----------------------------------------------
  Global planner                         NavFn with A\*; unknown space is not allowed
  Path follower                          Regulated Pure Pursuit at 20 Hz
  Cruising speed                         0.5 m/s
  Turn-in-place speed                    0.6 rad/s
  Goal tolerance                         0.3 m and 0.3 rad
  Robot footprint                        2.1 × 1.5 m, including a 5 cm margin
  Local costmap                          6 × 6 m around the robot, updated at 5 Hz
  Inflation radius                       1.2 m
  Collision prediction horizon           1.5 s
  Velocity smoother acceleration limit   1.0 m/s²

### Three levels of obstacle avoidance

1.  **Planning:** The global costmap combines the saved map with live
    LiDAR data. The planner can route around obstacles detected by the
    LiDAR.
2.  **Driving:** The controller checks for possible collisions up to 1.5
    seconds ahead and stops if a collision is predicted.
3.  **Recovery:** If the robot gets stuck, Nav2 can clear its costmaps,
    spin, wait, or back up before trying again.

A velocity smoother limits acceleration to **1.0 m/s²** before velocity
commands reach the wheels.

## Installation and Build

The project requires ROS 2 Jazzy and Gazebo Harmonic.

### Install dependencies

``` bash
sudo apt update

sudo apt install \
  ros-jazzy-navigation2 \
  ros-jazzy-nav2-bringup \
  ros-jazzy-slam-toolbox \
  ros-jazzy-ros-gz \
  ros-jazzy-teleop-twist-keyboard
```

### Build the workspace

The report's workspace path is `~/mini_car_fixed/mini_car`. If your
workspace is in a different location, replace this path with your actual
workspace path.

``` bash
cd ~/mini_car_fixed/mini_car

colcon build --symlink-install

source install/setup.bash
```

## Running the Robot

After building the workspace, source the ROS 2 and workspace setup files
in the terminal:

``` bash
source /opt/ros/jazzy/setup.bash
source ~/mini_car_fixed/mini_car/install/setup.bash
```

Launch the complete navigation system:

``` bash
ros2 launch navigation_lab navigation.launch.py
```

Wait until **`Managed nodes are active`** appears twice. Then select
**2D Goal Pose** in RViz and click the desired destination on the map.

### Launch options

The launch file supports these options:

  Option                  Purpose
  ----------------------- -----------------------------------------
  `gui:=false`            Run Gazebo without its graphical window
  `rviz:=false`           Disable RViz
  `slam:=true`            Use live SLAM mapping
  `map:=/path/map.yaml`   Specify a map YAML file

Example:

``` bash
ros2 launch navigation_lab navigation.launch.py gui:=false
```

## Creating a New Map

Run each command in a separate terminal.

**Terminal 1 --- Start mapping:**

``` bash
ros2 launch navigation_lab mapping.launch.py
```

**Terminal 2 --- Start keyboard teleoperation:**

``` bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

Use the keyboard to drive the robot around the environment so SLAM
Toolbox can build the map.

**Terminal 3 --- Save the map:**

``` bash
ros2 run nav2_map_server map_saver_cli -f ~/my_lab_map
```

The map will be saved using the supplied file prefix.

## Problems Solved

Most navigation problems came from the robot model and map configuration
rather than Nav2 itself.

  -----------------------------------------------------------------------
  Problem                 Effect                  Fix
  ----------------------- ----------------------- -----------------------
  Wheel axle was 0.8 m    SLAM maps became        Moved the axle onto
  ahead of `base_link`    smeared and AMCL        `base_link` and added a
                          drifted during turns    second caster

  LiDAR was below the     The robot detected its  Raised the LiDAR above
  wheel tops and had a    own wheels as obstacles the wheels and widened
  160° field of view                              its field of view to
                                                  360°

  Saved maps did not      Localization was        Generated a new map
  match the laboratory    unreliable              from the world file

  Launch file started a   Nav2 failed to start    Replaced it with a
  route server missing                            launch file using
  from Jazzy                                      Jazzy-supported nodes

  Robot footprint did not The wheels could hit    Widened the footprint
  cover the wheels        obstacles               to 1.5 m

  Ground plane was        Simulation required     Defined the ground
  downloaded at every     internet access         plane inside the world
  launch                                          file
  -----------------------------------------------------------------------

## Verification

The workspace build and map have been checked. Measured driving results
from live runs still need to be added.

  -----------------------------------------------------------------------
  Check                               Result
  ----------------------------------- -----------------------------------
  Workspace build (27 November 2026)  All five packages built without
                                      errors

  Map against world                   Regenerating the map from the world
                                      gives an identical file

  Free space for the robot            All areas with 0.75 m clearance are
                                      connected, including the start and
                                      example goal `(4, 3)`
  -----------------------------------------------------------------------

### Live-run results to add

-   [ ] Number of goals sent and reached.
-   [ ] Final position error and travel time for each goal.
-   [ ] Screenshots of Gazebo, the RViz path, and a map created using
    SLAM.

## Limitations

-   **No camera:** The robot has no visual perception in the current
    version.
-   **Simulation only:** The workspace does not contain drivers for
    physical hardware.
-   **Single LiDAR plane:** Objects lower than 0.9 m may pass under the
    LiDAR beam and remain undetected.
-   **Static world:** The laboratory contains no moving obstacles, so
    dynamic-obstacle avoidance has not been tested.
-   **Wheel odometry only:** IMU data is published, but it is not fused
    into the pose estimate.

## Future Work

1.  Add a camera to the robot model and bridge its images to ROS 2.
2.  Use camera images for object detection.
3.  Fuse IMU data with wheel odometry.
4.  Test the robot with moving and low-height obstacles.
5.  Transfer the software from simulation to a physical robot.

------------------------------------------------------------------------

## Project Status

The current implementation demonstrates simulated mapping, localization,
path planning, and LiDAR-based obstacle avoidance using ROS 2 Jazzy,
Gazebo Harmonic, SLAM Toolbox, AMCL, and Nav2.

**The camera and physical-robot deployment are planned future
improvements, not implemented features.**
