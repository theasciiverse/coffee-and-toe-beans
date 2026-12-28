#!/usr/bin/env python3
"""Records the 100x30 catalog preview, asciiverse/coffee-and-toe-beans.cast
(hub/RECORDING.md): an evening visit to cats who already know you, with the
clock running fast (--fast), so that one of them comes over within the minute.

    python3 asciiverse/record-preview.py out/coffee-and-toe-beans [out.cast] [moment ...]

The café needs 104x42 and has no smaller layout, so it is played at that size
and a window of 100x30 is cut out of every frame. The window goes up for the
view and down for the words, at the moments the session log gives. With
moments named (brie_table), it plays until a take has one of them.
Needs pyte and ptyprocess.
"""
import datetime
import json
import os
import re
import sys
import tempfile
import time

import pyte

from cafe import COLS, ROWS, Cafe

WIDTH, HEIGHT, LEFT = 100, 30, 2
FPS, TOLERANCE, LONGEST = 8, 10, 58
TOP = {"title": 5, "entering": 5, "café": 4, "drinks": 6, "talk": 12}

program = os.path.abspath(sys.argv[1])
here = os.path.dirname(os.path.abspath(__file__))
target = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "coffee-and-toe-beans.cast")
wanted = sys.argv[3:]


def play():
    """One visit: (output, [(seconds, top row)], moment)."""
    home = tempfile.mkdtemp()
    folder = os.path.join(home, "state", "coffee-and-toe-beans")
    os.makedirs(folder)
    earlier = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=45)).isoformat()
    with open(os.path.join(folder, "save-test.json"), "w") as file:
        json.dump({"version": 2, "visits": 9, "first_visit": earlier, "last_visit": earlier,
                   "seconds_in_cafe": 9000, "bonds": {"brie": 55, "hunter": 55, "mimi": 55}}, file)
    cafe = Cafe(program, home, ["--fast", "--time", "18:51", "--weather", "rain"])
    cafe.screen("title")
    time.sleep(2.5)
    cafe.key("enter")
    cafe.wait("welcome", lambda: cafe.count("arrived"))
    while cafe.state("screen") != "drinks":
        time.sleep(1.7)
        cafe.key("enter", pause=0.6)
    time.sleep(2)
    cafe.key("enter")
    cafe.wait("a drink", lambda: cafe.count("served"))
    while not cafe.count("moment") and time.time() - cafe.started < 45:
        time.sleep(0.1)
    while cafe.count("moment") and not cafe.count("answered"):
        time.sleep(3.2)
        cafe.key("enter")
    time.sleep(6)
    log, output, started = cafe.lines(), cafe.output, cafe.started
    cafe.stop()
    tops, moment = [], ""
    for line in log:
        at = datetime.datetime.fromisoformat(re.match(r"time=(\S+)", line)[1]).timestamp() - started
        if found := re.search(r"msg=state screen=(\S+)", line):
            tops.append((at, TOP.get(found[1], 4)))
        elif found := re.search(r"msg=moment id=(\S+)", line):
            moment = found[1]
    return output, tops, moment


def near(a, b):
    try:
        return all(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) <= TOLERANCE for i in (0, 2, 4))
    except ValueError:
        return a == b


def color(value, layer):
    try:
        return f"{layer};2;" + ";".join(str(int(value[i:i + 2], 16)) for i in (0, 2, 4))
    except ValueError:
        return str(layer + 1)


def frames(output, tops):
    screen = pyte.Screen(COLS, ROWS)
    stream = pyte.Stream(screen)
    shown = [[None] * WIDTH for _ in range(HEIGHT)]
    top, last, done = TOP["title"], 0.0, 0
    end = min(output[-1][0], LONGEST)
    for frame in range(1, int(end * FPS)):
        now = frame / FPS
        while done < len(output) and output[done][0] <= now:
            stream.feed(output[done][1])
            done += 1
        goal = next((row for at, row in reversed(tops) if at <= now), top)
        top += max(-2, min(2, goal - top))
        out, pen, at = [], None, None
        for y in range(HEIGHT):
            for x in range(WIDTH):
                cell = screen.buffer[y + top][x + LEFT]
                old = shown[y][x]
                if old and old[0] == cell.data and near(old[2], cell.bg) and near(old[1], cell.fg):
                    continue
                if at != (y, x):
                    out.append(f"\x1b[{y + 1};{x + 1}H")
                if pen != (cell.fg, cell.bg, cell.italics):
                    pen = (cell.fg, cell.bg, cell.italics)
                    out.append(f"\x1b[{3 if cell.italics else 23};{color(cell.fg, 38)};{color(cell.bg, 48)}m")
                out.append(cell.data)
                shown[y][x] = (cell.data, cell.fg, cell.bg)
                at = (y, x + 1)
        if out:
            yield [round(now - last, 3), "o", "".join(out)]
            last = now


for take in range(1, 40):
    output, tops, moment = play()
    print(f"take {take}: {moment or 'no cat came'}", flush=True)
    if moment and (not wanted or moment in wanted):
        break
else:
    sys.exit("none of the takes had it")
header = {"version": 3, "term": {"cols": WIDTH, "rows": HEIGHT, "type": "xterm-256color"},
          "timestamp": int(time.time()), "idle_time_limit": 2.0,
          "command": "coffee-and-toe-beans", "title": "Coffee and Toe Beans",
          "env": {"TERM": "xterm-256color", "COLORTERM": "truecolor", "LANG": "C.UTF-8"}}
with open(target, "w", encoding="utf-8") as file:
    file.write(json.dumps(header) + "\n")
    file.write(json.dumps([0.0, "o", "\x1b[?25l\x1b[2J"]) + "\n")
    for event in frames(output, tops):
        file.write(json.dumps(event, ensure_ascii=False) + "\n")
