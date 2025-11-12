"""Entry point for the Mini OS Sandbox Simulator.

Runs the Tkinter GUI defined in `gui.py`.
"""
import sys #sys exit ke liye use kiya ha
import tkinter as tk #for front end
from gui import SandboxGUI #gui file mai se sandbox class import kari ha


def main():
    root = tk.Tk() #main(root) window program ki 
    app = SandboxGUI(root)  #our gui implementation
    root.mainloop() #user interaction loop 


if __name__ == "__main__":
    # checks if file is being run directly (agar koi aur file import kregi main.py ko toh ye condition false hogi)
    try:
        main()
    except KeyboardInterrupt: #in case of ctrl+c to close the running of the program
        sys.exit(0)
