# URSim Docker Setup

This folder contains Docker configuration to run URSim (UR robot simulator) with ROS2.

## Prerequisites

1. **Install Docker Desktop for Mac**
   - Download from: https://www.docker.com/products/docker-desktop/
   - Install and start Docker Desktop
   - Ensure it's running (whale icon in menu bar)

## Quick Start

```bash
cd ur_circle_motion/docker

# 1. Start the simulation environment
./run_simulation.sh start

# 2. Wait ~30 seconds, then open URSim in browser
#    http://localhost:6080

# 3. In URSim web interface:
#    - Click the red "Power Off" button to power on
#    - Click "Start" to activate the robot
#    - The robot should show green "Running" status

# 4. Build the ROS2 package
./run_simulation.sh build

# 5. Run the circle motion
./run_simulation.sh run

# Press Ctrl+C to stop the motion
# Run ./run_simulation.sh stop to shut down containers
```

## Commands

| Command | Description |
|---------|-------------|
| `./run_simulation.sh start` | Start URSim and ROS2 containers |
| `./run_simulation.sh stop` | Stop all containers |
| `./run_simulation.sh build` | Build the ROS2 workspace |
| `./run_simulation.sh run` | Run the circle motion node |
| `./run_simulation.sh shell` | Open a bash shell in ROS2 container |
| `./run_simulation.sh logs` | View container logs |
| `./run_simulation.sh status` | Show container status |

## Accessing URSim

- **Web browser (easiest)**: http://localhost:6080
- **VNC client**: localhost:5900

## Troubleshooting

### "Docker is not running"
Start Docker Desktop from your Applications folder.

### URSim not responding
Wait 30-60 seconds after starting containers. URSim takes time to initialize.

### Connection refused to robot
Make sure you've powered on and started the robot in the URSim interface.

### Build errors
Open a shell and check for missing dependencies:
```bash
./run_simulation.sh shell
rosdep install --from-paths src --ignore-src -r -y
```
