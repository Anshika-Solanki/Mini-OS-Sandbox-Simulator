#Sandbox simulation module.

#This module simulates execution of a program AND monitors real system metrics

import time
import random
from typing import Callable, List, Dict
from utils import format_log

# Try to import psutil for real-time system monitoring
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False


def run_sandbox_simulation(target_path: str, log_callback: Callable[[str], None], steps: int = 8) -> List[str]:
    #Simulate running a program in a sandbox.
    #file path, log callback function(sandbox isko call krega log entry ke time) 
    # number of steps_> kitne logs 
    #list of log entries return krenge after this func
    logs: List[str] = []

    def emit(msg: str):
        entry = format_log(msg) #format log from utils.py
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
        # small random delay to make events look real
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


# ==================== REAL-TIME SYSTEM MONITORING ====================
# These functions use psutil to get actual system metrics (CPU, memory, processes)

def get_system_metrics() -> Dict[str, any]:
    """Collect real-time system metrics using psutil.
    
    Returns dictionary with CPU, memory, disk, and process information.
    If psutil is not available, returns placeholder data with error message.
    """
    if not PSUTIL_AVAILABLE:
        return {
            "cpu_percent": 0.0,
            "memory_percent": 0.0,
            "memory_used_mb": 0.0,
            "memory_total_mb": 0.0,
            "disk_percent": 0.0,
            "process_count": 0,
            "error": "psutil not installed"
        }
    
    try:
        # Get CPU usage (average over 0.1 seconds for quick response)
        cpu_percent = psutil.cpu_percent(interval=0.1)
        
        # Get memory info
        mem = psutil.virtual_memory()
        memory_percent = mem.percent
        memory_used_mb = mem.used / (1024 * 1024)
        memory_total_mb = mem.total / (1024 * 1024)
        
        # Get disk usage (for the main drive)
        disk = psutil.disk_usage('/')
        disk_percent = disk.percent
        
        # Get process count
        process_count = len(psutil.pids())
        
        return {
            "cpu_percent": cpu_percent,
            "memory_percent": memory_percent,
            "memory_used_mb": memory_used_mb,
            "memory_total_mb": memory_total_mb,
            "disk_percent": disk_percent,
            "process_count": process_count,
            "error": None
        }
    except Exception as e:
        return {
            "cpu_percent": 0.0,
            "memory_percent": 0.0,
            "memory_used_mb": 0.0,
            "memory_total_mb": 0.0,
            "disk_percent": 0.0,
            "process_count": 0,
            "error": str(e)
        }


def run_realtime_monitoring(log_callback: Callable[[str], None], duration: int = 10, interval: float = 1.0) -> List[str]:
    """Monitor real-time system metrics for a specified duration.
    
    Captures actual CPU, memory, and process usage at regular intervals.
    
    Args:
        log_callback: Function to call with each log entry
        duration: How many seconds to monitor (default 10)
        interval: Time between measurements in seconds (default 1.0)
    
    Returns:
        List of log entries with system metrics
    """
    logs = []
    
    def emit(msg: str):
        entry = format_log(msg)
        logs.append(entry)
        try:
            log_callback(entry)
        except Exception:
            pass
    
    if not PSUTIL_AVAILABLE:
        emit("Real-time monitoring unavailable: psutil not installed")
        emit("Install psutil to enable system monitoring: pip install psutil")
        return logs
    
    emit(f"Real-Time Monitoring: Starting ({duration}s duration, {interval}s interval)")
    
    samples = int(duration / interval)
    
    for i in range(samples):
        metrics = get_system_metrics()
        
        if metrics["error"]:
            emit(f"Error collecting metrics: {metrics['error']}")
        else:
            emit(f"CPU: {metrics['cpu_percent']:.1f}% | "
                 f"Memory: {metrics['memory_percent']:.1f}% "
                 f"({metrics['memory_used_mb']:.0f}/{metrics['memory_total_mb']:.0f} MB) | "
                 f"Processes: {metrics['process_count']}")
        
        if i < samples - 1:  # Don't sleep after the last sample
            time.sleep(interval)
    
    emit("Real-Time Monitoring: Complete")
    return logs


def get_top_processes(limit: int = 5) -> List[Dict[str, any]]:
    """Get top processes by CPU usage using real system data.
    
    Args:
        limit: Number of top processes to return (default 5)
    
    Returns:
        List of dictionaries containing process info (name, pid, cpu%, memory%)
    """
    if not PSUTIL_AVAILABLE:
        return []
    
    try:
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                pinfo = proc.info
                processes.append({
                    'pid': pinfo['pid'],
                    'name': pinfo['name'],
                    'cpu_percent': pinfo['cpu_percent'] or 0.0,
                    'memory_percent': pinfo['memory_percent'] or 0.0
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        # Sort by CPU usage (descending)
        processes.sort(key=lambda p: p['cpu_percent'], reverse=True)
        return processes[:limit]
    
    except Exception:
        return []


__all__ = ["run_sandbox_simulation", "get_system_metrics", "run_realtime_monitoring", "get_top_processes", "PSUTIL_AVAILABLE"]
