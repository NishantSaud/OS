import threading
import time

class Process:
    _id_counter = 1

    def __init__(self, name, burst, priority=1):
        self.pid      = Process._id_counter
        Process._id_counter += 1
        self.name     = name
        self.burst    = burst
        self.remaining= burst
        self.priority = priority
        self.state    = "Ready"
        self.arrived  = time.time()
        self.started  = None
        self.finished = None
        self.thread   = None

    @property
    def turnaround(self):
        if self.finished:
            return round(self.finished - self.arrived, 2)
        return "-"

    @property
    def waiting(self):
        if self.started and self.finished:
            return round(self.turnaround - self.burst / 10, 2)
        return "-"


class CPUScheduler:
    ALGORITHMS = ["Round Robin", "FCFS", "Priority"]

    def __init__(self, log_fn, refresh_fn):
        self.algorithm   = "Round Robin"
        self.quantum     = 3
        self.processes   = []
        self.running_pid = None
        self.log         = log_fn
        self.refresh     = refresh_fn
        self._lock       = threading.Lock()
        self._active     = False
        self._thread     = None

    def add_process(self, proc):
        with self._lock:
            self.processes.append(proc)
        self.log(f"[Scheduler] Process added: {proc.name} (PID {proc.pid}, Burst={proc.burst}, Pri={proc.priority})")
        self.refresh()

    def start(self):
        if self._active:
            return
        self._active = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._active = False

    def _loop(self):
        while self._active:
            with self._lock:
                ready = [p for p in self.processes if p.state == "Ready"]
                if not ready:
                    time.sleep(0.2)
                    continue

                proc = self._pick(ready)
                proc.state = "Running"
                if proc.started is None:
                    proc.started = time.time()
                self.running_pid = proc.pid

            self.refresh()
            self.log(f"[CPU] Running PID {proc.pid} ({proc.name}) [{self.algorithm}]")

            run_time = self.quantum if self.algorithm == "Round Robin" else proc.remaining
            run_time = min(run_time, proc.remaining)

            for _ in range(run_time):
                if not self._active:
                    return
                time.sleep(0.15)
                with self._lock:
                    proc.remaining -= 1

            with self._lock:
                if proc.remaining <= 0:
                    proc.state    = "Terminated"
                    proc.finished = time.time()
                    self.log(f"[CPU] PID {proc.pid} ({proc.name}) TERMINATED  TAT={proc.turnaround}s  Wait={proc.waiting}s")
                else:
                    proc.state = "Ready"
                self.running_pid = None

            self.refresh()
            time.sleep(0.05)

    def _pick(self, ready):
        if self.algorithm == "FCFS":
            return min(ready, key=lambda p: p.arrived)
        if self.algorithm == "Priority":
            return min(ready, key=lambda p: p.priority)
        return ready[0]
