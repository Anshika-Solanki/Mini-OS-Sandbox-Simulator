# Mini OS Sandbox Simulator

This is a small educational project that simulates running a program in a sandbox and uses file entropy to predict whether a file is Safe, Suspicious, or Malicious. It also includes real-time OS monitoring capabilities.

Features
- **Shannon entropy analysis** of a selected file
- **Classification**:
  - Safe -> entropy < 6.5
  - Suspicious -> 6.5 ≤ entropy ≤ 7.5
  - Malicious -> entropy > 7.5
- **Mock sandbox execution** that emits fake system logs (no real execution)
- **Real-Time System Monitoring** using psutil:
  - Live CPU usage percentage
  - Memory usage (percentage and MB)
  - Active process count
  - 10-second monitoring mode with per-second updates
- Tkinter GUI with responsive threading, progress bar, and log viewer
- Optional Matplotlib-based entropy visualization with threshold lines
- CSV export for analysis reports

Files
- `main.py` - entry point to launch the GUI
- `gui.py` - Tkinter-based user interface with real-time monitoring section
- `analyzer.py` - entropy calculation and classification logic
- `sandbox.py` - simulated sandbox execution, log generation, and real system metrics
- `utils.py` - helper utilities (timestamps, log save)

Requirements
- Python 3.8+
- tkinter (usually included with Python)
- Optional: matplotlib for entropy visualization
- Optional: psutil for real-time system monitoring

Install dependencies (recommended to enable all features):

```powershell
python -m pip install -r requirements.txt
```

Run

```powershell
python main.py
```

Usage
1. **File Analysis**: Choose a file and click "Analyze Entropy" to measure randomness
2. **Sandbox Simulation**: Click "Run sandbox simulation" to see mock execution logs
3. **Real-Time Monitoring**: 
   - Click "Refresh Now" for instant system metrics
   - Click "Start Monitoring (10s)" for continuous 10-second monitoring
4. **Export**: Save logs or full CSV reports for documentation

Notes
- This project is a simulator and never executes real binaries
- The sandbox module generates fake, illustrative logs for demonstration
- Real-time monitoring uses actual system data via psutil (optional dependency)
- If psutil is not installed, monitoring features will show informative messages

License
- MIT-style for educational use.
