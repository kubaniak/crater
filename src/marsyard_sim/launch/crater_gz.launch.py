from ament_index_python import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (
    IfElseSubstitution,
    LaunchConfiguration,
    PathJoinSubstitution,
)
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

import os

def generate_launch_description():
    # Setup project paths
    pkg_project_gazebo = get_package_share_directory("leo_gz_bringup")
    pkg_project_worlds = get_package_share_directory("leo_gz_worlds")

    # Declare all launch arguments
    declared_arguments = [
        DeclareLaunchArgument(
            "world_file",
            default_value="src/marsyard_sim/worlds/marsyard.world",
            description="Path to the world file",
        ),
        DeclareLaunchArgument("x", default_value="0.0"),
        DeclareLaunchArgument("y", default_value="0.0"),
        DeclareLaunchArgument("z", default_value="0.4"),
        DeclareLaunchArgument("yaw", default_value="0.0"),
        DeclareLaunchArgument("paused", default_value="false"),
        DeclareLaunchArgument("use_sim_time", default_value="true"),
        DeclareLaunchArgument("debug", default_value="false"),
        DeclareLaunchArgument("verbose", default_value="false"),
        DeclareLaunchArgument("run_gui", default_value="true"),
    ]

    # TODO: after done with rover_description uncomment this
    # Include the existing load.launch.py
    # load_launch = IncludeLaunchDescription(
    #     PythonLaunchDescriptionSource([
    #         PathJoinSubstitution([
    #             FindPackageShare("rover_description"),
    #             "launch",
    #             "load.launch.py"
    #         ])
    #     ])
    # )

    # Gzserver
    gzserver = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [FindPackageShare("ros_gz_sim"), "launch", "gz_sim.launch.py"]
            )
        ),
        launch_arguments={
            "gz_args": [
                "-s ",
                IfElseSubstitution(
                    LaunchConfiguration("paused"), if_value="", else_value="-r "
                ),
                IfElseSubstitution(
                    LaunchConfiguration("verbose"), if_value="-v4 ", else_value=""
                ),
                LaunchConfiguration("world_file"),
            ],
            "on_exit_shutdown": "true",
        }.items(),
    )

    # Gzclient
    gzclient = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [FindPackageShare("ros_gz_sim"), "launch", "gz_sim.launch.py"]
            )
        ),
        launch_arguments={
            "gz_args": [
                "-g ",
                IfElseSubstitution(
                    LaunchConfiguration("verbose"), if_value="-v4 ", else_value=""
                ),
            ],
        }.items(),
        condition=IfCondition(LaunchConfiguration("run_gui")),
    )
    
    # TODO: after done with rover_description uncomment this
    # Spawn robot model
    # spawn_robot = Node(
    #     package="ros_gz_sim",
    #     executable="create",
    #     arguments=[
    #         "-topic", "robot_description",  # Use the topic from load.launch.py
    #         "-name", "rover",
    #         "-x", LaunchConfiguration("x"),
    #         "-y", LaunchConfiguration("y"),
    #         "-z", LaunchConfiguration("z"),
    #         "-Y", LaunchConfiguration("yaw"),
    #     ],
    #     output="screen",
    # )

    # rover_tf_publisher = Node(
    #     package="rover_gazebo",
    #     executable="rover_tf_publisher",
    #     output="screen",
    # )

    # TODO: got to do rover_gz_bridge.yaml config correctly
    # # ros_gz_bridge config
    # ros_gz_bridge_config = PathJoinSubstitution([
    #     FindPackageShare("rover_gazebo"), "config", "rover_gz_bridge.yaml"
    # ])

    # ros_gz_bridge = IncludeLaunchDescription(
    #     PythonLaunchDescriptionSource(
    #         PathJoinSubstitution([
    #             FindPackageShare("ros_gz_bridge"), "launch", "ros_gz_bridge.launch.py"
    #         ])
    #     ),
    #     launch_arguments={
    #         "bridge_name": "ros_gz_bridge",
    #         "config_file": ros_gz_bridge_config,
    #     }.items(),
    # )



    # region Leo integration (working)
    robot_ns = DeclareLaunchArgument(
        "robot_ns",
        default_value="",
        description="Robot namespace",
    )

    spawn_robot = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_project_gazebo, "launch", "spawn_leo.launch.py")
        ),
        launch_arguments={"robot_ns": LaunchConfiguration("robot_ns")}.items(),
    )

    # Bridge ROS topics and Gazebo messages for establishing communication
    topic_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        name="clock_bridge",
        arguments=[
            "/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock",
        ],
        parameters=[
            {
                "qos_overrides./tf_static.publisher.durability": "transient_local",
            }
        ],
        output="screen",
    )
    # endregion Leo integration
    
    return LaunchDescription(
        declared_arguments
        + [
            # load_launch,
            robot_ns,
            gzserver,
            gzclient,
            spawn_robot,
            topic_bridge,
            # ros_gz_bridge,
            # rover_tf_publisher
        ]
    )