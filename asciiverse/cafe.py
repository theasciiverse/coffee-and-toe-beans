"""The café in a pseudo-terminal on any system, for play-check.py and
record-preview.py. The game's session log (LOG_LEVEL=debug, on stderr) says
what is on screen, so nothing here has to keep up with a picture of 104x84
pixels at ten frames a second.
"""
import os
import re
import signal
import subprocess
import sys
import threading
import time

WINDOWS = sys.platform == "win32"
COLS, ROWS = 104, 42
KEYS = {"up": "\x1b[A", "down": "\x1b[B", "right": "\x1b[C", "left": "\x1b[D",
        "enter": "\r", "esc": "\x1b", "quit": "\x03"}


class Cafe:
    def __init__(self, program, home, args=()):
        self.log = os.path.join(home, "cafe.log")
        open(self.log, "w").close()
        self.output = []  # (seconds since the start, text)
        self.started = time.time()
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("VTE_", "TERM_PROGRAM", "KITTY_", "WT_", "TMUX"))}
        env.update(HOME=home, USERPROFILE=home, XDG_STATE_HOME=os.path.join(home, "state"),
                   XDG_CONFIG_HOME=os.path.join(home, "config"), LOG_LEVEL="debug",
                   TERM="xterm-256color", COLORTERM="truecolor", LANG="C.UTF-8",
                   USER="player", LOGNAME="player")
        if WINDOWS:
            from winpty import PtyProcess
            command = subprocess.list2cmdline([program, *args])
            script = os.path.join(home, "cafe.cmd")
            with open(script, "w") as file:
                file.write(f"@{command} 2>\"{self.log}\"\n@exit %errorlevel%\n")
            self.pty = PtyProcess.spawn(["cmd.exe", "/c", script], dimensions=(ROWS, COLS), env=env)
        else:
            from ptyprocess import PtyProcessUnicode
            self.pty = PtyProcessUnicode.spawn(
                ["/bin/sh", "-c", 'log=$1; shift; exec "$@" 2>"$log"', "sh", self.log, program, *args],
                dimensions=(ROWS, COLS), env=env)
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        while True:
            try:
                text = self.pty.read(65536)
            except Exception:
                return
            for query, answer in (("\x1b[6n", "\x1b[1;1R"), ("\x1b[c", "\x1b[?62;22c")):
                if query in text:
                    self.pty.write(answer)
            self.output.append((time.time() - self.started, text))

    def key(self, *names, pause=0.35):
        for name in names:
            self.pty.write(KEYS[name])
            time.sleep(pause)

    def lines(self):
        with open(self.log, encoding="utf-8", errors="replace") as file:
            return file.read().splitlines()

    def state(self, field):
        for line in reversed(self.lines()):
            if "msg=state" in line and (found := re.search(rf"\b{field}=(\S+)", line)):
                return found[1]
        return ""

    def count(self, message):
        return sum(f"msg={message} " in line for line in self.lines())

    def wait(self, what, ready, seconds=20):
        end = time.time() + seconds
        while not ready():
            if time.time() > end or not self.pty.isalive():
                print("\n".join(self.lines()[-15:]))
                self.stop()
                sys.exit(f"MISSING: {what}")
            time.sleep(0.1)
        print(f"{time.time() - self.started:5.1f} s  {what}", flush=True)

    def screen(self, name, seconds=20):
        self.wait(f"screen {name}", lambda: self.state("screen") == name, seconds)

    def leaves(self, seconds=15):
        end = time.time() + seconds
        while self.pty.isalive() and time.time() < end:
            time.sleep(0.1)
        if self.pty.isalive():
            self.stop()
            sys.exit("DOES NOT EXIT")
        if self.pty.exitstatus:
            sys.exit(f"exit status {self.pty.exitstatus}")

    def stop(self):
        if self.pty.isalive():
            self.pty.terminate(force=True) if WINDOWS else self.pty.kill(signal.SIGKILL)
