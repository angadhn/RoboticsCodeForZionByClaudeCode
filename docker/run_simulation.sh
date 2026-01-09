#!/bin/bash
# UR5e Circle Motion - Simulation Runner
# This script starts URSim and ROS2 containers for testing

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=========================================="
echo "  UR5e Circle Motion - Docker Simulation"
echo "=========================================="

# Check Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "ERROR: Docker is not running. Please start Docker Desktop first."
    exit 1
fi

# Function to show help
show_help() {
    echo "Usage: $0 [command]"
    echo ""
    echo "Commands:"
    echo "  start     - Start URSim and ROS2 containers"
    echo "  stop      - Stop all containers"
    echo "  shell     - Open a shell in the ROS2 container"
    echo "  build     - Build the ROS2 workspace"
    echo "  run       - Run the circle motion node"
    echo "  logs      - Show container logs"
    echo "  status    - Show container status"
    echo ""
}

# Start containers
start_containers() {
    echo "Starting URSim and ROS2 containers..."
    docker compose up -d

    echo ""
    echo "Containers started! URSim is initializing..."
    echo ""
    echo "Access URSim via:"
    echo "  - Web browser: http://localhost:6080 (noVNC)"
    echo "  - VNC client: localhost:5900"
    echo ""
    echo "Wait ~30 seconds for URSim to fully start, then:"
    echo "  1. In URSim web interface, click 'Power On' then 'Start'"
    echo "  2. Run: $0 build"
    echo "  3. Run: $0 run"
}

# Stop containers
stop_containers() {
    echo "Stopping containers..."
    docker compose down
    echo "Containers stopped."
}

# Open shell in ROS2 container
open_shell() {
    echo "Opening shell in ROS2 container..."
    docker compose exec ros2 bash
}

# Build ROS2 workspace
build_workspace() {
    echo "Building ROS2 workspace..."
    docker compose exec ros2 bash -c "
        source /opt/ros/humble/setup.bash
        cd /workspace
        colcon build --packages-select ur_circle_motion
        echo 'Build complete!'
    "
}

# Run the circle motion node
run_circle_motion() {
    echo "Starting circle motion..."
    echo "Press Ctrl+C to stop the robot"
    echo ""

    docker compose exec ros2 bash -c "
        source /opt/ros/humble/setup.bash
        source /workspace/install/setup.bash

        echo 'Launching UR driver...'
        ros2 launch ur_robot_driver ur_control.launch.py \
            ur_type:=ur5e \
            robot_ip:=ursim \
            launch_rviz:=false &

        sleep 10

        echo 'Starting circle motion node...'
        ros2 run ur_circle_motion ur_circle_motion
    "
}

# Show logs
show_logs() {
    docker compose logs -f
}

# Show status
show_status() {
    docker compose ps
}

# Main command handler
case "${1:-help}" in
    start)
        start_containers
        ;;
    stop)
        stop_containers
        ;;
    shell)
        open_shell
        ;;
    build)
        build_workspace
        ;;
    run)
        run_circle_motion
        ;;
    logs)
        show_logs
        ;;
    status)
        show_status
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        echo "Unknown command: $1"
        show_help
        exit 1
        ;;
esac
