import threading
import time
import queue
import random
from collections import deque
from datetime import datetime

try:
    import tkinter as tk
    from tkinter import ttk, scrolledtext, messagebox
    tk_import_error = None
except Exception as e:
    tk = None
    ttk = None
    scrolledtext = None
    messagebox = None
    tk_import_error = e

from simos.boot import BootSystem
from simos.drive import VirtualDrive
from simos.process import Process, CPUScheduler
from simos.utils import ts

if tk:
    class SimOS(tk.Tk):
        def __init__(self):
            super().__init__()
            self.title("SimOS — Simulated Operating System")
            self.geometry("1100x720")
            self.configure(bg="#0d1117")
            self.resizable(True, True)

            self.drive     = VirtualDrive()
            self._log_q    = queue.Queue()
            self.scheduler = None
            self.key_buffer = deque(maxlen=20)

            self.mouse_x = 0
            self.mouse_y = 0
            self.bind("<Motion>", self._on_mouse_move)
            self.bind("<Button-1>", self._on_mouse_click)
            self.bind("<Key>", self._on_key)

            self._build_ui()
            self._start_log_pump()
            self._boot()

        def _build_ui(self):
            bar = tk.Frame(self, bg="#161b22", height=36)
            bar.pack(fill="x")
            tk.Label(bar, text="  SimOS v1.0", bg="#161b22", fg="#58a6ff",
                     font=("Consolas", 13, "bold")).pack(side="left")
            self._clock_lbl = tk.Label(bar, text="", bg="#161b22", fg="#8b949e",
                                       font=("Consolas", 11))
            self._clock_lbl.pack(side="right", padx=10)
            self._update_clock()

            style = ttk.Style(self)
            style.theme_use("default")
            style.configure("TNotebook",       background="#0d1117", borderwidth=0)
            style.configure("TNotebook.Tab",   background="#161b22", foreground="#8b949e",
                            font=("Consolas", 10), padding=[12, 5])
            style.map("TNotebook.Tab",
                      background=[("selected", "#21262d")],
                      foreground=[("selected", "#f0f6fc")])

            nb = ttk.Notebook(self)
            nb.pack(fill="both", expand=True, padx=6, pady=6)

            self._tab_boot    = self._make_tab(nb, "⚡ Boot")
            self._tab_sched   = self._make_tab(nb, "⚙ Scheduler")
            self._tab_proc    = self._make_tab(nb, "📋 Processes")
            self._tab_thread  = self._make_tab(nb, "🔀 Threads")
            self._tab_io      = self._make_tab(nb, "🖱 I/O")
            self._tab_drive   = self._make_tab(nb, "💾 Drive")
            self._tab_log     = self._make_tab(nb, "📜 Kernel Log")

            self._build_boot_tab()
            self._build_sched_tab()
            self._build_proc_tab()
            self._build_thread_tab()
            self._build_io_tab()
            self._build_drive_tab()
            self._build_log_tab()

        def _make_tab(self, nb, label):
            f = tk.Frame(nb, bg="#0d1117")
            nb.add(f, text=label)
            return f

        def _build_boot_tab(self):
            f = self._tab_boot
            tk.Label(f, text="System Boot Log", bg="#0d1117", fg="#58a6ff",
                     font=("Consolas", 13, "bold")).pack(pady=(12, 4))
            self._boot_log = scrolledtext.ScrolledText(
                f, bg="#010409", fg="#3fb950", font=("Consolas", 11),
                insertbackground="#3fb950", relief="flat", state="disabled")
            self._boot_log.pack(fill="both", expand=True, padx=12, pady=8)

            self._boot_bar  = ttk.Progressbar(f, mode="determinate", maximum=100)
            self._boot_bar.pack(fill="x", padx=12, pady=(0, 8))
            self._boot_status = tk.Label(f, text="Initializing...", bg="#0d1117",
                                         fg="#8b949e", font=("Consolas", 10))
            self._boot_status.pack()

        def _build_sched_tab(self):
            f = self._tab_sched
            tk.Label(f, text="CPU Scheduler", bg="#0d1117", fg="#58a6ff",
                     font=("Consolas", 13, "bold")).pack(pady=(12, 4))

            ctrl = tk.Frame(f, bg="#0d1117")
            ctrl.pack(fill="x", padx=14)

            tk.Label(ctrl, text="Algorithm:", bg="#0d1117", fg="#c9d1d9",
                     font=("Consolas", 11)).grid(row=0, column=0, sticky="w")
            self._algo_var = tk.StringVar(value="Round Robin")
            combo = ttk.Combobox(ctrl, textvariable=self._algo_var,
                                 values=CPUScheduler.ALGORITHMS, state="readonly", width=16)
            combo.grid(row=0, column=1, padx=6)
            combo.bind("<<ComboboxSelected>>", self._change_algo)

            tk.Label(ctrl, text="RR Quantum:", bg="#0d1117", fg="#c9d1d9",
                     font=("Consolas", 11)).grid(row=0, column=2, padx=(18, 4), sticky="w")
            self._quantum_var = tk.IntVar(value=3)
            tk.Spinbox(ctrl, from_=1, to=10, textvariable=self._quantum_var,
                       width=5, command=self._change_quantum,
                       bg="#161b22", fg="#c9d1d9", buttonbackground="#21262d").grid(row=0, column=3)

            tk.Label(f, text="Gantt Chart", bg="#0d1117", fg="#8b949e",
                     font=("Consolas", 10)).pack(anchor="w", padx=14, pady=(12, 2))
            self._gantt = tk.Canvas(f, bg="#010409", height=60, relief="flat",
                                    highlightthickness=0)
            self._gantt.pack(fill="x", padx=14)

            cols = ("PID", "Name", "Burst", "Remaining", "Priority", "State", "TAT", "Wait")
            self._proc_tree = ttk.Treeview(f, columns=cols, show="headings", height=12)
            for c in cols:
                self._proc_tree.heading(c, text=c)
                self._proc_tree.column(c, width=100, anchor="center")
            scroll = ttk.Scrollbar(f, orient="vertical", command=self._proc_tree.yview)
            self._proc_tree.configure(yscroll=scroll.set)
            self._proc_tree.pack(fill="both", expand=True, padx=14, pady=8, side="left")
            scroll.pack(side="right", fill="y", pady=8)

        def _build_proc_tab(self):
            f = self._tab_proc
            tk.Label(f, text="Process Manager", bg="#0d1117", fg="#58a6ff",
                     font=("Consolas", 13, "bold")).pack(pady=(12, 4))

            ctrl = tk.Frame(f, bg="#0d1117")
            ctrl.pack(fill="x", padx=14, pady=4)

            fields = [("Name", 14), ("Burst (1-20)", 8), ("Priority (1-5)", 8)]
            self._pname  = tk.Entry(ctrl, width=14, bg="#161b22", fg="#c9d1d9",
                                    insertbackground="white", font=("Consolas", 11))
            self._pburst = tk.Entry(ctrl, width=8,  bg="#161b22", fg="#c9d1d9",
                                    insertbackground="white", font=("Consolas", 11))
            self._ppri   = tk.Entry(ctrl, width=8,  bg="#161b22", fg="#c9d1d9",
                                    insertbackground="white", font=("Consolas", 11))

            for i, (lbl, _) in enumerate(fields):
                tk.Label(ctrl, text=lbl, bg="#0d1117", fg="#8b949e",
                         font=("Consolas", 10)).grid(row=0, column=i*2, padx=(8, 2))
            self._pname .grid(row=0, column=1)
            self._pburst.grid(row=0, column=3, padx=(0, 6))
            self._ppri  .grid(row=0, column=5)

            tk.Button(ctrl, text="  ＋ Add Process  ", command=self._add_process,
                      bg="#238636", fg="white", font=("Consolas", 10, "bold"),
                      relief="flat", cursor="hand2").grid(row=0, column=6, padx=10)
            tk.Button(ctrl, text="  Auto-Add 3  ", command=self._auto_add,
                      bg="#1f6feb", fg="white", font=("Consolas", 10),
                      relief="flat", cursor="hand2").grid(row=0, column=7, padx=4)

            self._plog = scrolledtext.ScrolledText(f, bg="#010409", fg="#c9d1d9",
                                                   font=("Consolas", 10), state="disabled",
                                                   relief="flat", height=20)
            self._plog.pack(fill="both", expand=True, padx=14, pady=8)

        def _build_thread_tab(self):
            f = self._tab_thread
            tk.Label(f, text="Multithreading Demo", bg="#0d1117", fg="#58a6ff",
                     font=("Consolas", 13, "bold")).pack(pady=(12, 4))
            tk.Label(f, text="Launch worker threads and watch them run concurrently",
                     bg="#0d1117", fg="#8b949e", font=("Consolas", 10)).pack()

            ctrl = tk.Frame(f, bg="#0d1117")
            ctrl.pack(pady=8)
            tk.Button(ctrl, text="  Spawn Thread  ", command=self._spawn_thread,
                      bg="#1f6feb", fg="white", font=("Consolas", 11),
                      relief="flat", cursor="hand2").pack(side="left", padx=6)
            tk.Button(ctrl, text="  Spawn 5 Threads  ", command=self._spawn_5,
                      bg="#6e40c9", fg="white", font=("Consolas", 11),
                      relief="flat", cursor="hand2").pack(side="left", padx=6)
            tk.Button(ctrl, text="  Clear  ", command=self._clear_thread_log,
                      bg="#30363d", fg="white", font=("Consolas", 11),
                      relief="flat", cursor="hand2").pack(side="left", padx=6)

            self._thread_frame = tk.Frame(f, bg="#0d1117")
            self._thread_frame.pack(fill="both", expand=True, padx=14)

            self._thread_log = scrolledtext.ScrolledText(
                self._thread_frame, bg="#010409", fg="#e3b341", font=("Consolas", 10),
                state="disabled", relief="flat")
            self._thread_log.pack(fill="both", expand=True)

            self._thread_status = tk.Label(f, text="Active Threads: 0",
                                           bg="#0d1117", fg="#58a6ff",
                                           font=("Consolas", 11))
            self._thread_status.pack(pady=4)
            self._active_threads = 0

        def _build_io_tab(self):
            f = self._tab_io
            tk.Label(f, text="I/O — Mouse & Keyboard", bg="#0d1117", fg="#58a6ff",
                     font=("Consolas", 13, "bold")).pack(pady=(12, 4))

            row1 = tk.Frame(f, bg="#0d1117")
            row1.pack(fill="x", padx=14, pady=6)

            mp = tk.LabelFrame(row1, text=" Mouse ", bg="#0d1117", fg="#58a6ff",
                               font=("Consolas", 11), bd=1, relief="solid")
            mp.pack(side="left", fill="both", expand=True, padx=(0, 6))

            self._mouse_lbl = tk.Label(mp, text="X: 0   Y: 0", bg="#0d1117",
                                       fg="#3fb950", font=("Consolas", 14))
            self._mouse_lbl.pack(pady=4)

            self._click_lbl = tk.Label(mp, text="No click yet", bg="#0d1117",
                                       fg="#8b949e", font=("Consolas", 11))
            self._click_lbl.pack()

            self._mouse_canvas = tk.Canvas(mp, bg="#010409", width=300, height=180,
                                           cursor="crosshair", highlightthickness=0)
            self._mouse_canvas.pack(pady=8, padx=8)
            self._mouse_canvas.bind("<Motion>",   self._canvas_mouse)
            self._mouse_canvas.bind("<Button-1>", self._canvas_click)
            self._dot = self._mouse_canvas.create_oval(148, 88, 152, 92, fill="#3fb950")

            kp = tk.LabelFrame(row1, text=" Keyboard ", bg="#0d1117", fg="#58a6ff",
                               font=("Consolas", 11), bd=1, relief="solid")
            kp.pack(side="left", fill="both", expand=True, padx=(6, 0))

            tk.Label(kp, text="Click here & type:", bg="#0d1117",
                     fg="#8b949e", font=("Consolas", 10)).pack(pady=(6, 2))
            self._key_entry = tk.Entry(kp, bg="#161b22", fg="#c9d1d9", font=("Consolas", 13),
                                       insertbackground="white", relief="flat", width=24)
            self._key_entry.pack(pady=4, padx=8)
            self._key_entry.bind("<Key>", self._on_entry_key)

            tk.Label(kp, text="Key Buffer:", bg="#0d1117", fg="#8b949e",
                     font=("Consolas", 10)).pack(pady=(8, 2))
            self._key_buf_lbl = tk.Label(kp, text="", bg="#0d1117", fg="#e3b341",
                                         font=("Consolas", 11), wraplength=280)
            self._key_buf_lbl.pack(padx=8)

            tk.Label(kp, text="Last Key:", bg="#0d1117", fg="#8b949e",
                     font=("Consolas", 10)).pack(pady=(10, 2))
            self._last_key_lbl = tk.Label(kp, text="—", bg="#0d1117", fg="#f78166",
                                          font=("Consolas", 14, "bold"))
            self._last_key_lbl.pack()

        def _build_drive_tab(self):
            f = self._tab_drive
            tk.Label(f, text="Virtual Drive (VD0) — File System Shell",
                     bg="#0d1117", fg="#58a6ff", font=("Consolas", 13, "bold")).pack(pady=(12, 4))

            self._drive_out = scrolledtext.ScrolledText(
                f, bg="#010409", fg="#3fb950", font=("Consolas", 11),
                state="disabled", relief="flat", height=22)
            self._drive_out.pack(fill="both", expand=True, padx=14, pady=(4, 2))

            inp_f = tk.Frame(f, bg="#0d1117")
            inp_f.pack(fill="x", padx=14, pady=(2, 10))

            tk.Label(inp_f, text="$ ", bg="#0d1117", fg="#3fb950",
                     font=("Consolas", 12, "bold")).pack(side="left")
            self._drive_entry = tk.Entry(inp_f, bg="#161b22", fg="#c9d1d9",
                                         font=("Consolas", 12), insertbackground="white",
                                         relief="flat")
            self._drive_entry.pack(side="left", fill="x", expand=True)
            self._drive_entry.bind("<Return>", self._run_drive_cmd)
            tk.Button(inp_f, text="Run", command=self._run_drive_cmd,
                      bg="#238636", fg="white", font=("Consolas", 10),
                      relief="flat", cursor="hand2").pack(side="left", padx=6)

            self._drive_print("SimOS Virtual Drive Shell")
            self._drive_print("Commands: ls  cd <dir>  pwd  mkdir <name>  touch <name>  write <name> <content>  cat <name>  rm <name>  help")
            self._drive_print(f"cwd: {self.drive.pwd()}\n")

        def _build_log_tab(self):
            f = self._tab_log
            tk.Label(f, text="Kernel Log", bg="#0d1117", fg="#58a6ff",
                     font=("Consolas", 13, "bold")).pack(pady=(12, 4))
            self._kernel_log = scrolledtext.ScrolledText(
                f, bg="#010409", fg="#3fb950", font=("Consolas", 10),
                insertbackground="white", state="disabled", relief="flat")
            self._kernel_log.pack(fill="both", expand=True, padx=14, pady=8)
            tk.Button(f, text="Clear Log", command=self._clear_klog,
                      bg="#30363d", fg="white", font=("Consolas", 10),
                      relief="flat", cursor="hand2").pack(pady=(0, 8))

        def _boot(self):
            self._boot_step = 0
            BootSystem().run(self._boot_line, self._boot_done)

        def _boot_line(self, msg):
            self.after(0, self._append_boot, msg)

        def _append_boot(self, msg):
            self._boot_log.config(state="normal")
            self._boot_log.insert("end", msg + "\n")
            self._boot_log.see("end")
            self._boot_log.config(state="disabled")
            self._boot_step += 1
            pct = int(self._boot_step / len(BootSystem.STEPS) * 100)
            self._boot_bar["value"] = pct
            self._boot_status.config(text=f"Loading... {pct}%")
            self._klog(msg)

        def _boot_done(self):
            self.after(0, self._finish_boot)

        def _finish_boot(self):
            self._boot_status.config(text="✅  Boot complete — SimOS is running", fg="#3fb950")
            self.scheduler = CPUScheduler(self._klog, lambda: self.after(0, self._refresh_table))
            self.scheduler.start()
            self._klog("[Kernel] Scheduler started. System ready.")

        def _add_process(self):
            if not self.scheduler:
                messagebox.showwarning("Boot", "Please wait for boot to complete.")
                return
            name  = self._pname.get().strip()  or f"proc_{random.randint(100,999)}"
            try:
                burst = int(self._pburst.get())
                if not 1 <= burst <= 20: raise ValueError
            except ValueError:
                burst = random.randint(3, 12)
            try:
                pri = int(self._ppri.get())
                if not 1 <= pri <= 5: raise ValueError
            except ValueError:
                pri = random.randint(1, 5)

            proc = Process(name, burst, pri)
            self.scheduler.add_process(proc)
            self._plog_write(f"[{ts()}] Added: PID={proc.pid} name={proc.name} burst={burst} pri={pri}")
            self._pname.delete(0, "end")
            self._pburst.delete(0, "end")
            self._ppri.delete(0, "end")

        def _auto_add(self):
            names = ["chrome", "notepad", "python", "simos", "bash", "nginx", "redis"]
            for _ in range(3):
                n = random.choice(names)
                b = random.randint(3, 15)
                p = random.randint(1, 5)
                proc = Process(n, b, p)
                if self.scheduler:
                    self.scheduler.add_process(proc)
                    self._plog_write(f"[{ts()}] Auto-added: PID={proc.pid} {n} burst={b} pri={p}")

        def _refresh_table(self):
            if not self.scheduler:
                return
            for row in self._proc_tree.get_children():
                self._proc_tree.delete(row)
            with self.scheduler._lock:
                procs = list(self.scheduler.processes)
                running = self.scheduler.running_pid
            for p in procs:
                tag = ""
                if p.state == "Running":     tag = "run"
                elif p.state == "Terminated": tag = "done"
                self._proc_tree.insert("", "end", values=(
                    p.pid, p.name, p.burst, p.remaining, p.priority,
                    p.state, p.turnaround, p.waiting
                ), tags=(tag,))
            self._proc_tree.tag_configure("run",  background="#0d2b12", foreground="#3fb950")
            self._proc_tree.tag_configure("done", background="#0d1f35", foreground="#58a6ff")
            self._draw_gantt(procs, running)

        def _draw_gantt(self, procs, running_pid):
            c = self._gantt
            c.delete("all")
            w = c.winfo_width() or 700
            if not procs:
                return
            bar_w = max(20, (w - 20) // max(len(procs), 1))
            colors = ["#58a6ff","#3fb950","#e3b341","#f78166","#bc8cff","#39d353","#ff7b72"]
            for i, p in enumerate(procs):
                x0 = 10 + i * bar_w
                x1 = x0 + bar_w - 2
                fill = "#238636" if p.pid == running_pid else ("#1f6feb" if p.state != "Terminated" else "#21262d")
                c.create_rectangle(x0, 8, x1, 50, fill=fill, outline="")
                pct = 1 - p.remaining / p.burst if p.burst else 1
                c.create_rectangle(x0, 50 - int(42 * pct), x1, 50, fill=colors[i % len(colors)], outline="")
                c.create_text(x0 + bar_w//2, 30, text=f"P{p.pid}", fill="white",
                              font=("Consolas", 8))

        def _change_algo(self, _=None):
            if self.scheduler:
                self.scheduler.algorithm = self._algo_var.get()
                self._klog(f"[Scheduler] Algorithm changed to {self.scheduler.algorithm}")

        def _change_quantum(self):
            if self.scheduler:
                self.scheduler.quantum = self._quantum_var.get()

        def _spawn_thread(self):
            tid = threading.active_count()
            name = f"Worker-{tid}"
            self._active_threads += 1
            self._thread_status.config(text=f"Active Threads: {self._active_threads}")
            t = threading.Thread(target=self._worker_thread, args=(name,), daemon=True)
            t.start()

        def _spawn_5(self):
            for _ in range(5):
                self._spawn_thread()
                time.sleep(0.05)

        def _worker_thread(self, name):
            steps = random.randint(3, 8)
            self._tlog(f"[{name}] Started — {steps} work units")
            for i in range(1, steps + 1):
                delay = random.uniform(0.2, 0.7)
                time.sleep(delay)
                self._tlog(f"[{name}] Unit {i}/{steps} done  (slept {delay:.2f}s)")
            self._tlog(f"[{name}] ✓ Finished")
            self.after(0, self._dec_thread)

        def _dec_thread(self):
            self._active_threads = max(0, self._active_threads - 1)
            self._thread_status.config(text=f"Active Threads: {self._active_threads}")

        def _tlog(self, msg):
            self.after(0, self._append_tlog, msg)

        def _append_tlog(self, msg):
            self._thread_log.config(state="normal")
            self._thread_log.insert("end", f"[{ts()}] {msg}\n")
            self._thread_log.see("end")
            self._thread_log.config(state="disabled")

        def _clear_thread_log(self):
            self._thread_log.config(state="normal")
            self._thread_log.delete("1.0", "end")
            self._thread_log.config(state="disabled")

        def _on_mouse_move(self, e):
            self.mouse_x, self.mouse_y = e.x, e.y
            try:
                self._mouse_lbl.config(text=f"X: {e.x}   Y: {e.y}")
            except Exception:
                pass

        def _on_mouse_click(self, e):
            try:
                self._click_lbl.config(text=f"Click at ({e.x}, {e.y})")
            except Exception:
                pass

        def _canvas_mouse(self, e):
            self._mouse_canvas.coords(self._dot, e.x-4, e.y-4, e.x+4, e.y+4)
            self._mouse_lbl.config(text=f"X: {e.x}   Y: {e.y}")

        def _canvas_click(self, e):
            self._click_lbl.config(text=f"🖱 Click at ({e.x}, {e.y})")
            self._mouse_canvas.create_oval(e.x-6, e.y-6, e.x+6, e.y+6,
                                           outline="#f78166", width=2)

        def _on_key(self, e):
            if e.char:
                self.key_buffer.append(e.char)

        def _on_entry_key(self, e):
            if e.char:
                self.key_buffer.append(e.char)
                self._last_key_lbl.config(text=repr(e.char))
                self._key_buf_lbl.config(text="".join(self.key_buffer))
                self._klog(f"[Keyboard] Key pressed: {repr(e.char)}")

        def _run_drive_cmd(self, _=None):
            cmd = self._drive_entry.get().strip()
            self._drive_entry.delete(0, "end")
            if not cmd:
                return
            self._drive_print(f"$ {cmd}")
            parts = cmd.split(maxsplit=2)
            op = parts[0].lower()
            try:
                if op == "ls":
                    items = self.drive.ls()
                    self._drive_print("  " + "  ".join(items) if items else "  (empty)")
                elif op == "pwd":
                    self._drive_print(self.drive.pwd())
                elif op == "cd" and len(parts) > 1:
                    self.drive.cd(parts[1])
                    self._drive_print(f"→ {self.drive.pwd()}")
                elif op == "mkdir" and len(parts) > 1:
                    self.drive.mkdir(parts[1])
                    self._drive_print(f"Directory '{parts[1]}' created.")
                elif op == "touch" and len(parts) > 1:
                    self.drive.touch(parts[1])
                    self._drive_print(f"File '{parts[1]}' created.")
                elif op == "write" and len(parts) > 2:
                    self.drive.write(parts[1], parts[2])
                    self._drive_print(f"Written to '{parts[1]}'.")
                elif op == "cat" and len(parts) > 1:
                    self._drive_print(self.drive.cat(parts[1]))
                elif op == "rm" and len(parts) > 1:
                    self.drive.delete(parts[1])
                    self._drive_print(f"'{parts[1]}' deleted.")
                elif op == "help":
                    self._drive_print("ls  cd <dir>  pwd  mkdir <name>  touch <name>  write <name> <content>  cat <name>  rm <name>")
                else:
                    self._drive_print(f"Unknown command: {op}")
            except Exception as ex:
                self._drive_print(f"Error: {ex}")
            self._drive_print(f"cwd: {self.drive.pwd()}\n")

        def _drive_print(self, msg):
            self._drive_out.config(state="normal")
            self._drive_out.insert("end", msg + "\n")
            self._drive_out.see("end")
            self._drive_out.config(state="disabled")

        def _klog(self, msg):
            self._log_q.put(f"[{ts()}] {msg}")

        def _start_log_pump(self):
            def pump():
                while True:
                    try:
                        msg = self._log_q.get(timeout=0.1)
                        self.after(0, self._append_klog, msg)
                    except queue.Empty:
                        pass
            threading.Thread(target=pump, daemon=True).start()

        def _append_klog(self, msg):
            self._kernel_log.config(state="normal")
            self._kernel_log.insert("end", msg + "\n")
            self._kernel_log.see("end")
            self._kernel_log.config(state="disabled")

        def _clear_klog(self):
            self._kernel_log.config(state="normal")
            self._kernel_log.delete("1.0", "end")
            self._kernel_log.config(state="disabled")

        def _plog_write(self, msg):
            self._plog.config(state="normal")
            self._plog.insert("end", msg + "\n")
            self._plog.see("end")
            self._plog.config(state="disabled")

        def _update_clock(self):
            self._clock_lbl.config(text=datetime.now().strftime("  %Y-%m-%d  %H:%M:%S  "))
            self.after(1000, self._update_clock)
else:
    SimOS = None
