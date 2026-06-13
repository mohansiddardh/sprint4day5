import logger_framework
import pyautogui

def execute_media_command(command, simulation_mode=True):
    text = command.lower().strip()
    logger_framework.log("Automation", f"Media controller executing: '{command}' (Simulation: {simulation_mode})")
    
    action_taken = ""
    success = True

    if "play" in text or "pause" in text:
        action_taken = "Press play/pause media key"
        if not simulation_mode:
            pyautogui.press("playpause")
    elif "stop" in text:
        action_taken = "Press stop media key"
        if not simulation_mode:
            pyautogui.press("stop")
    elif "volume up" in text:
        action_taken = "Press volume up key 5 times"
        if not simulation_mode:
            for _ in range(5):
                pyautogui.press("volumeup")
    elif "volume down" in text:
        action_taken = "Press volume down key 5 times"
        if not simulation_mode:
            for _ in range(5):
                pyautogui.press("volumedown")
    elif "mute" in text or "unmute" in text:
        action_taken = "Press volume mute key"
        if not simulation_mode:
            pyautogui.press("volumemute")
    elif "volume" in text:
        # Generic volume adjustment
        action_taken = "Adjust volume (press volume up key twice)"
        if not simulation_mode:
            pyautogui.press("volumeup")
            pyautogui.press("volumeup")
    else:
        success = False
        action_taken = "Unknown media command"
        logger_framework.log("Error", f"Unrecognized media command: {command}", "WARNING")

    if success:
        msg = f"Media action successful: {action_taken}"
        logger_framework.log("Execution", msg)
        return True, msg
    else:
        msg = f"Media action failed: {action_taken}"
        logger_framework.log("Execution", msg, "ERROR")
        return False, msg
