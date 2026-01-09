# UR5e Circle Motion - ROS2 Package

A ROS2 package for controlling a UR5e robotic arm to perform continuous circular motion.

**Prepared by:** Angadh Nanjangud
**For:** Zion Tse, Queen Mary University of London (QMUL)

---

## About This Project

This package provides two implementations for controlling a UR5e robot arm to execute circular motion patterns:

1. **Basic Implementation** (`ur_circle_motion.py`) - Direct joint trajectory control
2. **MoveIt2 Implementation** (`ur_circle_motion_moveit.py`) - Advanced path planning with inverse kinematics and collision avoidance

The circular motion is generated in the XZ plane (vertical circle) with configurable radius, speed, and center position.

---

## Prerequisites

- **ROS2 Humble** (assumed already installed)
- **Docker** (for simulation without a physical robot)
- **Git**

---

## Quick Start

### Option 1: Docker Simulation (Recommended for Testing)

This is the easiest way to test the code without a physical robot.

```bash
# Navigate to docker directory
cd docker/

# Start the simulation containers
./run_simulation.sh start

# Wait ~30 seconds, then open browser to: http://localhost:6080
# In URSim web interface:
#   1. Click the red "Power Off" button to power ON the robot
#   2. Click "Start" to activate

# Build the ROS2 package
./run_simulation.sh build

# Run the circle motion
./run_simulation.sh run
```

**Available Docker commands:**
```bash
./run_simulation.sh start   # Start containers
./run_simulation.sh stop    # Stop containers
./run_simulation.sh build   # Build workspace
./run_simulation.sh run     # Run circle motion
./run_simulation.sh shell   # Open bash in container
./run_simulation.sh logs    # View container logs
./run_simulation.sh status  # Show container status
```

### Option 2: With Physical UR5e Robot

Ensure your UR5e is connected and the UR robot driver is running.

```bash
# Build the package
colcon build --packages-select ur_circle_motion

# Source the workspace
source install/setup.bash

# Launch with default parameters
ros2 launch ur_circle_motion ur_circle_motion.launch.py

# Or with custom parameters
ros2 launch ur_circle_motion ur_circle_motion.launch.py \
    radius:=0.1 \
    speed:=0.05 \
    num_waypoints:=72
```

---

## Configurable Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `radius` | 0.05 m | Circle radius |
| `speed` | 0.1 m/s | Linear velocity |
| `num_waypoints` | 36 | Points per circle (36 = 10 degree increments) |
| `center_x` | 0.4 m | Circle center X coordinate |
| `center_y` | 0.0 m | Circle center Y coordinate |
| `center_z` | 0.4 m | Circle center Z coordinate |

---

## Project Structure

```
ur_circle_motion/
├── ur_circle_motion/                 # Main Python package
│   ├── __init__.py                  # Package initialization
│   ├── ur_circle_motion.py          # Basic joint trajectory implementation
│   └── ur_circle_motion_moveit.py   # MoveIt2-based implementation
├── launch/
│   └── ur_circle_motion.launch.py   # ROS2 launch file
├── docker/                           # Docker simulation environment
│   ├── Dockerfile.ros2              # Docker image definition
│   ├── docker-compose.yml           # Container orchestration
│   ├── run_simulation.sh            # Helper script
│   └── README.md                    # Docker-specific instructions
├── resource/
│   └── ur_circle_motion             # ROS2 resource marker
├── setup.py                         # Package configuration
├── setup.cfg                        # Setup configuration
└── package.xml                      # ROS2 package metadata
```

---

## Claude Code Setup (Beginner Guide)

[Claude Code](https://docs.anthropic.com/en/docs/claude-code) is an AI-powered coding assistant that runs in your terminal. It can help you understand, modify, and debug this robotics code.

### What is Claude Code?

Claude Code is a command-line tool that lets you interact with Claude AI directly in your terminal. You can ask it to:
- Explain code
- Debug issues
- Modify files
- Run commands
- Answer questions about the codebase

### Installation by Operating System

#### macOS

```bash
# Install via Homebrew
brew install claude-code

# Or via npm (requires Node.js)
npm install -g @anthropic-ai/claude-code
```

#### Linux (Ubuntu/Debian)

```bash
# Ensure Node.js is installed (v18+)
# If not installed:
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs

# Install Claude Code
npm install -g @anthropic-ai/claude-code
```

#### Windows

Windows users should use WSL2 (Windows Subsystem for Linux):

```powershell
# 1. Open PowerShell as Administrator and install WSL2
wsl --install

# 2. Restart your computer

# 3. Open Ubuntu from Start menu, then run:
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs
npm install -g @anthropic-ai/claude-code
```

### Getting Started with Claude Code

1. **Open your terminal** and navigate to this project:
   ```bash
   cd /path/to/this/repository
   ```

2. **Launch Claude Code:**
   ```bash
   claude
   ```

3. **Authenticate** with your Anthropic API key when prompted (first time only)

4. **Start asking questions!** Examples:
   - "Explain how the circle waypoints are generated"
   - "What does the MoveIt2 version do differently?"
   - "Help me change the circle radius to 0.1 meters"
   - "Run the Docker simulation"

### Useful Claude Code Commands

| Command | Description |
|---------|-------------|
| `/help` | Show available commands |
| `/clear` | Clear conversation history |
| `Ctrl+C` | Cancel current operation |
| `exit` or `Ctrl+D` | Exit Claude Code |

### Tips for Using Claude Code with This Repo

- Ask Claude to explain specific files: *"Explain ur_circle_motion.py"*
- Get help with ROS2 concepts: *"What is a JointTrajectory message?"*
- Debug issues: *"The robot isn't moving, help me troubleshoot"*
- Modify parameters: *"Change the default speed to 0.2 m/s"*

---

## Troubleshooting

### Docker Issues

**Container won't start:**
```bash
# Check if Docker is running
docker info

# Remove old containers and retry
./run_simulation.sh stop
docker system prune -f
./run_simulation.sh start
```

**URSim web interface not loading:**
- Wait 30-60 seconds after starting containers
- Check container logs: `./run_simulation.sh logs`
- Ensure port 6080 is not in use

### ROS2 Issues

**Package not found after build:**
```bash
# Make sure to source the workspace
source install/setup.bash
```

**Robot not responding:**
- Verify the robot is powered on in URSim
- Check that the robot is in "Remote Control" mode
- Verify joint_states topic is publishing: `ros2 topic echo /joint_states`

### Claude Code Issues

**Command not found:**
- Ensure Node.js v18+ is installed: `node --version`
- Try reinstalling: `npm install -g @anthropic-ai/claude-code`

**Authentication errors:**
- Get an API key from [Anthropic Console](https://console.anthropic.com/)
- Run `claude` and enter your key when prompted

---

## License

MIT License - See package.xml for details.
