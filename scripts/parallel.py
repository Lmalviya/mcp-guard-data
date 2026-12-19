"""Run jobs on several GPUs at once: one worker per GPU pulls the next job from a shared queue.

A job is a list of shell commands run in order inside one process environment pinned to that worker's GPU
(CUDA_VISIBLE_DEVICES), so each training/eval process sees exactly one GPU. Put long jobs first: the queue is
greedy, so longest-first gives the best balance. A failed job is reported and the worker moves on.

    from parallel import Job, run
    run([Job("g1_base", ["python scripts/train.py ...", "python scripts/evaluate.py ..."]), ...])
"""
import os, queue, re, subprocess, threading, time
from dataclasses import dataclass, field
from pathlib import Path

SHOW = ("[eval]", "[trunc]", "[chunk]", "done in", "wrote", "train ", "Error", "error:")


@dataclass
class Job:
    name: str
    cmds: list
    after: object = None          # optional callable run after the commands succeed
    status: str = field(default="pending")
    minutes: float = 0.0


def gpu_ids():
    try:
        out = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout
        n = len(re.findall(r"^GPU \d+", out, re.M))
    except FileNotFoundError:
        n = 0
    return [str(i) for i in range(n)] or ["cpu"]


def run(jobs, gpus=None, logdir="logs", show=SHOW, step_every=200):
    gpus = gpus or gpu_ids()
    Path(logdir).mkdir(exist_ok=True)
    q = queue.Queue()
    for j in jobs:
        q.put(j)
    lock = threading.Lock()

    def say(tag, msg):
        with lock:
            print(f"[{tag}] {msg}", flush=True)

    def worker(g):
        tag = f"gpu{g}" if g != "cpu" else "cpu"
        env = dict(os.environ)
        if g != "cpu":
            env["CUDA_VISIBLE_DEVICES"] = g
        while True:
            try:
                j = q.get_nowait()
            except queue.Empty:
                return
            t0 = time.time(); j.status = "running"
            say(tag, f"START {j.name}")
            log = open(Path(logdir) / f"{j.name}.log", "w", buffering=1)   # line-buffered: tail -f works
            try:
                for cmd in j.cmds:
                    log.write(f"$ {cmd}\n"); log.flush()
                    p = subprocess.Popen(cmd, shell=True, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                    tail = []
                    for line in p.stdout:
                        log.write(line); tail = (tail + [line])[-25:]
                        m = re.match(r"step (\d+)/", line)
                        if any(k in line for k in show) or (m and int(m.group(1)) % step_every == 0):
                            say(tag, f"{j.name}: {line.rstrip()}")
                    if p.wait():
                        raise RuntimeError(f"exit {p.returncode} in: {cmd}\n" + "".join(tail))
                if j.after:
                    j.after()
                j.status = "ok"
            except Exception as e:
                j.status = "FAILED"
                say(tag, f"FAILED {j.name}: {e}")
            finally:
                log.close()
                j.minutes = round((time.time() - t0) / 60, 1)
                say(tag, f"END {j.name} [{j.status}] {j.minutes} min  (full log: {logdir}/{j.name}.log)")

    print(f"{len(jobs)} jobs on {len(gpus)} worker(s): {', '.join(gpus)}", flush=True)
    ts = [threading.Thread(target=worker, args=(g,)) for g in gpus]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    print("\n".join(f"{j.status:7s} {j.minutes:6.1f} min  {j.name}" for j in jobs))
    return jobs
