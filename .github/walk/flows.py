# Presses of every length on rows that hold the main thread in different ways, then rests that turn into scrolls.
ROWS = {"calm": 156, "jam150": 228, "jam400": 300, "steps": 372, "late300": 444, "nomenu": 516, "async": 588}


def start(p):
    p.sim("terminate", "chat.agentes.probe", check=False)
    p.sim("launch", "chat.agentes.probe")
    time.sleep(3)
    p.tap(200, 700, wait=1.0)


def presses(p):
    start(p)
    p.shot("rows")
    for name, y in ROWS.items():
        for ms in ((250, 500, 900) if name == "nomenu" else (200, 300, 360, 390, 400, 410, 420, 430, 440, 470, 560, 700, 760, 1000)):
            for turn in range(2):
                say(f"  PRESS {name} {ms} {turn}")
                p.hold(260, y, ms / 1000, wait=0.9)
                p.tap(380, 760, wait=0.9)
    p.shot("rows-end")


def rests(p):
    start(p)
    for name, y in ROWS.items():
        for before in (0.05, 0.3, 0.42, 0.55):
            say(f"  REST {name} {before}")
            p.drag(260, y, 260, y + 60, speed=500, before=before, wait=0.9)
            p.tap(380, 760, wait=0.6)
            p.drag(260, y, 320, y, speed=500, before=before, wait=0.9)
            p.tap(380, 760, wait=0.6)


WALKS = [("iPhone 17", [presses, rests])]
