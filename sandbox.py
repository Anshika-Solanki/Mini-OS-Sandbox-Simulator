"""Sandbox simulation module.

This module simulates (mock) execution of a program and emits fake system logs.
No real code execution is performed; this is purely simulated for UI demonstration.
"""
import time
import random
from typing import Callable, List
from utils import format_log


def run_sandbox_simulation(target_path: str, log_callback: Callable[[str], None], steps: int = 8) -> List[str]:
    """Simulate running a program in a sandbox.

    Args:
        target_path: path of the file being "executed"
        log_callback: function that accepts a single log line (string). This will be
                      called for each simulated log entry. Use it to update the GUI.
        steps: number of log events to generate

    Returns:
        List of log string entries generated.
    """
    logs: List[str] = []

    def emit(msg: str):
        entry = format_log(msg)
        logs.append(entry)
        try:
            log_callback(entry)
        except Exception:
            # callbacks must be tolerant; we still keep logs
            pass

    emit(f"Sandbox initialized for {target_path}")
    # create a deterministic-ish but varied set of fake events
    possible_events = [
        "Process created",
        "Thread spawned",
        "DLL loaded",
        "File read",
        "Network connection attempted",
        "Registry query",
        "Memory allocation",
        "Suspicious API call",
        "Child process created",
        "Execution complete",
    ]

    for i in range(steps):
        time.sleep(random.uniform(0.15, 0.6))
        evt = random.choice(possible_events)
        # add some detail for realism
        if evt == "File read":
            detail = f"{target_path} (read {random.randint(1, 2048)} bytes)"
        elif evt == "Network connection attempted":
            detail = f"to 192.168.{random.randint(0,255)}.{random.randint(1,254)}:{random.randint(1,65535)}"
        elif evt == "Registry query":
            detail = "HKLM\\Software\\Example"
        elif evt == "DLL loaded":
            detail = f"module_{random.randint(1,50)}.dll"
        else:
            detail = ""
        msg = f"{evt}{': ' + detail if detail else ''}"
        emit(msg)

    # finalization
    time.sleep(0.2)
    emit("Sandbox teardown complete")
    return logs


__all__ = ["run_sandbox_simulation"]
