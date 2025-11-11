# Mini OS Sandbox Simulator

This is a small educational project that simulates running a program in a sandbox and uses file entropy to predict whether a file is Safe, Suspicious, or Malicious.

Features
- Shannon entropy analysis of a selected file
- Classification:
  - Safe -> entropy < 6.5
  - Suspicious -> 6.5 ≤ entropy ≤ 7.5
  - Malicious -> entropy > 7.5
- Mock sandbox execution that emits fake system logs (no real execution)
- Tkinter GUI with responsive threading, progress bar, and log viewer
- Optional Matplotlib-based entropy visualization

Files
- `main.py` - entry point to launch the GUI
- `gui.py` - Tkinter-based user interface
- `analyzer.py` - entropy calculation and classification logic
- `sandbox.py` - simulated sandbox execution and log generation
- `utils.py` - helper utilities (timestamps, log save)

Requirements
- Python 3.8+
- tkinter (usually included with Python)
- Optional: matplotlib for entropy visualization

Install dependencies (optional, to enable plotting):

```powershell
python -m pip install -r requirements.txt
```

Run

```powershell
python main.py
```

Notes
- This project is a simulator and is never meant to execute or sandbox real binaries.
- The sandbox module only generates fake, illustrative logs for demonstration.

License
- MIT-style for educational use.
