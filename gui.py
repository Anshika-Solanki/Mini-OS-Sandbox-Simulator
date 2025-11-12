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
import time
from datetime import datetime
import csv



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
        self.monitoring_active = False  # Track if real-time monitoring is running

        # Thread-safe queue for UI updates from worker threads
        self.ui_queue = queue.Queue()

        # Build UI sections
        self._build_header()
        self._build_file_section()
        self._build_realtime_section()  # NEW: Real-Time System Monitoring
        self._build_result_section()
        self._build_execution_section()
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

    def _build_realtime_section(self):
        """Build Real-Time System Monitoring section showing live CPU, memory, and process data."""
        rt_fr = ttk.LabelFrame(self.root, text="Real-Time System Monitoring", padding=(12, 10))
        rt_fr.pack(fill="x", padx=12, pady=(0, 8))

        # Display current system metrics
        self.rt_cpu_var = tk.StringVar(value="CPU: --")
        self.rt_mem_var = tk.StringVar(value="Memory: --")
        self.rt_proc_var = tk.StringVar(value="Processes: --")

        ttk.Label(rt_fr, textvariable=self.rt_cpu_var, font=self.large_font).grid(row=0, column=0, sticky="w", padx=6)
        ttk.Label(rt_fr, textvariable=self.rt_mem_var, font=self.large_font).grid(row=0, column=1, sticky="w", padx=6)
        ttk.Label(rt_fr, textvariable=self.rt_proc_var, font=self.large_font).grid(row=0, column=2, sticky="w", padx=6)

        # Control buttons
        monitor_btn = ttk.Button(rt_fr, text="Start Monitoring (10s)", command=self._on_start_monitoring)
        monitor_btn.grid(row=0, column=3, padx=6)
        Tooltip(monitor_btn, "Monitor real CPU, memory, and process usage for 10 seconds (requires psutil)")

        refresh_btn = ttk.Button(rt_fr, text="Refresh Now", command=self._on_refresh_metrics)
        refresh_btn.grid(row=0, column=4, padx=6)
        Tooltip(refresh_btn, "Get current system metrics instantly")

        # Info label
        info_lbl = ttk.Label(rt_fr, text="Shows actual system metrics using psutil. Install with: pip install psutil",
                             font=("Segoe UI", 9))
        info_lbl.grid(row=1, column=0, columnspan=5, sticky="w", pady=(6, 0))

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

        # Button to show a more detailed graph in a popup
        show_graph_btn = ttk.Button(res_fr, text="Show Graph", command=self._on_show_graph)
        show_graph_btn.grid(row=0, column=2, padx=(12,0))
        Tooltip(show_graph_btn, "Open a detailed entropy graph with thresholds and classification.")

    def _build_execution_section(self):
        # Execution Details grouped frame (new section)
        exec_fr = ttk.LabelFrame(self.root, text="Execution Details", padding=(12, 10))
        exec_fr.pack(fill="x", padx=12, pady=(0, 8))

        # Friendly, non-technical labels for file metadata and timing
        self.exec_name_var = tk.StringVar(value="File name: N/A")
        self.exec_path_var = tk.StringVar(value="Path: N/A")
        self.exec_size_var = tk.StringVar(value="Size: N/A")
        self.exec_type_var = tk.StringVar(value="Type: N/A")
        self.exec_date_var = tk.StringVar(value="Date analyzed: N/A")
        self.exec_duration_var = tk.StringVar(value="Execution time: N/A")

        ttk.Label(exec_fr, textvariable=self.exec_name_var, font=self.large_font).grid(row=0, column=0, sticky="w")
        ttk.Label(exec_fr, textvariable=self.exec_path_var, font=("Segoe UI", 9)).grid(row=0, column=1, sticky="w", padx=(12,0))
        ttk.Label(exec_fr, textvariable=self.exec_size_var, font=self.large_font).grid(row=1, column=0, sticky="w", pady=(6,0))
        ttk.Label(exec_fr, textvariable=self.exec_type_var, font=self.large_font).grid(row=1, column=1, sticky="w", padx=(12,0), pady=(6,0))
        ttk.Label(exec_fr, textvariable=self.exec_date_var, font=("Segoe UI", 9)).grid(row=2, column=0, sticky="w", pady=(6,0))
        ttk.Label(exec_fr, textvariable=self.exec_duration_var, font=("Segoe UI", 9)).grid(row=2, column=1, sticky="w", padx=(12,0), pady=(6,0))

        # CSV export button for full report (analysis details + logs)
        csv_btn = ttk.Button(exec_fr, text="Save Report as CSV", command=self._on_save_csv)
        csv_btn.grid(row=0, column=3, rowspan=2, padx=(12,0))
        Tooltip(csv_btn, "Save the analysis details and sandbox logs into a CSV report file.")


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

    # ------------------ Graph popup and CSV export ------------------
    def _on_show_graph(self):
        """Open a popup window with a styled entropy graph showing thresholds and classification.

        Uses matplotlib with a seaborn-like style when available. If matplotlib is not present,
        shows a friendly message asking the user to install it.
        """
        if not self.plt:
            messagebox.showinfo("Plot unavailable", "Matplotlib is not installed. Install matplotlib to view the graph.")
            return

        # attempt to get current entropy value from the display
        try:
            ent_text = self.entropy_var.get()
            ent_value = float(ent_text.split(":")[-1].strip())
        except Exception:
            ent_value = None

        # create popup window
        popup = tk.Toplevel(self.root)
        popup.title("Entropy Graph")
        popup.geometry("640x400")

        # use a clean style
        try:
            self.plt.style.use("seaborn-v0_8-darkgrid")
        except Exception:
            pass

        fig = self.plt.Figure(figsize=(6,3.5), dpi=100)
        ax = fig.add_subplot(111)
        ax.set_ylim(0, 8)
        ax.set_ylabel("Entropy (bits/byte)")
        ax.set_title("File Entropy and Classification")
        ax.grid(True, alpha=0.6)

        # Plot the entropy value as a bar if available
        if ent_value is not None:
            color = "#2ca02c" if analyzer.classify_entropy(ent_value) == "Safe" else ("orange" if analyzer.classify_entropy(ent_value) == "Suspicious" else "red")
            ax.bar([0], [ent_value], color=color, width=0.4)
            ax.text(0, ent_value + 0.08, f"{ent_value:.3f}", ha="center")
            ax.set_xticks([])

        # threshold lines
        ax.axhline(6.5, color="#377eb8", linestyle="--", linewidth=1, label="Safe/Suspicious threshold (6.5)")
        ax.axhline(7.5, color="#e41a1c", linestyle="--", linewidth=1, label="Suspicious/Malicious threshold (7.5)")
        ax.legend(loc="upper right")

        canvas = self.FigureCanvasTkAgg(fig, master=popup)
        canvas.get_tk_widget().pack(fill="both", expand=True)
        canvas.draw()

    def _on_save_csv(self):
        """Save the current analysis + logs into a CSV file.

        Columns: File Name, Entropy, Classification, File Size, File Type, Date, Execution Time, Sandbox Logs
        """
        if not self.filepath:
            messagebox.showwarning("No data to save", "Please analyze a file first before saving a report.")
            return

        save_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files","*.csv")])
        if not save_path:
            return

        # Gather values; use current displayed values to be consistent with UI
        file_name = os.path.basename(self.filepath)
        entropy_text = self.entropy_var.get().replace("Entropy:", "").strip()
        try:
            entropy_val = float(entropy_text)
        except Exception:
            entropy_val = ""
        classification = self.class_label.cget("text").replace("Classification:", "").strip()
        size = self.exec_size_var.get().replace("Size:", "").strip()
        ftype = self.exec_type_var.get().replace("Type:", "").strip()
        date = self.exec_date_var.get().replace("Date analyzed:", "").strip()
        duration = self.exec_duration_var.get().replace("Execution time:", "").strip()
        logs_joined = "\n".join(self.log_lines)

        # write CSV
        try:
            with open(save_path, "w", newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=["File Name", "Entropy", "Classification", "File Size", "File Type", "Date", "Execution Time", "Sandbox Logs"])
                writer.writeheader()
                writer.writerow({
                    "File Name": file_name,
                    "Entropy": entropy_val,
                    "Classification": classification,
                    "File Size": size,
                    "File Type": ftype,
                    "Date": date,
                    "Execution Time": duration,
                    "Sandbox Logs": logs_joined,
                })
            messagebox.showinfo("Saved", f"Report saved to: {save_path}")
        except Exception as e:
            messagebox.showerror("Save error", f"Failed to save CSV: {e}")

    # ------------------ Execution details helpers ------------------
    def _format_size(self, size_bytes: int) -> str:
        """Return human-friendly size string for bytes."""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        for unit in ["KB", "MB", "GB", "TB"]:
            size_bytes /= 1024.0
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
        return f"{size_bytes:.2f} PB"

    def _update_execution_details(self, details: dict):
        """Update execution details section from a dictionary of values.

        Expected keys: name, path, size, ftype, date, duration
        """
        try:
            self.exec_name_var.set(f"File name: {details.get('name','N/A')}")
            self.exec_path_var.set(f"Path: {details.get('path','N/A')}")
            self.exec_size_var.set(f"Size: {details.get('size','N/A')}")
            self.exec_type_var.set(f"Type: {details.get('ftype','N/A')}")
            self.exec_date_var.set(f"Date analyzed: {details.get('date','N/A')}")
            self.exec_duration_var.set(f"Execution time: {details.get('duration','N/A')}")
        except Exception:
            # be tolerant: don't allow UI update failures to crash the app
            pass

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

    def _on_start_monitoring(self):
        """Start 10-second real-time system monitoring in background thread."""
        if self.monitoring_active:
            messagebox.showinfo("Already running", "Monitoring is already in progress.")
            return
        
        self.monitoring_active = True
        self._set_status("Monitoring system metrics...")
        t = threading.Thread(target=self._do_monitoring_thread, daemon=True)
        t.start()
        self.progress.start(10)

    def _on_refresh_metrics(self):
        """Get current system metrics and update display immediately."""
        metrics = sandbox.get_system_metrics()
        
        if metrics["error"]:
            self.rt_cpu_var.set("CPU: N/A")
            self.rt_mem_var.set("Memory: N/A")
            self.rt_proc_var.set("Processes: N/A")
            self._append_log(format_log(f"Metrics unavailable: {metrics['error']}"))
        else:
            self.rt_cpu_var.set(f"CPU: {metrics['cpu_percent']:.1f}%")
            self.rt_mem_var.set(f"Memory: {metrics['memory_percent']:.1f}%")
            self.rt_proc_var.set(f"Processes: {metrics['process_count']}")
            self._append_log(format_log(f"System metrics refreshed: CPU {metrics['cpu_percent']:.1f}%, Memory {metrics['memory_percent']:.1f}%"))

    # ------------------ worker thread functions ------------------
    def _do_analysis_thread(self, filepath: str):
        try:
            self.ui_queue.put((self._append_log, (format_log("Starting entropy analysis..."),)))
            start = time.time()
            ent = analyzer.shannon_entropy(filepath)
            cls = analyzer.classify_entropy(ent)
            end = time.time()

            # schedule UI updates
            self.ui_queue.put((self._set_entropy_display, (ent, cls)))
            self.ui_queue.put((self._append_log, (format_log(f"Analysis complete: entropy={ent:.4f}, class={cls}"),)))
            # update plot if available
            if self.plt and self.plot_ax:
                self.ui_queue.put((self._update_plot, (ent,)))

            # prepare and push execution details
            try:
                size_bytes = os.path.getsize(filepath)
                size_str = self._format_size(size_bytes)
            except Exception:
                size_str = "N/A"
            name = os.path.basename(filepath)
            ftype = os.path.splitext(filepath)[1] or "(no ext)"
            date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            duration = end - start
            duration_str = f"{duration:.2f} s"
            details = {"name": name, "path": filepath, "size": size_str, "ftype": ftype, "date": date_str, "duration": duration_str}
            self.ui_queue.put((self._update_execution_details, (details,)))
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
            start = time.time()

            def cb(line: str):
                # called from sandbox thread; forward to UI queue for thread-safety
                self.ui_queue.put((self._append_log, (line,)))

            logs = sandbox.run_sandbox_simulation(filepath, cb)
            end = time.time()
            # store logs for save
            self.log_lines.extend(logs)
            self.ui_queue.put((self._append_log, (format_log("Sandbox run completed."),)))

            # prepare and push execution details (update duration)
            try:
                size_bytes = os.path.getsize(filepath)
                size_str = self._format_size(size_bytes)
            except Exception:
                size_str = "N/A"
            name = os.path.basename(filepath)
            ftype = os.path.splitext(filepath)[1] or "(no ext)"
            date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            duration = end - start
            duration_str = f"{duration:.2f} s"
            details = {"name": name, "path": filepath, "size": size_str, "ftype": ftype, "date": date_str, "duration": duration_str}
            self.ui_queue.put((self._update_execution_details, (details,)))

            self.ui_queue.put((self._set_status, ("Simulation complete",)))
        except Exception as e:
            self.ui_queue.put((self._append_log, (format_log(f"Sandbox error: {e}"),)))
            self.ui_queue.put((self._set_status, ("Error during simulation",)))
        finally:
            self.ui_queue.put((self.progress.stop, ()))

    def _do_monitoring_thread(self):
        """Worker thread for real-time system monitoring.
        
        Monitors actual system metrics (CPU, memory, processes) for 10 seconds
        and updates the UI with live data.
        """
        try:
            def cb(line: str):
                # Forward log entries to UI queue
                self.ui_queue.put((self._append_log, (line,)))
            
            # Run 10-second monitoring with 1-second intervals
            logs = sandbox.run_realtime_monitoring(cb, duration=10, interval=1.0)
            self.log_lines.extend(logs)
            
            # Update final metrics display
            final_metrics = sandbox.get_system_metrics()
            if not final_metrics["error"]:
                self.ui_queue.put((self._update_rt_display, (final_metrics,)))
            
            self.ui_queue.put((self._set_status, ("Monitoring complete",)))
        except Exception as e:
            self.ui_queue.put((self._append_log, (format_log(f"Monitoring error: {e}"),)))
            self.ui_queue.put((self._set_status, ("Error during monitoring",)))
        finally:
            self.monitoring_active = False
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

    def _update_rt_display(self, metrics: dict):
        """Update the real-time monitoring display with system metrics.
        
        Args:
            metrics: Dictionary containing cpu_percent, memory_percent, and process_count
        """
        try:
            self.rt_cpu_var.set(f"CPU: {metrics['cpu_percent']:.1f}%")
            self.rt_mem_var.set(f"Memory: {metrics['memory_percent']:.1f}%")
            self.rt_proc_var.set(f"Processes: {metrics['process_count']}")
        except Exception:
            pass


if __name__ == "__main__":
    root = tk.Tk()
    gui = SandboxGUI(root)
    root.mainloop()
