# SimOS — Simulated Operating System
### College Project | Python + Tkinter

---

## 📌 Language Choice: **Python 3**

| Option | Why we chose / rejected |
|--------|------------------------|
| **Python 3** ✅ | Built-in `threading`, `tkinter` GUI, runs on Windows/Mac/Linux with zero install |
| C / C++ | Great for real OS but requires cross-compiler, GRUB bootloader, no GUI easily |
| Java | Good but heavier setup, Swing is outdated |
| Assembly | Real OS territory — too complex for a demo project |

Python lets you **show all 7 OS concepts clearly** in a single GUI app that runs in class on any laptop.

---

## 🚀 How to Run

### Requirements
- Python 3.8 or newer (comes pre-installed on most systems)
- No extra packages needed — only stdlib is used

### Windows
```
python simos.py
```
or double-click `simos.py` if Python is associated with .py files.

### macOS / Linux
```
python3 simos.py
```

### If tkinter is missing (rare on Linux):
```
sudo apt install python3-tk      # Ubuntu/Debian
sudo dnf install python3-tkinter # Fedora
```

---

## 🗺️ Feature Map

| Feature | Where in code | How to demo in class |
|---------|--------------|----------------------|
| **1. Boot System** | `BootSystem` class | Watch the ⚡ Boot tab on launch — BIOS POST → Kernel load → Mount drive |
| **2. Multithreading** | `_spawn_thread()`, `threading.Thread` | Go to 🔀 Threads tab → click "Spawn 5 Threads" — watch concurrent logs |
| **3. Multitasking** | Multiple processes + scheduler loop | Add 3–4 processes, watch them switch states in 📋 Processes tab |
| **4. CPU Scheduling** | `CPUScheduler` class | Switch algorithm dropdown (Round Robin / FCFS / Priority), watch Gantt bar |
| **5. Mouse** | `<Motion>` / `<Button-1>` bindings | 🖱 I/O tab → move mouse on canvas, click to leave markers |
| **6. Keyboard** | `<Key>` binding + buffer | 🖱 I/O tab → type in text box, watch key buffer fill up |
| **7. Drive Support** | `VirtualDrive` class | 💾 Drive tab → type `ls`, `mkdir test`, `touch file.txt`, `write file.txt hello`, `cat file.txt` |

---

## 🎓 Presentation Script (5–10 min)

### Slide 1 — Intro
> "We built SimOS — a simulated operating system in Python that demonstrates 7 core OS concepts in a live GUI."

### Demo 1 — Boot (30 sec)
> "When you launch SimOS, it simulates a boot sequence — BIOS POST, memory check, kernel loading, drive mount, I/O driver init — just like a real OS."

### Demo 2 — CPU Scheduling (2 min)
> "Go to Scheduler tab. We implemented three algorithms:
> - **Round Robin**: each process gets a fixed time quantum
> - **FCFS**: first come, first served
> - **Priority**: lower number = higher priority
> The Gantt chart shows progress bars per process. Switch the dropdown live."

### Demo 3 — Multitasking (1 min)
> "Add 3 processes from the Processes tab. You can see them in Ready → Running → Terminated states. The scheduler picks the next process automatically."

### Demo 4 — Multithreading (1 min)
> "In the Threads tab, click 'Spawn 5 Threads'. Each thread runs concurrently — you can see them interleaving in the log. Python's `threading` module mirrors real OS thread scheduling."

### Demo 5 — Mouse & Keyboard (1 min)
> "The I/O tab captures real mouse coordinates and movement on the canvas. The keyboard buffer records every key you press — simulating interrupt-driven I/O."

### Demo 6 — Virtual Drive (1 min)
> "The Drive tab is a shell for our virtual file system. Type `ls`, `mkdir`, `touch`, `write`, `cat` — it's a tree-based in-memory drive."

### Closing
> "All 7 OS concepts — boot, multithreading, multitasking, CPU scheduling, mouse, keyboard, drive — in one Python app."

---

## 📂 File Structure

```
SimOS/
└── simos.py          ← entire project (single file, ~500 lines)
```

---

## 🛠️ Extending the Project (if asked by professor)

- **Add Semaphores**: use `threading.Semaphore` for producer-consumer demo
- **Add Memory Management**: simulate page tables with a dict
- **Add Deadlock**: create circular wait between threads and detect it
- **Persist drive**: use `json` to save/load virtual drive to disk
- **Add SJF**: Shortest Job First is a 3-line change to `CPUScheduler._pick()`
