# The version in use: a row touched for longer and longer.
def row(p, name, wait=2):
    for index in range(4):
        at = p.find(name, how="start", index=index, wait=wait if index == 0 else 0.3)
        if not at:
            return None
        y = at[1] + at[3] / 2
        if at[2] > 300 and 140 < y < 700:
            return y
    return None


# The list's own field ("Mensagem para Lodi") stands over the list, out of sight here: only a composer at the foot counts.
def composer(p):
    for name, wait in (("Mensagem em", 0.7), ("Mensagem para", 0.3)):
        at = p.find(name, how="start", wait=wait)
        if at and at[1] > 600:
            return True
    return False


def now(p):
    if composer(p):
        return "opened"
    if p.find("Silenciar", how="start", wait=0.7):
        return "menu"
    return "nothing"


def home(p):
    p.open("review-home", "/", "dark")
    p.tap(200, 24, wait=1.6)
    p.drag(200, 640, 200, 330, speed=900, wait=2.0)
    return row(p, "artes,") or row(p, "geral,")


def slow(p):
    y = home(p)
    p.shot("old-rows")
    p.record("old-slow")
    for ms in (120, 200, 250, 300, 350, 420, 700):
        for turn in range(4):
            y = row(p, "artes,") or row(p, "geral,") or home(p)
            if not y:
                say(f"  SLOW {ms} ms, turn {turn}: no list")
                continue
            p.hold(200, y, ms / 1000, wait=1.8)
            got = now(p)
            say(f"  SLOW {ms} ms, turn {turn}: {got}")
            if turn == 0:
                p.shot(f"old-slow-{ms}")
            if got == "opened":
                p.drag(3, 420, 340, 420, speed=700, before=0.02, wait=1.8)
            elif got == "menu":
                p.tap(397, 868, wait=1.8)
    p.cut()


WALKS = [("iPhone 17", [slow])]
