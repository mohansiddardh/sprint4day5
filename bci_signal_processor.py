"""
BCI Signal Processor for SynaptiMesh
Reads all_bci_commands_128hz.json, maps raw EEG mental commands to
SynaptiMesh domain actions, validates confidence/actionability,
and dispatches through the command router pipeline.

BCI Command → Domain Mapping:
  Push   → navigation  (move forward)
  Pull   → navigation  (move backward)
  Left   → navigation  (turn left)
  Right  → navigation  (turn right)
  Lift   → desktop     (open next automation in sequence)
  Drop   → desktop     (close / stop current automation)
  Neutral→ media       (hold / idle state)
"""

import os
import json
import time
import uuid
from datetime import datetime

import logger_framework
import router
import payload_builder

BCI_DATA_FILE = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "data", "all_bci_commands_128hz.json")
)

# Maps raw BCI mental commands to SynaptiMesh text commands
BCI_COMMAND_MAP = {
    "Push":    {"domain": "navigation", "text": "move forward 10",       "action": "Push forward"},
    "Pull":    {"domain": "navigation", "text": "move backward 10",      "action": "Pull backward"},
    "Left":    {"domain": "navigation", "text": "turn left 45",          "action": "Turn left"},
    "Right":   {"domain": "navigation", "text": "turn right 45",         "action": "Turn right"},
    "Lift":    {"domain": "desktop",    "text": "open calculator",       "action": "Lift → open app"},
    "Drop":    {"domain": "desktop",    "text": "open notepad",          "action": "Drop → trigger app"},
    "Neutral": {"domain": "media",      "text": "pause",                 "action": "Neutral hold"},
}

# Rotating desktop app targets for Lift / Drop so each successive BCI
# signal triggers a different automation card
LIFT_TARGETS = ["calculator", "calendar", "notepad", "vs code",
                "explorer", "outlook", "chrome", "youtube"]
DROP_TARGETS = ["notepad", "calculator", "explorer", "chrome",
                "youtube", "calendar", "outlook", "vs code"]

_lift_idx = 0
_drop_idx = 0


def load_bci_signals():
    """Load the BCI signal dataset from disk."""
    if not os.path.exists(BCI_DATA_FILE):
        logger_framework.log("Error",
                             f"BCI data file not found: {BCI_DATA_FILE}", "ERROR")
        return []
    try:
        with open(BCI_DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        logger_framework.log("Command",
                             f"Loaded {len(data)} BCI signals from {BCI_DATA_FILE}")
        return data
    except Exception as e:
        logger_framework.log("Error",
                             f"Failed to load BCI data: {e}", "ERROR")
        return []


def map_bci_to_command(signal):
    """
    Convert a single BCI signal record into a routable text command.

    Returns dict with keys:
      timestamp, command_text, domain, raw_confidence,
      is_actionable, bci_command, action_label
    or None if the signal is unrecognised.
    """
    global _lift_idx, _drop_idx

    bci_cmd = signal.get("Command", "").strip()
    confidence = signal.get("Confidence_Score", 0.0)
    actionable = signal.get("Is_Actionable", False)
    ts = signal.get("Timestamp", 0.0)

    mapping = BCI_COMMAND_MAP.get(bci_cmd)
    if mapping is None:
        return None

    # Rotate targets for Lift / Drop so each signal hits a different app
    if bci_cmd == "Lift":
        target = LIFT_TARGETS[_lift_idx % len(LIFT_TARGETS)]
        _lift_idx += 1
        cmd_text = f"open {target}"
        action_label = f"Lift → open {target}"
    elif bci_cmd == "Drop":
        target = DROP_TARGETS[_drop_idx % len(DROP_TARGETS)]
        _drop_idx += 1
        cmd_text = f"open {target}"
        action_label = f"Drop → open {target}"
    else:
        cmd_text = mapping["text"]
        action_label = mapping["action"]

    return {
        "timestamp":       ts,
        "command_text":    cmd_text,
        "domain":          mapping["domain"],
        "raw_confidence":  confidence,
        "is_actionable":   actionable,
        "bci_command":     bci_cmd,
        "action_label":    action_label,
    }


def process_single_signal(signal, simulation_mode=True):
    """
    Validate one BCI signal and dispatch it through the command router.

    Returns a result dict containing the signal info plus routing outcome.
    """
    mapped = map_bci_to_command(signal)
    if mapped is None:
        return {
            "bci_command":  signal.get("Command"),
            "status":       "SKIPPED",
            "reason":       "Unknown BCI command",
            "latency_ms":   0.0,
        }

    # 1. Actionability gate
    if not mapped["is_actionable"]:
        logger_framework.log(
            "Command",
            f"BCI signal '{mapped['bci_command']}' at t={mapped['timestamp']}s "
            f"marked non-actionable (conf={mapped['raw_confidence']:.3f}). Skipped.",
            "WARNING",
        )
        return {
            "bci_command":     mapped["bci_command"],
            "timestamp":       mapped["timestamp"],
            "confidence":      mapped["raw_confidence"],
            "action":          mapped["action_label"],
            "status":          "NON-ACTIONABLE",
            "reason":          "Is_Actionable=false in BCI data",
            "latency_ms":      0.0,
        }

    # 2. Confidence gate (use 0.70 threshold identical to router)
    if mapped["raw_confidence"] < 0.70:
        logger_framework.log(
            "Command",
            f"BCI signal '{mapped['bci_command']}' confidence "
            f"{mapped['raw_confidence']:.3f} below 0.70 threshold. Rejected.",
            "WARNING",
        )
        return {
            "bci_command":     mapped["bci_command"],
            "timestamp":       mapped["timestamp"],
            "confidence":      mapped["raw_confidence"],
            "action":          mapped["action_label"],
            "status":          "LOW-CONFIDENCE",
            "reason":          f"Confidence {mapped['raw_confidence']:.3f} < 0.70",
            "latency_ms":      0.0,
        }

    # 3. Build validated BCI payload
    session_id = str(uuid.uuid4())
    bci_payload = payload_builder.build_payload(
        command_text=mapped["command_text"],
        domain=mapped["domain"],
        confidence=mapped["raw_confidence"],
        session_id=session_id,
        parameters={
            "bci_source":      True,
            "bci_command":     mapped["bci_command"],
            "bci_timestamp":   mapped["timestamp"],
            "simulation_mode": simulation_mode,
        },
    )
    valid, val_msg = payload_builder.validate_payload(bci_payload)
    if not valid:
        return {
            "bci_command":  mapped["bci_command"],
            "timestamp":    mapped["timestamp"],
            "confidence":   mapped["raw_confidence"],
            "action":       mapped["action_label"],
            "status":       "INVALID-SCHEMA",
            "reason":       val_msg,
            "latency_ms":   0.0,
        }

    # 4. Route through command router (adds calibration, cooldown, dispatch)
    logger_framework.log(
        "Command",
        f"BCI → Routing '{mapped['command_text']}' "
        f"(signal={mapped['bci_command']}, conf={mapped['raw_confidence']:.3f}, "
        f"t={mapped['timestamp']}s)",
    )
    start = time.perf_counter()
    route_result = router.route_command(mapped["command_text"],
                                        simulation_mode=simulation_mode)
    elapsed_ms = (time.perf_counter() - start) * 1000.0

    overall_status = route_result.get("status", "failed").upper()

    return {
        "bci_command":     mapped["bci_command"],
        "timestamp":       mapped["timestamp"],
        "confidence":      mapped["raw_confidence"],
        "action":          mapped["action_label"],
        "domain":          mapped["domain"],
        "routed_text":     mapped["command_text"],
        "status":          overall_status,
        "reason":          "",
        "latency_ms":      elapsed_ms,
        "route_details":   route_result.get("results", []),
    }


def run_full_bci_feed(simulation_mode=True, on_progress=None):
    """
    Load the entire BCI dataset and process every signal sequentially.

    Args:
        simulation_mode: if True, desktop automations are simulated.
        on_progress:     optional callback(index, total, result_dict)
                         called after each signal is processed.

    Returns:
        summary dict with totals and per-signal results list.
    """
    signals = load_bci_signals()
    if not signals:
        return {"total": 0, "results": [], "error": "No BCI data loaded"}

    total = len(signals)
    results = []
    counts = {
        "routed":          0,
        "success":         0,
        "failed":          0,
        "non_actionable":  0,
        "low_confidence":  0,
        "skipped":         0,
        "cooldown":        0,
    }
    latencies = []

    logger_framework.log("Integration",
                         f"▶ Starting BCI feed processing: {total} signals, "
                         f"simulation={simulation_mode}")

    feed_start = time.perf_counter()

    for idx, sig in enumerate(signals):
        result = process_single_signal(sig, simulation_mode)
        results.append(result)

        status = result.get("status", "SKIPPED")
        if status == "SUCCESS":
            counts["success"] += 1
            counts["routed"] += 1
        elif status == "FAILED":
            counts["failed"] += 1
            counts["routed"] += 1
        elif status == "COOLDOWN":
            counts["cooldown"] += 1
            counts["routed"] += 1
        elif status == "NON-ACTIONABLE":
            counts["non_actionable"] += 1
        elif status == "LOW-CONFIDENCE":
            counts["low_confidence"] += 1
        else:
            counts["skipped"] += 1

        lat = result.get("latency_ms", 0.0)
        if lat > 0:
            latencies.append(lat)

        if on_progress:
            on_progress(idx + 1, total, result)

    feed_elapsed = (time.perf_counter() - feed_start) * 1000.0
    avg_lat = sum(latencies) / len(latencies) if latencies else 0.0

    summary = {
        "total":              total,
        "counts":             counts,
        "avg_latency_ms":     round(avg_lat, 2),
        "total_duration_ms":  round(feed_elapsed, 2),
        "results":            results,
    }

    logger_framework.log(
        "Integration",
        f"■ BCI feed complete: {total} signals processed in "
        f"{feed_elapsed:.1f}ms | Routed={counts['routed']} "
        f"Success={counts['success']} Failed={counts['failed']} "
        f"NonAction={counts['non_actionable']} "
        f"LowConf={counts['low_confidence']} "
        f"Cooldown={counts['cooldown']} "
        f"Avg latency={avg_lat:.2f}ms",
    )

    # Persist a BCI feed report alongside the stabilization report
    report_path = os.path.join(
        os.path.dirname(__file__), "reports", "bci_feed_report.json"
    )
    try:
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        export = {
            "timestamp":     datetime.now().isoformat(),
            "source_file":   BCI_DATA_FILE,
            "simulation":    simulation_mode,
            "summary":       {k: v for k, v in summary.items() if k != "results"},
            "signal_results": [
                {k: v for k, v in r.items() if k != "route_details"}
                for r in results
            ],
        }
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(export, f, indent=4)
        logger_framework.log("Integration",
                             f"BCI feed report saved to {report_path}")
    except Exception as e:
        logger_framework.log("Error",
                             f"Failed to save BCI feed report: {e}", "ERROR")

    return summary
