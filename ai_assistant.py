import os
import logger_framework

TROUBLESHOOTING_RULES = {
    "routing": (
        "Command routing evaluates keywords from 'data/keywords.json' and validates payloads. "
        "To ensure routing works: 1. Avoid sending identical commands in less than 1.5 seconds. "
        "2. Ensure the confidence score is above 0.70 (modify multipliers in Calibration Editor)."
    ),
    "confidence": (
        "If commands are rejected due to low confidence: 1. Ensure keywords correspond to target domains. "
        "2. Open the 'Calibration Editor' tab and slide the domain weights higher. "
        "This scales the classification confidence score above the 0.70 threshold."
    ),
    "calibration": (
        "Calibration multiplies the base classification score. The weights are stored in "
        "'data/calibration.json' and can be dynamically edited from the Calibration Editor tab. "
        "Setting weights to > 1.0 increases classification sensitivity for that specific domain."
    ),
    "simulation": (
        "Simulation Mode is enabled by default to prevent PyAutoGUI from hijacking your mouse/keyboard. "
        "In Simulation Mode, all steps (clicks, text typing, browser URL tabs) are printed and logged "
        "without affecting standard inputs. Disable it in the Overview tab to enable Real Mode."
    ),
    "outlook": (
        "Outlook Draft automation requires Microsoft Outlook desktop application installed on Windows "
        "and COM API via pywin32 module. If Outlook is not available, the system logs the details "
        "and drafts a mock report, ensuring no system crashes."
    ),
    "vscode": (
        "VS Code automation opens a new VS Code window, writes a Python algorithm, saves to Desktop "
        "as 'largest_number.py', and executes it. For this to run in Real Mode, VS Code must be "
        "accessible via the 'code' executable in your Windows PATH."
    ),
    "explorer": (
        "File Explorer manager opens your Windows Downloads folder, writes a sample PDF if missing, "
        "starts the PDF viewer, and automatically closes all window handles after 5 seconds."
    ),
    "navigation": (
        "Robot navigation operates simulation parameters (x, y, theta). You can issue commands "
        "like 'move forward 25', 'turn left 90', or 'go to 10 10'. The status is visible in "
        "the 'System Status' compass and telemetry widgets."
    ),
    "youtube": (
        "YouTube automation opens chrome to play videos. It clicks (100, 100) to unfocus the player, "
        "presses '/' to focus the search box, searches, and scrolls down 10 lines to bypass ads, "
        "then plays the first result for 10 seconds."
    ),
    "cooldown": (
        "A duplicate cooldown (1.5 seconds) is active to prevent BCI signal bouncing from executing "
        "the exact same instruction twice. Wait 1.5 seconds before typing or sending the same query."
    )
}

def respond_to_chat(query):
    logger_framework.log("AI", f"User chat query: '{query}'")
    text = query.lower().strip()
    
    if not text:
        return "Hello! I am the SynaptiMesh Troubleshooting Assistant. Ask me questions about calibration, routing, simulation mode, or specific desktop automations."

    # Search for keywords
    matched_responses = []
    for key, response in TROUBLESHOOTING_RULES.items():
        if key in text:
            matched_responses.append(response)
            
    if matched_responses:
        reply = "\n\n".join(matched_responses)
    else:
        # Generic reply
        reply = (
            "I couldn't identify specific keywords. Here are general troubleshooting steps:\n"
            "- If commands are rejected, adjust the weights in the 'Calibration Editor' tab.\n"
            "- Toggle 'Simulation Mode' in the 'Overview' tab to see mock vs real automation runs.\n"
            "- View details of errors in the 'Live Logs' tab."
        )
        
    logger_framework.log("AI", f"AI response: '{reply[:60]}...'")
    return reply

def get_auto_suggestions():
    """
    Scans logs for issues and returns a list of recommendation alerts.
    """
    suggestions = []
    logs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "logs"))
    error_file = os.path.join(logs_dir, "error.txt")
    
    # Standard recommendations
    suggestions.append("Tip: Use the Calibration Editor to increase multipliers if commands get rejected.")
    suggestions.append("Tip: Keep 'Simulation Mode' checked to test automations safely.")

    if os.path.exists(error_file):
        try:
            with open(error_file, "r", encoding="utf-8") as f:
                content = f.read().lower()
                
            if "outlook" in content:
                suggestions.append("Alert: Outlook draft errors detected. Ensure Outlook is installed and pywin32 is configured.")
            if "code" in content or "vscode" in content:
                suggestions.append("Alert: VS Code launch errors detected. Verify 'code' is added to system PATH variables.")
            if "rejected" in content or "low-confidence" in content:
                suggestions.append("Alert: Low confidence routing failures recorded. Adjust Calibration multipliers immediately.")
            if "duplicate" in content or "cooldown" in content:
                suggestions.append("Notice: Duplicate commands blocked by 1.5s cooldown. Adjust BCI signal frequency.")
        except Exception:
            pass
            
    return suggestions
