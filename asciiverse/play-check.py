"""Spends an evening in the café on any system: orders a drink, changes the
weather, reads the cards about the cats, leaves, finds the drink where it was,
then answers a cat with the clock running fast. Fails when something is not
what it should be. For the smoke workflow.

    python play-check.py PATH/TO/coffee-and-toe-beans
    (pip install ptyprocess; on Windows pywinpty)
"""
import json
import os
import sys
import tempfile

from cafe import Cafe

program = os.path.abspath(sys.argv[1])
home = tempfile.mkdtemp()
folder = os.path.join(home, "state", "coffee-and-toe-beans")


def save(name="save.json"):
    with open(os.path.join(folder, name), encoding="utf-8") as file:
        return json.load(file)


def step_inside(cafe):
    cafe.screen("title")
    cafe.key("enter", "enter")
    cafe.wait("welcome", lambda: cafe.count("arrived"))
    cafe.screen("talk")


print("--- the first visit")
cafe = Cafe(program, home)
step_inside(cafe)
for _ in range(20):  # turn the pages, then "Order a drink"
    if cafe.state("screen") == "drinks":
        break
    cafe.key("enter", pause=0.7)
cafe.screen("drinks")
cafe.key("down", "enter")
cafe.wait("a chocolat chaud", lambda: cafe.state("drink") == "chocolat_chaud")
cafe.key("esc")
cafe.screen("menu")
cafe.key("down", "down", "down", "enter")
cafe.screen("settings")
cafe.key("down", "down", "down", "down", "left")
cafe.wait("snow", lambda: cafe.state("weather") == "snow")
cafe.key("esc", "esc", "esc")
cafe.screen("menu")
cafe.key("down", "enter")
cafe.screen("look")
cafe.key("left", "left", "left", "left", "down", "enter")
cafe.screen("journal")
cafe.key("esc")
cafe.wait("the journal closed", lambda: cafe.state("screen") != "journal")
if cafe.state("screen") != "menu":
    cafe.key("esc")
    if cafe.state("screen") != "menu":
        cafe.wait("the menu", lambda: cafe.state("screen") == "menu")
cafe.key("down", "down", "down", "down", "down", "enter")
cafe.leaves()
kept = save()
assert kept["orders"] == {"chocolat_chaud": 1}, kept
assert kept["settings"]["weather"] == "snow", kept
assert kept["cup"]["drink"] == "chocolat_chaud", kept

print("--- back again")
cafe = Cafe(program, home)
step_inside(cafe)
assert cafe.state("drink") == "chocolat_chaud", "the drink is gone"
assert cafe.state("weather") == "snow", "the weather was forgotten"
cafe.key("quit")
cafe.leaves()
assert save()["visits"] == 2

print("--- a cat, with the clock running fast")
cafe = Cafe(program, home, ["--fast"])
step_inside(cafe)
for _ in range(400):
    if cafe.count("answered"):
        break
    if cafe.state("screen") == "drinks":
        cafe.key("esc")
    cafe.key("enter", pause=0.6)
cafe.wait("a cat, answered", lambda: cafe.count("answered"), 1)
cafe.key("quit")
cafe.leaves()
assert save("save-test.json")["seen_moments"]
assert save()["visits"] == 2, "a test run changed the real save"
print("".join(text for _, text in cafe.output)[-300:].splitlines()[-1:])
print("ok")
