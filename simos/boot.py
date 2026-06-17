import threading
import time

class BootSystem:
    STEPS = [
        ("BIOS POST",           "Power-On Self Test... checking hardware",       0.4),
        ("Memory Check",        "RAM check: 4096 MB detected",                   0.4),
        ("Drive Detection",     "Virtual Drive VD0 detected (512 MB)",           0.3),
        ("Load Kernel",         "Loading SimOS Kernel v1.0 into memory",         0.5),
        ("Init Scheduler",      "Initializing CPU Scheduler (Round Robin)",      0.3),
        ("Init Thread Manager", "Starting Thread Manager",                       0.3),
        ("Mount Drive",         "Mounting virtual drive VD0 at /",              0.3),
        ("Init I/O",            "Mouse & Keyboard drivers loaded",               0.3),
        ("Start Processes",     "Launching system processes...",                 0.4),
        ("Boot Complete",       "SimOS is ready.",                               0.2),
    ]

    def run(self, log_fn, done_fn):
        def _boot():
            for step, msg, delay in self.STEPS:
                log_fn(f"[ {step:<22}]  {msg}")
                time.sleep(delay)
            done_fn()
        t = threading.Thread(target=_boot, daemon=True)
        t.start()
