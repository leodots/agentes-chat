PLACES_Y, FIELD_Y = 828, 776
PLACE = {"chats": 81, "drive": 161, "agents": 241, "inbox": 321}


def up(p):
    """Back to the list's start."""
    p.drag(200, 300, 200, 760, speed=2200, wait=1.2)
    p.drag(200, 300, 200, 760, speed=2200, wait=1.6)


def row(p, name, wait=2):
    """The middle of a conversation's row in sight: never the favorite of the same name, nor a row under a bar."""
    for index in range(4):
        at = p.find(name, how="start", index=index, wait=wait if index == 0 else 0.3)
        if not at:
            return None
        y = at[1] + at[3] / 2
        if at[2] > 300 and 140 < y < 745:
            return y
    return None


def now(p):
    """What a touch on a row gave: the conversation (its field at the foot: the list has one of its own, further up),
    the row's menu, both, or nothing."""
    menu = bool(p.find("Mover para a se", how="start", wait=0.6))
    opened = False
    for label, wait in (("Mensagem em", 0.5), ("Mensagem para", 0.3)):
        at = p.find(label, how="start", wait=wait)
        opened = opened or bool(at and at[1] + at[3] / 2 > 600)
    return "BOTH" if menu and opened else "menu" if menu else "opened" if opened else "nothing"


def back(p):
    p.drag(3, 420, 340, 420, speed=700, before=0.02, wait=1.8)





def close(p):
    p.tap(396, 700, wait=1.8)


def flick(p):
    """Short drags that begin on a row, the bar's places folding and coming back with each: none may open what is under
    the finger. Then taps, one that rolls a little among them: each must."""
    p.open("review-home", "/", "dark")
    p.tap(200, 24, wait=1.8)
    p.drag(200, 640, 200, 330, speed=900, wait=2.0)
    p.record("flick")
    seen = {}
    for turn in range(28):
        if turn % 14 == 13:
            p.drag(200, 330, 200, 560, speed=900, wait=1.2)
        p.drag(200, 640, 200, 580, speed=300, wait=0.6)
        length, speed = ((40, 500), (32, 420), (40, 700), (26, 500))[turn % 4]
        p.drag(200, 500, 200, 500 + length, speed=speed, wait=1.0)
        what = now(p)
        seen[what] = seen.get(what, 0) + 1
        say(f"  FLICK {turn} {length} points at {speed}: {what}")
        if what == "opened":
            p.shot(f"flick-opened-{turn}")
            back(p)
        elif what != "nothing":
            close(p)
    say(f"  FLICKS {seen}")
    taps = {}
    for turn in range(12):
        y = row(p, ("geral", "artes", "marketing")[turn % 3] + ",")
        if not y:
            p.drag(200, 400, 200, 460, speed=700, wait=1.2)
            continue
        kind = ("quick", "held", "rolled")[turn // 3 % 3]
        if kind == "quick":
            p.tap(200, y, wait=2.0)
        elif kind == "held":
            p.hold(200, y, 0.25, wait=2.0)
        else:
            p.drag(200, y - 4, 200, y + 4, speed=160, wait=2.0)
        what = now(p)
        taps[f"{kind} {what}"] = taps.get(f"{kind} {what}", 0) + 1
        say(f"  TAP {turn} {kind}: {what}")
        if what == "opened":
            back(p)
        elif what != "nothing":
            close(p)
    say(f"  TAPS {taps}")
    p.cut()


WALKS = [("iPhone 17", [flick])]
