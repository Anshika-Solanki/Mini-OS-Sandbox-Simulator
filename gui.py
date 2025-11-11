"""Tkinter GUI for the Mini OS Sandbox Simulator.

This file focuses on presentation and accessibility for non-programmers.
It keeps the same backend connections and threading behavior as before.

Changes made in this updated UI:
- Grouped sections with labeled frames for clarity (File Selection, Analysis Result, Sandbox Logs).
- Friendlier labels and help tooltips explaining entropy and sandbox simulation.
- Larger fonts, spacing and padding for readability.
- Color-coded classification (Safe=green, Suspicious=orange, Malicious=red).
- A small status bar at the bottom showing current app state.

Note: Backend functions (analyzer, sandbox, utils) are imported and used unchanged.
"""

import threading
import os
import queue
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
import tkinter.font as tkfont

import analyzer
import sandbox
from utils import format_log, save_log_file


class Tooltip:
    """Simple tooltip implementation for Tk widgets.

    Usage: Tooltip(widget, "help text")
    """

    def __init__(self, widget, text: str):
        self.widget = widget
        self.text = text
        self.tipwindow = None
        widget.bind("<Enter>", self.show)
        widget.bind("<Leave>", self.hide)

    def show(self, _event=None):
        if self.tipwindow:
            return
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 1
        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        label = tk.Label(tw, text=self.text, justify=tk.LEFT, background="#ffffe0", relief=tk.SOLID, borderwidth=1,
                         font=("Segoe UI", 9))
        label.pack(ipadx=6, ipady=3)

    def hide(self, _event=None):
        if self.tipwindow:
            self.tipwindow.destroy()
            self.tipwindow = None


class SandboxGUI:
    """Main GUI class with improved UX for non-programmers."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Mini OS Sandbox Simulator")
        self.root.geometry("920x620")

        # Accessibility: larger default fonts
        default_font = tkfont.nametofont("TkDefaultFont")
        default_font.configure(size=10)
        self.title_font = tkfont.Font(family="Segoe UI", size=12, weight="bold")
        self.large_font = tkfont.Font(family="Segoe UI", size=10)

        # UI state
        self.filepath = None
        self.log_lines = []

        # Thread-safe queue for UI updates from worker threads
        self.ui_queue = queue.Queue()

        # Build UI sections
        self._build_header()
        self._build_file_section()
        self._build_result_section()
        self._build_log_section()
        self._build_plot_area()
        self._build_status_bar()

        # Start the periodic UI updater
        self._periodic_ui_update()

    # ------------------ UI construction ------------------
    def _build_header(self):
        header = ttk.Frame(self.root, padding=(12, 8))
        header.pack(fill="x")
        title = ttk.Label(header, text="Mini OS Sandbox Simulator", font=self.title_font)
        title.pack(side="left")
        subtitle = ttk.Label(header, text="A safe, educational tool to explore file entropy and simulated sandboxing",
                             font=self.large_font)
        subtitle.pack(side="left", padx=(12, 0))

    def _build_file_section(self):
        # File Selection grouped frame
        file_fr = ttk.LabelFrame(self.root, text="File Selection", padding=(12, 10))
        file_fr.pack(fill="x", padx=12, pady=(6, 8))

        # Friendly label and choose button
        lbl = ttk.Label(file_fr, text="Choose a file to analyze:", font=self.large_font)
        lbl.grid(row=0, column=0, sticky="w")

        choose_btn = ttk.Button(file_fr, text="Browse...", command=self._on_choose_file)
        choose_btn.grid(row=0, column=1, padx=(8, 12))

        # Short explanation
        help_lbl = ttk.Label(file_fr, text="Pick any file (text, image, binary). The app measures file randomness.",
                             font=("Segoe UI", 9))
        help_lbl.grid(row=1, column=0, columnspan=3, sticky="w", pady=(6, 0))

        # current file display
        self.lbl_file = ttk.Label(file_fr, text="No file selected", font=self.large_font, foreground="#333333")
        self.lbl_file.grid(row=0, column=2, sticky="w")

        # Action buttons
        analyze_btn = ttk.Button(file_fr, text="Analyze Entropy", command=self._on_analyze)
        analyze_btn.grid(row=0, column=3, padx=6)

        run_btn = ttk.Button(file_fr, text="Run sandbox simulation", command=self._on_run_sandbox)
        run_btn.grid(row=0, column=4, padx=6)

        # Tooltip for entropy and sandbox
        Tooltip(analyze_btn, "Compute how random the file contents look (entropy). Higher entropy usually means more compressed/encrypted data.")
        Tooltip(run_btn, "Run a mock sandbox simulation that generates example system events; this is safe and won't execute the file.")

        # Progress indicator
        self.progress = ttk.Progressbar(file_fr, mode="indeterminate")
        # place under the row
        self.progress.grid(row=2, column=0, columnspan=5, sticky="ew", pady=(10, 0))

    def _build_result_section(self):
        # Analysis Result grouped frame
        res_fr = ttk.LabelFrame(self.root, text="Analysis Result", padding=(12, 10))
        res_fr.pack(fill="x", padx=12, pady=(0, 8))

        # Entropy display
        self.entropy_var = tk.StringVar(value="Entropy: N/A")
        ent_lbl = ttk.Label(res_fr, textvariable=self.entropy_var, font=self.large_font)
        ent_lbl.grid(row=0, column=0, sticky="w")

        # Classification display — use tk.Label to allow color changes easily
        self.class_var = tk.StringVar(value="N/A")
        self.class_label = tk.Label(res_fr, text="Classification: N/A", font=self.large_font, fg="#1a1a1a")
        self.class_label.grid(row=0, column=1, padx=(12,0), sticky="w")

        # Short readable explanation
        expl = ttk.Label(res_fr, text="Interpretation: lower entropy -> more structured (Safe); higher -> more random (could be compressed/encrypted).",
                         font=("Segoe UI", 9))
        expl.grid(row=1, column=0, columnspan=3, sticky="w", pady=(6, 0))

    def _build_log_section(self):
        # Sandbox Logs grouped frame
        log_fr = ttk.LabelFrame(self.root, text="Sandbox Logs", padding=(8, 8))
        log_fr.pack(fill="both", expand=True, padx=12, pady=(0, 8))

        # Scrolled log text
        self.log_text = ScrolledText(log_fr, height=14, state="disabled", wrap="word", font=("Consolas", 10))
        self.log_text.pack(fill="both", expand=True, padx=4, pady=4)

        # Save button on the side
        btn_fr = ttk.Frame(log_fr)
        btn_fr.pack(fill="x", padx=4, pady=(0,6))
        save_btn = ttk.Button(btn_fr, text="Save Log", command=self._on_save_log)
        save_btn.pack(side="right")

    def _build_plot_area(self):
        # optional matplotlib area; keep import lazy
        self.fig = None
        self.canvas = None
        self.plot_ax = None
        try:
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            self.plt = plt
            self.FigureCanvasTkAgg = FigureCanvasTkAgg
            self.fig = plt.Figure(figsize=(7,2.2), dpi=100)
            ax = self.fig.add_subplot(111)
            ax.set_title("Entropy Visualization")
            ax.set_ylim(0, 8)
            ax.set_ylabel("Entropy")
            self.plot_ax = ax
            self.canvas = self.FigureCanvasTkAgg(self.fig, master=self.root)
            self.canvas.get_tk_widget().pack(fill="x", padx=12, pady=(0,8))
        except Exception:
            # matplotlib not installed or failed; skip plotting silently
            self.plt = None

    def _build_status_bar(self):
        # Simple status bar/footer
        status_fr = ttk.Frame(self.root)
        status_fr.pack(fill="x", side="bottom")
        self.status_var = tk.StringVar(value="Ready")
        status_lbl = ttk.Label(status_fr, textvariable=self.status_var, relief="sunken", anchor="w", padding=(6,4))
        status_lbl.pack(fill="x")

    # ------------------ Periodic UI update (thread-safe) ------------------
    def _periodic_ui_update(self):
        # Drain ui_queue for messages coming from worker threads
        try:
            while True:
                func, args = self.ui_queue.get_nowait()
                try:
                    func(*args)
                except Exception:
                    pass
        except queue.Empty:
            pass
        # schedule again
        self.root.after(100, self._periodic_ui_update)

    # ------------------ UI action handlers ------------------
    def _on_choose_file(self):
        path = filedialog.askopenfilename(title="Select file to analyze")
        if not path:
            return
        self.filepath = path
        # show a friendly filename (not the full path)
        self.lbl_file.config(text=os.path.basename(path))
        self._append_log(format_log(f"Selected file: {path}"))

    def _on_analyze(self):
        if not self.filepath:
            messagebox.showwarning("No file selected", "Please choose a file to analyze first.")
            return
        # start background analysis
        self._set_status("Analyzing...")
        t = threading.Thread(target=self._do_analysis_thread, args=(self.filepath,), daemon=True)
        t.start()
        self.progress.start(10)

    def _on_run_sandbox(self):
        if not self.filepath:
            messagebox.showwarning("No file selected", "Please choose a file to analyze first.")
            return
        self._set_status("Simulating sandbox...")
        t = threading.Thread(target=self._do_sandbox_thread, args=(self.filepath,), daemon=True)
        t.start()
        self.progress.start(10)

    def _on_save_log(self):
        if not self.log_lines:
            messagebox.showinfo("No logs", "There are no logs to save yet.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files","*.txt")])
        if not path:
            return
        try:
            save_log_file(path, self.log_lines)
            messagebox.showinfo("Saved", f"Log saved to: {path}")
        except Exception as e:
            messagebox.showerror("Save error", f"Failed to save log: {e}")

    # ------------------ worker thread functions ------------------
    def _do_analysis_thread(self, filepath: str):
        try:
            self.ui_queue.put((self._append_log, (format_log("Starting entropy analysis..."),)))
            ent = analyzer.shannon_entropy(filepath)
            cls = analyzer.classify_entropy(ent)
            # schedule UI updates
            self.ui_queue.put((self._set_entropy_display, (ent, cls)))
            self.ui_queue.put((self._append_log, (format_log(f"Analysis complete: entropy={ent:.4f}, class={cls}"),)))
            # update plot if available
            if self.plt and self.plot_ax:
                self.ui_queue.put((self._update_plot, (ent,)))
            # set status back to ready with brief message
            self.ui_queue.put((self._set_status, ("Analysis complete",)))
        except Exception as e:
            self.ui_queue.put((self._append_log, (format_log(f"Analysis error: {e}"),)))
            self.ui_queue.put((self._set_status, ("Error during analysis",)))
        finally:
            self.ui_queue.put((self.progress.stop, ()))

    def _do_sandbox_thread(self, filepath: str):
        try:
            self.ui_queue.put((self._append_log, (format_log("Starting sandbox simulation..."),)))

            def cb(line: str):
                # called from sandbox thread; forward to UI queue for thread-safety
                self.ui_queue.put((self._append_log, (line,)))

            logs = sandbox.run_sandbox_simulation(filepath, cb)
            # store logs for save
            self.log_lines.extend(logs)
            self.ui_queue.put((self._append_log, (format_log("Sandbox run completed."),)))
            self.ui_queue.put((self._set_status, ("Simulation complete",)))
        except Exception as e:
            self.ui_queue.put((self._append_log, (format_log(f"Sandbox error: {e}"),)))
            self.ui_queue.put((self._set_status, ("Error during simulation",)))
        finally:
            self.ui_queue.put((self.progress.stop, ()))

    # ------------------ UI update helpers ------------------
    def _append_log(self, text: str):
        # keep internal list and append to ScrolledText
        self.log_lines.append(text)
        self.log_text.configure(state="normal")
        self.log_text.insert("end", text + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _set_entropy_display(self, ent: float, cls: str):
        self.entropy_var.set(f"Entropy: {ent:.4f}")
        # set classification text and color
        color = "#1a1a1a"  # default
        if cls == "Safe":
            color = "green"
        elif cls == "Suspicious":
            color = "orange"
        elif cls == "Malicious":
            color = "red"
        self.class_label.config(text=f"Classification: {cls}", fg=color)

    def _update_plot(self, ent: float):
        try:
            ax = self.plot_ax
            ax.clear()
            ax.set_title("Entropy Visualization")
            ax.set_ylim(0, 8)
            ax.set_ylabel("Entropy")
            # simple bar showing the entropy value
            ax.bar([0], [ent], color="C1")
            ax.set_xticks([])
            ax.text(0, ent + 0.05, f"{ent:.3f}", ha="center")
            self.canvas.draw()
        except Exception:
            pass

    def _set_status(self, text: str):
        # update the footer status bar
        self.status_var.set(text)


if __name__ == "__main__":
    root = tk.Tk()
    gui = SandboxGUI(root)
    root.mainloop()
