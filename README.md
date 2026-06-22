# SimOS — Simulated Operating System
### College Project | Python + Tkinter

---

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


## 🛠️ Extending the Project

- **Add Semaphores**: use `threading.Semaphore` for producer-consumer demo
- **Add Memory Management**: simulate page tables with a dict
- **Add Deadlock**: create circular wait between threads and detect it
- **Persist drive**: use `json` to save/load virtual drive to disk
- **Add SJF**: Shortest Job First is a 3-line change to `CPUScheduler._pick()`
