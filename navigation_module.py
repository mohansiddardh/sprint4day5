import math
import logger_framework

# Current simulated state
robot_x = 0.0
robot_y = 0.0
robot_theta = 0.0  # Angle in degrees (0 is East/Right, 90 is North/Up)

def execute_navigation_command(command, simulation_mode=True):
    global robot_x, robot_y, robot_theta
    
    text = command.lower().strip()
    logger_framework.log("Automation", f"Navigation simulator executing: '{command}' (Simulation: {simulation_mode})")
    
    # Distance/rotation values
    step_size = 10.0
    turn_angle = 90.0
    
    # Parse numbers if present (e.g., "move forward 20" or "go to 50 50")
    words = text.split()
    nums = []
    for word in words:
        # Clean word from punctuation
        num_str = "".join(c for c in word if c.isdigit() or c == '.' or c == '-')
        if num_str:
            try:
                nums.append(float(num_str))
            except ValueError:
                pass

    action_taken = ""
    
    if "forward" in text:
        dist = nums[0] if nums else step_size
        rad = math.radians(robot_theta)
        dx = dist * math.cos(rad)
        dy = dist * math.sin(rad)
        action_taken = f"Move forward {dist} units (dx={dx:.2f}, dy={dy:.2f})"
        if not simulation_mode:
            robot_x += dx
            robot_y += dy
            
    elif "backward" in text:
        dist = nums[0] if nums else step_size
        rad = math.radians(robot_theta)
        dx = dist * math.cos(rad)
        dy = dist * math.sin(rad)
        action_taken = f"Move backward {dist} units (dx={-dx:.2f}, dy={-dy:.2f})"
        if not simulation_mode:
            robot_x -= dx
            robot_y -= dy
            
    elif "left" in text:
        angle = nums[0] if nums else turn_angle
        action_taken = f"Turn left by {angle} degrees"
        if not simulation_mode:
            robot_theta = (robot_theta + angle) % 360
            
    elif "right" in text:
        angle = nums[0] if nums else turn_angle
        action_taken = f"Turn right by {angle} degrees"
        if not simulation_mode:
            robot_theta = (robot_theta - angle) % 360
            
    elif "go to" in text or "navigate" in text:
        if len(nums) >= 2:
            tx, ty = nums[0], nums[1]
            action_taken = f"Navigate directly to coordinate ({tx:.2f}, {ty:.2f})"
            if not simulation_mode:
                robot_x = tx
                robot_y = ty
        else:
            action_taken = "Navigate to home coordinate (0, 0)"
            if not simulation_mode:
                robot_x = 0.0
                robot_y = 0.0
    else:
        # Default action
        action_taken = "Hold position (unrecognized command)"
        logger_framework.log("Error", f"Unrecognized navigation command: {command}", "WARNING")
        return False, action_taken

    status_msg = f"{action_taken} | New position: ({robot_x:.2f}, {robot_y:.2f}), Heading: {robot_theta:.1f}°"
    logger_framework.log("Execution", status_msg)
    return True, status_msg

def get_robot_state():
    return {
        "x": robot_x,
        "y": robot_y,
        "theta": robot_theta
    }
