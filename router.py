import os
import json
import time
import uuid
from datetime import datetime

import logger_framework
import domain_classifier
import payload_builder

# Import target modules (we will handle fallbacks if modules import errors)
import desktop_module
import media_module
import navigation_module

CALIBRATION_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), "data", "calibration.json"))

# Global states
last_command_text = ""
last_command_time = 0.0
analytics_history = []  # In-memory list of dicts for the Analytics Tab: timestamp, module, query, status, latency

def load_calibration_weights():
    default_weights = {"desktop": 1.0, "media": 1.0, "navigation": 1.0}
    try:
        if os.path.exists(CALIBRATION_FILE):
            with open(CALIBRATION_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        logger_framework.log("Error", f"Failed to load calibration weights: {e}", "ERROR")
    return default_weights

def route_command(raw_command_text, simulation_mode=True):
    global last_command_text, last_command_time
    
    start_time = time.perf_counter()
    timestamp_str = datetime.now().isoformat()
    
    logger_framework.log("Command", f"Received raw command text: '{raw_command_text}' (Simulation: {simulation_mode})")
    
    if not raw_command_text or not raw_command_text.strip():
        logger_framework.log("Command", "Empty command rejected", "WARNING")
        return {
            "status": "failed",
            "message": "Empty command text",
            "latency_ms": 0.0,
            "results": []
        }

    # Support command chaining (split by semicolon)
    commands = [cmd.strip() for cmd in raw_command_text.split(";") if cmd.strip()]
    results = []
    
    for command in commands:
        cmd_start = time.perf_counter()
        
        # 1. Duplicate Cooldown check
        curr_time = time.time()
        if command.lower() == last_command_text.lower() and (curr_time - last_command_time) < 1.5:
            msg = f"Duplicate command '{command}' blocked by cooldown (1.5s)"
            logger_framework.log("Command", msg, "WARNING")
            logger_framework.log("Error", msg, "WARNING")
            results.append({
                "command": command,
                "domain": "unknown",
                "confidence": 0.0,
                "status": "cooldown",
                "message": msg
            })
            continue
            
        last_command_text = command
        last_command_time = curr_time
        
        # 2. Domain Classification
        domain, raw_conf = domain_classifier.classify_command(command)
        
        # 3. Calibration Multiplier application
        weights = load_calibration_weights()
        multiplier = weights.get(domain, 1.0)
        scaled_conf = min(1.0, max(0.0, raw_conf * multiplier))
        
        # 4. Low Confidence Rejection (< 0.70)
        if scaled_conf < 0.70:
            msg = f"Rejected low-confidence command '{command}' (Score: {scaled_conf:.2f}, Raw: {raw_conf:.2f}, Weight: {multiplier:.2f}). Calibration required."
            logger_framework.log("Command", msg, "WARNING")
            results.append({
                "command": command,
                "domain": domain,
                "confidence": scaled_conf,
                "status": "rejected",
                "message": msg
            })
            continue

        # 5. Schema Validation
        session_id = str(uuid.uuid4())
        parameters = {"simulation_mode": simulation_mode}
        
        # Simple parameter extraction logic (e.g. navigation speeds/distances or volumes)
        if domain == "navigation":
            # Extract number if present
            nums = [int(s) for s in command.split() if s.isdigit()]
            if nums:
                parameters["value"] = nums[0]
            if "forward" in command:
                parameters["direction"] = "forward"
            elif "backward" in command:
                parameters["direction"] = "backward"
            elif "left" in command:
                parameters["direction"] = "left"
            elif "right" in command:
                parameters["direction"] = "right"
                
        elif domain == "media":
            if "volume" in command:
                nums = [int(s) for s in command.split() if s.isdigit()]
                if nums:
                    parameters["volume_level"] = nums[0]

        payload = payload_builder.build_payload(command, domain, scaled_conf, session_id, parameters)
        is_valid, val_err = payload_builder.validate_payload(payload)
        
        if not is_valid:
            msg = f"JSON payload validation failed: {val_err}"
            logger_framework.log("Command", msg, "ERROR")
            logger_framework.log("Error", msg, "ERROR")
            results.append({
                "command": command,
                "domain": domain,
                "confidence": scaled_conf,
                "status": "invalid_schema",
                "message": msg
            })
            continue

        # 6. Dispatch Execution
        logger_framework.log("Execution", f"Dispatching command payload to '{domain}' handler. Session: {session_id}")
        exec_status = "success"
        exec_msg = ""
        
        try:
            if domain == "desktop":
                success, details = desktop_module.execute_desktop_command(command, simulation_mode)
                if not success:
                    exec_status = "failed"
                exec_msg = details
            elif domain == "media":
                success, details = media_module.execute_media_command(command, simulation_mode)
                if not success:
                    exec_status = "failed"
                exec_msg = details
            elif domain == "navigation":
                success, details = navigation_module.execute_navigation_command(command, simulation_mode)
                if not success:
                    exec_status = "failed"
                exec_msg = details
            else:
                exec_status = "failed"
                exec_msg = f"Unknown domain router error for command: {command}"
                logger_framework.log("Error", exec_msg, "ERROR")
        except Exception as e:
            exec_status = "failed"
            exec_msg = f"Execution handler crashed: {e}"
            logger_framework.log("Error", exec_msg, "ERROR")
            logger_framework.log("Execution", exec_msg, "ERROR")

        cmd_end = time.perf_counter()
        cmd_latency = (cmd_end - cmd_start) * 1000.0
        
        results.append({
            "command": command,
            "domain": domain,
            "confidence": scaled_conf,
            "status": exec_status,
            "message": exec_msg,
            "latency_ms": cmd_latency
        })
        
        # Log integration logs
        logger_framework.log("Integration", f"Command: '{command}' | Domain: {domain} | Conf: {scaled_conf:.2f} | Status: {exec_status} | Latency: {cmd_latency:.2f}ms")

    # Final overall stats
    end_time = time.perf_counter()
    overall_latency_ms = (end_time - start_time) * 1000.0
    
    overall_status = "success"
    if not results:
        overall_status = "failed"
    elif any(r["status"] in ["failed", "rejected", "invalid_schema"] for r in results):
        overall_status = "failed"
    elif any(r["status"] == "cooldown" for r in results):
        overall_status = "cooldown"
        
    # Append to analytics history
    analytics_record = {
        "timestamp": timestamp_str,
        "module": ", ".join(set(r["domain"] for r in results)) if results else "unknown",
        "query": raw_command_text,
        "status": overall_status.upper(),
        "latency": f"{overall_latency_ms:.2f}ms"
    }
    analytics_history.append(analytics_record)
    # Cap history at 100 entries
    if len(analytics_history) > 100:
        analytics_history.pop(0)

    return {
        "status": overall_status,
        "latency_ms": overall_latency_ms,
        "results": results
    }

def get_analytics_history():
    return analytics_history
