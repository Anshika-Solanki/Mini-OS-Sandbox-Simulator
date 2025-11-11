"""Entry point for the Mini OS Sandbox Simulator.

Runs the Tkinter GUI defined in `gui.py`.
"""
import sys
import tkinter as tk
from gui import SandboxGUI


def main():
    root = tk.Tk()
    app = SandboxGUI(root)
    root.mainloop()


if __name__ == "__main__":
    # Ensure script can be double-clicked on Windows and run from terminal
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
