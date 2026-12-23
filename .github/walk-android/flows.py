"""The parts of the walk. Places in dp; words as the app says them (pt-BR)."""
import json, os, re, subprocess, time
from walk import *
import walk

PLACES = {"chats": "Conversas", "drive": "Drive", "agents": "Agentes", "inbox": "Caixa"}
at = {}


# The home at rest, as it opens (review-home and review-dock, 360 × 780, text at 1.0), in dp: `uiautomator` waits for a
# screen that never rests while somebody works, and froze the emulator there.
ROWS = {"Luma,": 579, "Tito,": 655, "estoque,": 731, "vendas,": 807, "entregas,": 883, "atendimento,": 959, "marketing,": 1035, "geral,": 1111}
FILTERS = {"Todas": 53, "Não lidas": 136, "Esperando": 239, "Ver as conversas": 332}
BAR = {"chats": (60, 732), "drive": (140, 732), "agents": (220, 732), "inbox": (300, 732), "field": (110, 680)}
moved = 0


def drag(dy, x=320):
    """The list moved by exactly this much (dp, down the list when positive), with no fling after it. From the right of
    the screen: the pill for unread conversations stands in the middle, over the field."""
    slop = 8
    left = abs(dy)
    sign = 1 if dy > 0 else -1
    while left > 0:
        part = min(left, 380)
        y0 = 620 if sign > 0 else 200
        end = y0 - sign * (part + slop)
        ys = [y0, y0 - sign * (slop + 1)] + [y0 - sign * (slop + part * k / 8) for k in range(1, 9)] + [end, end]
        cmds = [f"input motionevent {'DOWN' if i == 0 else 'MOVE'} {px(x)} {px(y)}" for i, y in enumerate(ys)]
        shell("; ".join(cmds) + f"; sleep 0.15; input motionevent MOVE {px(x)} {px(end)}; input motionevent UP {px(x)} {px(end)}")
        left -= part
    time.sleep(0.5)


def fresh(world="review-home", wait=2.5, look="dark", off=""):
    """The home, just opened, with its list at rest where `ROWS` has it."""
    global moved
    theme(look)
    said = go(world, "/" + (f"?off={off}" if off else ""), cold=True, wait=wait)
    at.update(BAR)
    moved = 0
    return said


def row_at(words):
    """The row's place on the screen, the list moved only when it has to."""
    global moved
    y = ROWS[words] - moved
    if not 190 <= y <= 625:
        by = y - 420
        by = max(by, -moved)
        drag(by)
        moved += by
        y -= by
    return y


def places():
    """Where the bar's places and its field stand, read once from the screen."""
    at.clear()
    low = walk.H - px(150)
    for _ in range(4):
        for a, b in nodes():
            v = a.get("content-desc") or a.get("text") or ""
            if b[1] < low:
                continue
            for k, name in PLACES.items():
                if v.startswith(name) and k not in at:
                    at[k] = (center(b)[0] / walk.S, center(b)[1] / walk.S)
            if v.startswith("Buscar") and "field" not in at:
                at["field"] = (b[0] / walk.S + 90, center(b)[1] / walk.S)
        if all(k in at for k in PLACES):
            break
        time.sleep(1.5)
    # The field stands one step over the places.
    if "field" not in at and "chats" in at:
        at["field"] = (140, at["chats"][1] - 52)
    say("places", at)
    return at


def to(name, wait=1.4):
    if name not in at:
        places()
    tap(*at[name], wait=wait)


def unfold():
    """The places fold while one reads down a list: a little way back up brings them."""
    swipe(180, 420, 180, 500, 250, 0.8)


def row(words):
    """A conversation's row, under the filters and over the bar: never its picture among the favorites."""
    seen = nodes()
    top, low = 100, walk.H / walk.S - 150
    for a, b in seen:
        if (a.get("text") or a.get("content-desc") or "").startswith("Todas"):
            top = max(top, b[3] / walk.S)
    for a, b in seen:
        v = a.get("content-desc") or a.get("text") or ""
        y = center(b)[1] / walk.S
        if v.lower().startswith(words.lower()) and top <= y <= low and b[2] - b[0] > px(200):
            return y
    return None


def bring(words, tries=7):
    """The same row, with the list moved until it is there."""
    for _ in range(tries):
        y = row(words)
        if y is not None:
            return y
        swipe(180, 520, 180, 390, 350, 0.9)
    say("no row", words)
    steps.append({"missing": "row " + words})
    return None


def at_home(world="review-home"):
    """Every part starts from a screen of its own: the home, just opened, in the dark look."""
    theme("dark")
    go(world, "/", cold=True, wait=2.5)
    if not all(k in at for k in (*PLACES, "field")):
        places()


def home():
    fresh()
    shot("home")
    tree("home")


def launch():
    """From a closed app to the list."""
    theme("dark")
    shell(f"am force-stop {PKG}")
    adb("logcat", "-G", "16M")
    rec("launch")
    go("review-home", "/", wait=2.5)
    system = adb("logcat", "-d", "-v", "time", "-b", "system,main", "-s", "ActivityTaskManager:*", "WindowManager:*", "ShellStartingWindow:*", "StartingSurfaceDrawer:*", "SplashScreenView:*", "ReactNativeJS:*")
    with open(f"{OUT}/launch-system.log", "w") as f:
        f.write(system)
    stop()


def tabs():
    fresh()
    rec("tabs")
    for name in ("drive", "agents", "inbox"):
        to(name, 1.6)
        shot(name)
    swipe(180, 560, 180, 300, 300, 1.0)
    shot("inbox-read")
    drag(-70)
    shot("inbox-unfolded")
    to("inbox", 1.2)
    shot("inbox-top")
    for name in ("drive", "chats", "agents", "drive", "chats"):
        x, y = at[name]
        shell(f"input tap {px(x)} {px(y)}")
    time.sleep(1.5)
    shot("hurry")
    (x0, y), (x1, _) = at["chats"], at["agents"]
    swipe(x0, y, x1, y, 700, 1.2)
    shot("slid")
    to("chats", 1.2)
    stop()


def request():
    fresh()
    to("inbox", 1.5)
    if not word("Quer fazer o merge", 1.6):
        word("merge do PR", 1.6)
    shot("request")
    back(1.0)
    to("chats", 1.2)


def search_leaves():
    """Out of the search with the keyboard up: by the ×, with nothing typed, then by Android's Back."""
    fresh()
    rec("search-leaves")
    for way in ("x", "back"):
        tap(*at["field"], wait=2.0)
        shot(f"search-open-{way}")
        if way == "x":
            # The field rides on the keyboard: its × is at the row's end, wherever that is now.
            y = None
            for a, b in nodes():
                if (a.get("content-desc") or "") in ("Limpar", "Limpar busca", "Fechar a busca", "Fechar busca", "Fechar"):
                    y = center(b)[1] / walk.S
            tap(320, y or 400, 0.25)
        else:
            back(0.25)
        for n in range(4):
            shot(f"search-leaves-{way}-{n}")
        time.sleep(1.2)
        shot(f"search-gone-{way}")
        if way == "back":
            back(1.2)
            shot("search-gone-back-2")
    stop()


def search():
    fresh()
    rec("search")
    tap(*at["field"], wait=1.6)
    shot("search")
    for c in "entr":
        shell(f"input text {c}")
        time.sleep(0.1)
    time.sleep(1.4)
    shot("search-typed")
    tree("search-typed")
    # One × empties what was typed, then closes.
    x, y = 316, None
    for a, b in nodes():
        v = a.get("content-desc") or ""
        if v in ("Limpar", "Apagar", "Limpar busca", "Fechar a busca", "Fechar busca", "Fechar"):
            x, y = center(b)[0] / walk.S, center(b)[1] / walk.S
            say("the ×", v, x, y)
    if y is not None:
        tap(x, y, 1.0)
        shot("search-emptied")
        tap(x, y, 1.4)
    else:
        back(0.9)
        back(1.2)
    shot("search-left")
    stop()


def after_menu():
    """The search asked for in each way a person comes to it: a home just opened, after the places, after the menu."""
    field = BAR["field"]

    def ask(name, wait=2.4):
        walk.adb("logcat", "-c")
        rec("ask-" + name)
        tap(*field, wait=wait)
        shot("ask-" + name)
        back(1.0)
        back(1.4)
        stop()
        with open(f"{walk.OUT}/ask-{name}.log", "w") as f:
            f.write(walk.adb("logcat", "-d", "-v", "time", "-s", "ReactNativeJS:*"))

    for turn in range(2):
        fresh(look="light")
        ask(f"cold-{turn}")
        ask(f"again-{turn}")
        fresh(look="light")
        for name in ("drive", "agents", "inbox"):
            to(name, 1.6)
        to("chats", 1.2)
        ask(f"places-{turn}")
        fresh(look="light")
        swipe(60, 500, 310, 504, 260, 1.4)
        swipe(320, 400, 60, 400, 260, 1.2)
        ask(f"menu-{turn}")
        fresh(look="light")
        swipe(60, 500, 310, 504, 260, 1.4)
        back(1.4)
        ask(f"menu-back-{turn}")
        fresh(look="light")
        for name in ("drive", "agents", "inbox"):
            to(name, 1.6)
        to("chats", 1.2)
        swipe(60, 500, 310, 504, 260, 1.4)
        swipe(320, 400, 60, 400, 260, 1.2)
        ask(f"both-{turn}")
    theme("dark")


def menu():
    fresh()
    rec("menu")
    swipe(60, 500, 310, 504, 260, 1.4)
    shot("menu")
    tree("menu")
    word("Mais", 1.2, exact=True)
    shot("menu-more")
    swipe(150, 600, 150, 300, 300, 1.0)
    shot("menu-more-end")
    swipe(320, 400, 60, 400, 260, 1.2)
    shot("menu-closed")
    word("Ateliê Lagoa", 1.4)
    shot("menu-by-title")
    swipe(320, 400, 60, 400, 260, 1.2)
    stop()


def rows():
    fresh()
    rec("rows")
    shot("rows")
    # To the left the row does what it says as the finger leaves (a favorite), and goes back to its place.
    y = row_at("vendas,")
    swipe(300, y, 100, y, 320, 1.4)
    shot("row-swiped-left")
    # The same again: no favorite any more.
    swipe(300, y, 100, y, 320, 1.4)
    shot("row-swiped-back")
    y = row_at("geral,")
    swipe(180, y, 180, y, 900, 1.6)
    shot("row-held")
    back(2.0)
    # Far down the list and back (a short swipe lands as a tap on the emulator, so the finger is moved step by step).
    drag(700)
    shot("rows-far")
    drag(-460)
    time.sleep(1)
    # To the right the whole screen follows the finger and the menu shows.
    y = bring("marketing,")
    swipe(80, y, 300, y, 320, 1.6)
    shot("row-swiped-right")
    swipe(320, y, 60, y, 260, 1.4)
    stop()


def create():
    """The "+" beside the field, and a new file asked for with two quick taps: one file, one screen."""
    fresh()
    rec("create")
    tap(walk.W / walk.S - 40, at["field"][1], 1.8)
    shot("create")
    tree("create")
    b = find("Apresentação")
    if b:
        x, y = center(b)
        shell(f"input tap {x} {y}; sleep 0.12; input tap {x} {y}")
        time.sleep(4)
        shot("create-made")
        back(1.8)
        shot("create-back")
    stop()


def filters():
    fresh()
    drag(140)
    # The words' line at rest is at 513.
    chip = lambda name, wait=1.2: tap(FILTERS[name], 513 - 140, wait)
    rec("filters")
    chip("Não lidas")
    shot("unread")
    chip("Esperando")
    shot("waiting")
    chip("Todas", 1.0)
    shot("all-again")
    chip("Ver as conversas", 1.4)
    shot("views")
    word("Marcar tudo como lido", 1.6)
    shot("all-read")
    chip("Não lidas", 0.5)
    shot("none-unread")
    time.sleep(1.5)
    shot("none-unread-2")
    time.sleep(3)
    shot("none-unread-5")
    chip("Esperando")
    shot("none-then-waiting")
    chip("Não lidas")
    back(1.0)
    shot("filter-back")
    stop()


def openings():
    """A conversation from its row and back: one with something new, one with nothing new."""
    fresh()
    for n, who in (("new", "Luma,"), ("seen", "geral,"), ("bubbles", "entregas,")):
        y = row_at(who)
        rec("open-" + n)
        tap(180, y, 2.2)
        shot("open-" + n)
        back(1.6)
        tap(180, y, 2.0)
        back(1.6)
        stop()


def leaving(film):
    """Out of a conversation while an agent works in it, ten times: what is in it stays until it is off the screen."""
    if film.startswith("before"):
        theme("dark")
        go("review-home", "/", cold=True, wait=4)
        y = bring("vendas,")
        if y is None:
            return
    else:
        fresh(wait=4)
        y = row_at("vendas,")
    rec(film)
    for n in range(10):
        tap(180, y, 1.7)
        if n == 0:
            shot(film)
        back(1.3)
    stop()


def leaves():
    leaving("leaves")


def before_leaves():
    leaving("before-leaves")


def drive_starts(film):
    """The Drive opened soon after a cold start, eight times: what it holds is there."""
    theme("dark")
    places_at = None
    rec(film)
    for n in range(8):
        go("review-home", "/", cold=True, wait=5)
        if places_at is None:
            low = walk.H - px(110)
            for a, b in nodes():
                v = a.get("content-desc") or a.get("text") or ""
                if v.startswith("Drive") and b[1] > low:
                    places_at = (center(b)[0] / walk.S, center(b)[1] / walk.S)
        if places_at is None:
            say("no Drive in the bar")
            break
        tap(*places_at, wait=1.6)
        shot(f"{film}-{n}")
        if n == 3:
            # One film holds three minutes.
            stop()
            rec(film + "-2")
    stop()


def drive_cold():
    drive_starts("drive-cold")


def before_drive():
    drive_starts("before-drive-cold")


def pops():
    """The app's own reproduction of a view moved in the same turn as a pop (ADR 0035, 2026-12-07), 24 times."""
    theme("dark")
    shell(f"am force-stop {PKG}")
    time.sleep(0.6)
    adb("logcat", "-c")
    rec("pops")
    shell(f"am start -W -a android.intent.action.VIEW -d 'agenteschat://preview/pop' {PKG}")
    end = time.time() + 120
    said = ""
    while time.time() < end and "pop-end" not in said:
        time.sleep(3)
        said = adb("logcat", "-d", "-s", "ReactNativeJS:*", "AndroidRuntime:*")
    rounds = said.count("popRound")
    say("pops", rounds, "end" if "pop-end" in said else "NO END", "crash" if "FATAL EXCEPTION" in said else "no crash")
    with open(f"{OUT}/pops.log", "w") as f:
        f.write(said)
    stop()


def chat():
    theme("dark")
    go("review-home", "/chat/ENT", wait=1.5)
    shot("chat")
    tree("chat")
    rec("chat")
    word("Mensagem", 1.4)
    shot("chat-kb")
    shell("input text 'Boa,%sobrigado'")
    time.sleep(1.0)
    shot("chat-typed")
    word("Enviar", 1.8)
    shot("chat-sent")
    shell("input text 'Vejo%sdepois'")
    time.sleep(0.8)
    back(1.2)
    drag(-760)
    drag(-760)
    time.sleep(1.0)
    shot("chat-away")
    # Far from the end the way back stands over the field, at its right.
    word("mensagens mais recentes", 1.5) if find("mensagens mais recentes") else tap(326, 654, 1.6)
    shot("chat-latest")
    back(1.6)
    shot("chat-left")
    stop()


def held():
    theme("dark")
    go("review-home", "/chat/ENT", wait=1.5)
    rec("held")
    b = find("Achei:") or find("cupom antigo")
    if b:
        x, y = center(b)
        shell(f"input swipe {x} {y} {x} {y} 700")
        time.sleep(1.4)
        shot("held")
        tree("held")
        back(2.6)
        shell(f"input swipe {px(80)} {y} {px(230)} {y} 300")
        time.sleep(1.4)
        shot("reply")
        back(1.0)
    stop()


def dock():
    """The requests rise over the field in a conversation already on screen, fold, open and are decided."""
    rec("dock")
    go("review-dock", "/chat/ENT", cold=True, wait=2.5)
    shot("dock")
    tree("dock")
    word("Próximo pedido", 1.4)
    shot("dock-next")
    word("Recolher o pedido", 1.4)
    shot("dock-folded")
    word("pedidos esperando", 1.4)
    shot("dock-open")
    word("Aprovar", 1.8, exact=True)
    shot("dock-approved")
    word("Recusar", 1.8, exact=True)
    shot("dock-declined")
    stop()


def live():
    """The conversation goes on while it is open: an agent works and answers, a person writes, a request arrives."""
    stop()
    go("review-live", "/chat/ENT", cold=True, wait=0)
    rec("live")
    time.sleep(27)
    shot("live-asked")
    word("Aprovar", 2.0, exact=True)
    shot("live-approved")
    stop()
    # The same while the person reads further up.
    go("review-live", "/chat/ENT", cold=True, wait=0.5)
    rec("live-away")
    for _ in range(2):
        swipe(180, 280, 180, 640, 160, 0.5)
    time.sleep(25)
    shot("live-away")
    tree("live-away")
    word("mensagens mais recentes", 1.6)
    shot("live-back")
    stop()


def thread():
    theme("dark")
    go("review-home", "/chat/GER", wait=1.5)
    shot("channel")
    rec("thread")
    if word("respostas", 2.0):
        shot("thread")
        back(1.6)
    # Who it is with, from the header.
    word("Voltar", 1.4)
    stop()


def light():
    fresh(look="light")
    shot("light-home")
    for name in ("drive", "agents", "inbox"):
        to(name, 1.6)
        shot("light-" + name)
    to("chats", 1.2)
    swipe(60, 500, 310, 504, 260, 1.4)
    shot("light-menu")
    walk.adb("logcat", "-c")
    swipe(320, 400, 60, 400, 260, 1.2)
    tap(*at["field"], wait=2.4)
    shot("light-search")
    with open(f"{walk.OUT}/light-search.log", "w") as f:
        f.write(walk.adb("logcat", "-d", "-v", "time", "-s", "ReactNativeJS:*"))
    back(0.8)
    back(1.0)
    y = row_at("geral,")
    shot("light-rows")
    swipe(180, y, 180, y, 900, 1.6)
    shot("light-row-held")
    back(1.0)
    go("review-home", "/chat/ENT", wait=1.5)
    shot("light-chat")
    b = find("Achei:") or find("cupom antigo")
    if b:
        x, y = center(b)
        shell(f"input swipe {x} {y} {x} {y} 700")
        time.sleep(1.4)
        shot("light-held")
        back(1.0)
    go("review-dock", "/chat/ENT", cold=True, wait=2.5)
    shot("light-dock")
    theme("dark")


def merged():
    """What came in from main, on this look: files, a picture with no words, an answered question, the AI's screens."""
    for look, end in (("dark", ""), ("light", "-light")):
        theme(look)
        go("review-merged", "/chat/ENT", cold=True, wait=2.5)
        shot(f"m-chat{end}")
        swipe(180, 300, 180, 560, 400, 1.2)
        shot(f"m-chat-up{end}")
        swipe(180, 300, 180, 560, 400, 1.2)
        shot(f"m-chat-up-2{end}")
    theme("dark")
    go("review-merged-bubbles", "/chat/ENT", cold=True, wait=2.5)
    swipe(180, 300, 180, 560, 400, 1.2)
    shot("m-bubbles-up")
    go("review-merged", "/approval/ap-liga", cold=True, wait=2.5)
    shot("m-allow")
    go("review-merged", "/chat/00000000-0000-4000-8000-000000000028", cold=True, wait=2.5)
    shot("m-not-in")
    for name, path in (("settings", "/settings"), ("ai-accounts", "/ai-accounts"), ("usage", "/usage"), ("connect-ai", "/connect-ai"),
                       ("agent-ai", "/agent-ai/otto"), ("who-uses", "/who-uses?idle=1"), ("me", "/me")):
        go("review-merged", path, cold=True, wait=2.5)
        shot(f"m-{name}")


def big():
    shell("settings put system font_scale 2.0")
    go("review-home", "/", cold=True, wait=2.5)
    shot("big-home")
    swipe(180, 560, 180, 330, 400, 1.0)
    shot("big-rows")
    swipe(60, 500, 310, 504, 260, 1.4)
    shot("big-menu")
    go("review-home", "/chat/ENT", cold=True, wait=2)
    shot("big-chat")
    go("review-dock", "/chat/ENT", cold=True, wait=2)
    shot("big-dock")
    shell("settings put system font_scale 1.0")


def wide():
    """A phone that opens and closes: past 600 dp and back, every place where it was."""
    fresh()
    to("drive", 1.6)
    drag(200)
    unfold()
    shot("wide-drive-0")
    to("chats", 1.2)
    drag(420)
    shot("wide-0")
    shell("wm size 1400x1560")
    time.sleep(4)
    shot("wide-1")
    shell("wm size reset")
    time.sleep(4)
    shot("wide-2")
    # What the wide window opened beside the list stands over it now: back to the list, then the Drive where it was.
    back(1.6)
    shot("wide-back")
    unfold()
    to("drive", 1.8)
    shot("wide-drive-2")


def cost(label):
    """What the same gestures cost, in frames: the list, a conversation opened from it, the conversation itself."""
    theme("dark")
    out = {}
    launches = []
    for _ in range(4):
        shell(f"am force-stop {PKG}")
        time.sleep(1)
        key, url = link("review-home", "/")
        adb("logcat", "-c")
        a = time.time()
        shell(f"am start -W -a android.intent.action.VIEW -d '{url}' {PKG}")
        settled(key)
        launches.append(round((time.time() - a) * 1000))
    out["launch_settled_ms"] = launches
    time.sleep(4)
    frames(reset=True)
    for _ in range(6):
        swipe(180, 560, 180, 160, 110, 0.7)
    for _ in range(6):
        swipe(180, 220, 180, 620, 110, 0.7)
    out["list_scroll"] = frames()
    time.sleep(1)
    swipe(180, 560, 180, 330, 400, 1.0)
    rec(f"{label}-openings")
    opened = []
    for who in ("Luma", "geral", "Luma", "geral", "Luma", "geral"):
        b = None
        for a_, b_ in nodes():
            t = a_.get("text") or a_.get("content-desc") or ""
            if (t == who or t.startswith(who + ",")) and b_[1] > px(230):
                b = b_
                break
        if not b:
            say("no row", who)
            continue
        frames(reset=True)
        tap(180, center(b)[1] / walk.S, 2.0)
        opened.append({"who": who, **frames()})
        back(1.6)
    out["openings"] = opened
    stop()
    go("review-home", "/chat/ENT", wait=2)
    frames(reset=True)
    for _ in range(6):
        swipe(180, 220, 180, 620, 110, 0.7)
    for _ in range(6):
        swipe(180, 500, 180, 110, 110, 0.7)
    out["chat_scroll"] = frames()
    out["memory_kb"] = memory()
    say("cost", label, json.dumps(out))
    with open(f"{OUT}/cost-{label}.json", "w") as f:
        json.dump(out, f, indent=1)
    with open(f"{OUT}/log-{label}.txt", "w") as f:
        f.write(adb("logcat", "-d", "-v", "time", "-s", "ReactNativeJS:*"))


def after_cost():
    cost("after")


def before_cost():
    cost("before")


def after_cost2():
    cost("after2")


def before_cost2():
    cost("before2")


HOME_PARTS = "bar field places ground shadow sky ask live aura under widgets pinned follow swipe land along clip panel fades title tabs backdrop mosaic".split()
CHAT_PARTS = "shadow live aura under wash dockfade askdock".split()


def stats(label):
    """The frames since the last reset: Android's own totals, and each of the last 120 frames' moments kept whole."""
    out = shell(f"dumpsys gfxinfo {PKG} framestats", timeout=60)
    os.makedirs(f"{OUT}/frames", exist_ok=True)
    with open(f"{OUT}/frames/{label}.txt", "w") as f:
        f.write(out)
    got = {}
    for key, pattern in (
        ("n", r"Total frames rendered: (\d+)"),
        ("janky", r"Janky frames: (\d+)"),
        ("p50", r"\n50th percentile: (\d+)ms"),
        ("p90", r"\n90th percentile: (\d+)ms"),
        ("gpu50", r"50th gpu percentile: (\d+)ms"),
        ("gpu90", r"90th gpu percentile: (\d+)ms"),
        ("missed", r"Number Missed Vsync: (\d+)"),
        ("ui", r"Number Slow UI thread: (\d+)"),
        ("draw", r"Number Slow issue draw commands: (\d+)"),
    ):
        m = re.search(pattern, out)
        got[key] = int(m.group(1)) if m else None
    got.update(screen(out))
    return got


def screen(out):
    """Which screen the frames were of: its views, and the canvases with a surface of their own."""
    views = re.search(r"Total attached Views\s*:\s*(\d+)", out)
    return {"views": int(views.group(1)) if views else None, "canvases": len(re.findall(r"^TextureView: ", out, re.M))}


def down(chat=False):
    """From where only the list is, in both apps: main's strip of work starts at 618, a conversation's dock at 546."""
    a, b = (500, 110) if chat else (560, 160)
    for _ in range(4):
        swipe(180, a, 180, b, 110, 0.6)


def up(chat=False):
    for _ in range(4):
        swipe(180, 220, 180, 620, 110, 0.6)


def weigh(label, path="/", off="", chat=False):
    """The same gestures over one screen: the first time (rows still to come), again, and nobody touching it."""
    where = path + (f"?off={off}" if off else "")
    said = go("review-home", where, cold=True, wait=5)
    if "errors=0" not in said:
        shot(f"{label}-broken")
        raise RuntimeError(f"{label}: the screen did not open: {said}")
    if label.endswith("-0"):
        shot(label)
    got = {"what": label, "said": said}
    ways = (up, down) if chat else (down, up)
    for name, run in (("first", lambda: [w(chat) for w in ways]), ("again", lambda: [w(chat) for w in ways]), ("rest", lambda: time.sleep(3))):
        time.sleep(0.6)
        opened = screen(shell(f"dumpsys gfxinfo {PKG} reset", timeout=60))
        run()
        got[name] = stats(f"{label}-{name}")
        a, b = opened["views"] or 0, got[name]["views"] or 0
        if not a or abs(b - a) > 0.4 * a:
            got["moved"] = f"{name}: {a} views, then {b}"
            say("!! ANOTHER SCREEN", label, got["moved"])
    shot(f"{label}-end")
    say("weigh", json.dumps(got))
    with open(f"{OUT}/weights.jsonl", "a") as f:
        f.write(json.dumps(got) + "\n")
    return got


def traced(name, run):
    """What each thread did meanwhile, as the system's own tracer writes it."""
    shell("atrace --async_start -c -b 48000 gfx view input sched freq dalvik am", timeout=60)
    run()
    shell(f"atrace --async_stop -z gfx view input sched freq dalvik am > /data/local/tmp/{name}.atr", timeout=180)
    adb("pull", f"/data/local/tmp/{name}.atr", f"{OUT}/{name}.atr", timeout=180)
    shell(f"rm -f /data/local/tmp/{name}.atr")
    say("trace", name, os.path.getsize(f"{OUT}/{name}.atr") if os.path.exists(f"{OUT}/{name}.atr") else "none")


def threads(name, off=""):
    theme("dark")
    ask = f"?off={off}" if off else ""
    go("review-home", "/" + ask, cold=True, wait=5)
    down()
    up()
    time.sleep(1)
    traced(f"{name}-home", lambda: (down(), up()))
    shot(f"{name}-home-end")
    traced(f"{name}-rest", lambda: time.sleep(3))
    go("review-home", "/chat/ENT" + ask, cold=True, wait=5)
    up(True)
    down(True)
    time.sleep(1)
    traced(f"{name}-chat", lambda: (up(True), down(True)))
    shot(f"{name}-chat-end")


def trace_threads():
    threads("ours")


def trace_threads_skia():
    threads("skia", "native")


def before_threads():
    threads("main")


def turns(ways, run):
    """Three turns of every way, the second one backwards: what drifts over the run weighs on all of them alike."""
    theme("dark")
    for turn in range(3):
        for off in ways if turn % 2 == 0 else ways[::-1]:
            run(off, turn)


# What is left out, `native` being Android's own drawing of the agents: with it off, Skia draws them as before.
HOME_WAYS = ["", "native", "live.aura", "shadow", "ground", "bar", "sky", "widgets", "panel", "tabs"]
CHAT_WAYS = ["", "native", "live.aura", "shadow", "dockfade", "wash", "askdock"]


def trace_cost_home():
    turns(HOME_WAYS, lambda off, turn: weigh(f"home-{off or 'whole'}-{turn}", "/", off))


def trace_cost_chat():
    turns(CHAT_WAYS, lambda off, turn: weigh(f"chat-{off or 'whole'}-{turn}", "/chat/ENT", off, chat=True))


def still(on):
    """Android's own Reduce Motion: every living face holds its still and an aura rests."""
    for s in ("window_animation_scale", "transition_animation_scale", "animator_duration_scale"):
        shell(f"settings put global {s} {0 if on else 1}")
    time.sleep(1)


def trace_cost_looks():
    """The same screens with the agents drawn by Android and by Skia, nothing moving: the two have to look alike. Then
    what moves, on film."""
    still(True)
    for look in ("dark", "light"):
        theme(look)
        for way in ("android", "skia"):
            off = "?off=native" if way == "skia" else ""
            go("review-home", "/" + off, cold=True, wait=4)
            shot(f"look-{look}-{way}-home")
            drag(380)
            shot(f"look-{look}-{way}-rows")
            for name, path in (("chat", "/chat/ENT"), ("vendas", "/chat/VEN"), ("agents", "/agents"), ("inbox", "/activity")):
                go("review-home", path + off, cold=True, wait=3)
                shot(f"look-{look}-{way}-{name}")
    still(False)
    theme("dark")
    for way in ("android", "skia"):
        off = "?off=native" if way == "skia" else ""
        go("review-home", "/" + off, cold=True, wait=4)
        rec(f"moving-{way}")
        time.sleep(4)
        down()
        up()
        time.sleep(2)
        stop()


def before_weigh(first=0):
    theme("dark")
    for turn in range(first, first + 3):
        weigh(f"home-main-{turn}", "/")
        weigh(f"chat-main-{turn}", "/chat/ENT", chat=True)


def before_weigh2():
    before_weigh(3)


def before_looks():
    """The same screens before: what they were, and their films."""
    theme("dark")
    go("review-home", "/", cold=True, wait=2.5)
    tree("before-home")
    shot("before-home")
    rec("before-tabs")
    for name in ("Drive", "Agentes", "Caixa", "Conversas"):
        low = walk.H - px(110)
        for a, b in nodes():
            v = a.get("content-desc") or a.get("text") or ""
            if v.startswith(name) and b[1] > low:
                x, y = center(b)
                shell(f"input swipe {x} {y} {x} {y} 60")
                time.sleep(1.8)
                shot("before-" + name.lower())
                break
    stop()
    go("review-home", "/chat/ENT", wait=2)
    shot("before-chat")
    b = find("Achei:") or find("cupom antigo")
    if b:
        x, y = center(b)
        rec("before-held")
        shell(f"input swipe {x} {y} {x} {y} 700")
        time.sleep(1.4)
        shot("before-held")
        back(1.0)
        stop()
    rec("before-dock")
    go("review-dock", "/chat/ENT", cold=True, wait=2.5)
    shot("before-dock")
    stop()



def pulled():
    """A request held halfway down: the edge of the next one goes with it, and back up."""
    theme("dark")
    go("review-dock", "/chat/ENT", cold=True, wait=2.5)
    b = find("Recolher o pedido")
    x, y = center(b) if b else (px(180), px(560))
    y += px(30)
    rec("pulled")
    shell("; ".join([f"input motionevent DOWN {x} {y}"] + [f"input motionevent MOVE {x} {y + px(d)}" for d in (6, 12, 24, 40, 56, 70)]))
    time.sleep(0.8)
    shot("dock-pulled")
    shell("; ".join([f"input motionevent MOVE {x} {y + px(d)}" for d in (50, 30, 10, 0)] + [f"input motionevent UP {x} {y}"]))
    time.sleep(1.2)
    shot("dock-pulled-back")
    stop()


def holds():
    """A message held and let go, twice; reacted to; and held with the keyboard up."""
    for look in ("dark", "light"):
        theme(look)
        go("review-home", "/chat/ENT", cold=True, wait=2.5)
        rec(f"holds-{look}")
        b = find("cupom antigo")
        if not b:
            say("no message to hold")
            shot(f"holds-{look}-none")
            stop()
            continue
        x, y = center(b)
        for turn in (0, 1):
            shell(f"input swipe {x} {y} {x} {y} 800")
            time.sleep(1.6)
            shot(f"holds-{look}-{turn}")
            back(1.6)
            shot(f"holds-{look}-{turn}-closed")
        shell(f"input swipe {x} {y} {x} {y} 800")
        time.sleep(1.4)
        word("Reagir com", 1.8)
        shot(f"holds-{look}-reacted")
        word("Mensagem em", 2.0)
        shot(f"holds-{look}-keyboard")
        b = find("cupom antigo")
        if b:
            x, y = center(b)
            shell(f"input swipe {x} {y} {x} {y} 800")
            time.sleep(1.8)
            shot(f"holds-{look}-over-keyboard")
            back(1.8)
            shot(f"holds-{look}-after-keyboard")
        stop()


def tucked():
    """A message half under the header, found as the list is moved little by little: its words and what shows of them."""
    foot = px(130)
    for _ in range(14):
        drag(-26)
        for a, b in nodes():
            v = a.get("text", "")
            top = max(b[1], foot)
            if len(v) > 30 and b[1] <= px(134) and px(14) <= b[3] - top <= px(64):
                return v, (b[0], top, b[2], b[3])
    return None


def lifts():
    """Messages held and let go, one after the other: in full view, then half under the header. No frame may leave a
    message's place empty, nor show its words over the title."""
    walk.adb("logcat", "-G", "16M")
    walk.adb("logcat", "-c")
    for look in ("dark", "light"):
        theme(look)
        go("review-home", "/chat/ENT", cold=True, wait=2.5)
        rec(f"lifts-{look}")

        def hold(b, name):
            x, y = center(b)
            shell(f"input swipe {x} {y} {x} {y} 700")
            time.sleep(1.3)
            shot(f"lifts-{look}-{name}")
            back(1.5)

        for words, name in (("cupom antigo", "short"), ("pedidos de ontem", "tall")):
            b = find(words)
            if not b:
                say("no message with", words)
                continue
            for turn in range(4):
                hold(b, f"{name}-{turn}")
        # A reaction and its pill gone again: the row moves as its copy lands.
        for turn in range(4):
            b = find("cupom antigo")
            if not b:
                break
            x, y = center(b)
            shell(f"input swipe {x} {y} {x} {y} 700")
            time.sleep(1.2)
            word("Reagir com", 1.6)
            shot(f"lifts-{look}-react-{turn}")
        got = tucked()
        if got:
            say("half under the header:", got[0][:60], got[1])
            shot(f"lifts-{look}-under")
            for turn in range(5):
                hold(got[1], f"under-{turn}")
        else:
            say("no message half under the header")
        stop()


def picked(look, text, action, name, wait=1.8):
    """Holds the message with these words and picks an action of its menu."""
    b = find(text)
    if not b:
        say("no message with", text)
        shot(f"acts-{look}-{name}-none")
        return False
    x, y = center(b)
    say("ACT", name, x, y)
    shell(f"input swipe {x} {y} {x} {y} 700")
    time.sleep(1.4)
    if not find(action, exact=True):
        word("Mais", 1.4, exact=True)
    word(action, wait, exact=True)
    shot(f"acts-{look}-{name}")
    return True


def acts():
    """What else a held message's menu does as it goes: an answer and its keyboard, a pin and its end, a routine's report,
    and a reaction where the conversation is shorter than the screen or read farther up."""
    for look in ("dark", "light"):
        theme(look)
        go("review-home", "/chat/ENT", cold=True, wait=2.5)
        rec(f"acts-{look}-reply")
        picked(look, "pedidos de ontem", "Responder", "reply", 3.0)
        stop()
        go("review-home", "/chat/ENT", cold=True, wait=2.5)
        rec(f"acts-{look}-pin")
        # At the end of the list, then read a little above it, where my own message is.
        picked(look, "pedidos de ontem", "Fixar", "pin-his", 3.4)
        drag(-300)
        for action, name in (("Fixar", "pin-mine"), ("Desafixar", "unpin-mine")):
            picked(look, "Manda um cupom", action, name, 3.4)
        drag(380)
        picked(look, "pedidos de ontem", "Desafixar", "unpin-his", 3.4)
        stop()
        go("review-home", "/chat/MKT", cold=True, wait=2.5)
        rec(f"acts-{look}-report")
        picked(look, "já são 8 no mês", "Ver relatório", "report", 3.0)
        stop()
        go("review-home", "/chat/ART", cold=True, wait=2.5)
        rec(f"acts-{look}-short")
        for name in ("short", "short-back", "short-again", "short-gone"):
            b = find("Hoje não deu para montar")
            if b:
                x, y = center(b)
                shell(f"input swipe {x} {y} {x} {y} 700")
                time.sleep(1.4)
                word("Reagir com", 1.8)
                shot(f"acts-{look}-{name}")
        stop()


def pinned():
    """A conversation with pinned messages, whose list answers after it is on screen: nothing moves. Then their lines
    over the first message."""
    for look in ("dark", "light"):
        theme(look)
        rec(f"pinned-{look}")
        go("review-pinned", "/chat/ENT", cold=True, wait=4.0)
        shot(f"pinned-{look}")
        for _ in range(4):
            swipe(180, 220, 180, 640, 160, 0.8)
        shot(f"pinned-{look}-start")
        word("Manda um cupom", 2.4)
        shot(f"pinned-{look}-there")
        stop()


def leap():
    """From far up, the way back to the latest message: the list lands near it and scrolls the rest, never blank."""
    for look in ("dark", "light"):
        theme(look)
        go("review-long", "/chat/ENT", cold=True, wait=2.5)
        rec(f"leap-{look}")
        for turn, drags in (("far", 9), ("near", 3)):
            for _ in range(drags):
                swipe(180, 240, 180, 640, 220, 0.8)
            time.sleep(0.8)
            shot(f"leap-{look}-{turn}")
            word("Ir para as mensagens mais recentes", 2.4)
            shot(f"leap-{look}-{turn}-back")
        stop()


def keys():
    """The keyboard up and down over a conversation whose request is in full view: the line that says one is out of view never comes."""
    for look in ("dark", "light"):
        theme(look)
        go("review-home", "/chat/ENT", cold=True, wait=2.5)
        b = find("Mensagem em")
        x, y = center(b) if b else (px(180), px(700))
        rec(f"keys-{look}")
        for turn in range(12):
            shell(f"input swipe {x} {y} {x} {y} 60")
            time.sleep(2.2)
            back(1.8)
        shot(f"keys-{look}")
        stop()


FIRST = ["launch", "home", "tabs", "openings", "chat", "dock"]
ALL = FIRST + ["merged", "leaves", "drive_cold", "live", "request", "search", "menu", "rows", "filters", "create", "held", "thread", "light", "big", "pops", "wide"]
BEFORE_ALL = ["before_looks", "before_leaves", "before_drive", "before_cost", "after_cost", "before_cost2", "after_cost2"]


def probe_walk():
    """The measuring build: what each commit drew after a touch, in the time a phone takes."""
    theme("dark")
    go("review-home", "/", cold=True, wait=6)
    places()
    lines = []

    def step(name, act, wait=11):
        adb("logcat", "-c")
        act()
        time.sleep(wait)
        got = [l.split("[probe]", 1)[1] for l in adb("logcat", "-d", "-s", "ReactNativeJS:*").splitlines() if "[probe]" in l]
        lines.append(f"##### {name}")
        lines.extend(got)
        say("probe", name, len(got))

    def tap_row(who):
        y = bring(who)
        if y is not None:
            tap(180, y, 0)

    for name in ("inbox", "chats", "drive", "agents", "chats"):
        step("to " + name, lambda: tap(*at[name], wait=0))
    swipe(180, 560, 180, 330, 400, 1.0)
    for n in ("first", "again"):
        step(f"open Luma {n}", lambda: tap_row("Luma,"))
        step(f"back from Luma {n}", lambda: back(0))
        step(f"open geral {n}", lambda: tap_row("geral,"))
        step(f"open its thread {n}", lambda: word("respostas", 0))
        step(f"back from its thread {n}", lambda: back(0))
        step(f"back from geral {n}", lambda: back(0))
    with open(f"{OUT}/probe.txt", "w") as f:
        f.write("\n".join(lines))


def trace_walk():
    """The traced build: what moves the conversation's list as requests come over the field, on the film's own clock."""
    theme("dark")
    adb("logcat", "-G", "16M")

    def log(name):
        with open(f"{OUT}/{name}.log", "w") as f:
            f.write("".join(l + "\n" for l in adb("logcat", "-d", "-v", "time", "-s", "ReactNativeJS:*").splitlines() if "[lt]" in l or "[perf]" in l or "settled" in l))

    go("review-dock", "/", cold=True, wait=6)
    swipe(180, 560, 180, 330, 400, 1.0)
    y = bring("entregas,") or 480
    say("row entregas", y)
    adb("logcat", "-c")
    rec("t-open", clock=True)
    tap(180, y, 4.0)
    back(2.0)
    tap(180, y, 3.0)
    word("Recolher o pedido", 2.0)
    word("pedidos esperando", 2.5)
    word("Próximo pedido", 1.8)
    word("Aprovar", 3.5, exact=True)
    stop()
    log("t-open")
    adb("shell", f"am force-stop {PKG}")
    time.sleep(1)
    rec("t-cold", clock=True)
    go("review-dock", "/chat/ENT", cold=True, wait=5)
    stop()
    log("t-cold")
    go("review-live", "/chat/ENT", cold=True, wait=0)
    rec("t-live", clock=True)
    time.sleep(31)
    stop()
    log("t-live")


def trace_opens():
    """A conversation tapped as soon as the launch is over, as people do, then once the app rests: what each waited for."""
    adb("logcat", "-G", "16M")
    for turn in range(3):
        for off in ("",):
            # The third row is entregas where the talk went on: eight new messages, more than the room holds.
            for who, world, row in (("luma", "review-home", "Luma,"), ("entregas", "review-new", "estoque,")):
                for rest in (0.6, 7):
                    name = f"t-opens-{who}-{off or 'now'}-{'rested' if rest > 1 else 'launch'}-{turn}"
                    fresh(world, wait=rest, off=off)
                    y = row_at(row)
                    if turn == 0:
                        rec(name, clock=True)
                    tap(180, y, 4.5)
                    shot(name)
                    if turn == 0:
                        back(2.0)
                        tap(180, y, 3.5)
                        stop()
                    keep_log(name)


def keep_log(name):
    with open(f"{OUT}/{name}.log", "w") as f:
        f.write("".join(l + "\n" for l in adb("logcat", "-d", "-v", "time", "-s", "ReactNativeJS:*").splitlines() if "[lt]" in l or "[perf]" in l or "settled" in l))


def trace_typing():
    """The keyboard over a conversation: opened by the field, by a swipe that answers a message, and already open."""
    theme("dark")
    adb("logcat", "-G", "16M")
    go("review-home", "/chat/ENT", cold=True, wait=3)
    field = find("Mensagem")
    said = find("Achei:")
    if not field or not said:
        say("no field or no message", field, said)
        return
    fx, fy = center(field)
    mx, my = center(said)
    adb("logcat", "-c")
    rec("t-typing", clock=True)
    for _ in range(2):
        shell(f"input swipe {fx} {fy} {fx} {fy} 60")
        time.sleep(1.8)
        back(1.6)
    # Answering by swipe, the keyboard closed: it comes up as the field takes the quoted message.
    for n in range(3):
        shell(f"input swipe {px(80)} {my} {px(230)} {my} 300")
        time.sleep(2.0)
        if n == 0:
            shot("typing-reply")
        back(1.5)
        word("Cancelar resposta", 1.4)
    # The same with the keyboard already up.
    shell(f"input swipe {fx} {fy} {fx} {fy} 60")
    time.sleep(1.8)
    b = find("Achei:")
    if b:
        y = center(b)[1]
        shell(f"input swipe {px(80)} {y} {px(230)} {y} 300")
        time.sleep(1.8)
        shot("typing-reply-open")
        word("Cancelar resposta", 1.4)
    # A field that grows line by line.
    for words in ("Combinado,%seu%saviso", "%so%scliente%se%sdepois", "%speço%sa%snota%sde%snovo", "%spara%sconferir%studo%sjunto"):
        shell(f"input text '{words}'")
        time.sleep(0.9)
    shot("typing-lines")
    back(1.6)
    stop()
    keep_log("t-typing")


# ── What freezes the emulator ──

def survives(label, path="/", off="", tries=3):
    """The home opened and its list thrown up and down: whether the phone still answers after each time."""
    where = path + (f"?off={off}" if off else "")
    done = 0
    try:
        said = go("review-home", where, cold=True, wait=3)
        for done in range(1, tries + 1):
            for a, b in ((560, 160), (560, 160), (200, 600), (200, 600)):
                shell(f"input swipe {px(180)} {px(a)} {px(180)} {px(b)} 110", timeout=15)
                time.sleep(0.5)
            if "ok" not in shell("echo ok", timeout=15):
                raise subprocess.TimeoutExpired("echo ok", 15)
        frozen = False
    except subprocess.TimeoutExpired:
        frozen = True
        said = ""
    got = {"what": label, "off": off, "frozen": frozen, "at": done, "said": said, "gpu": walk.GPU}
    say("survives", json.dumps(got))
    with open(f"{OUT}/freezes.jsonl", "a") as f:
        f.write(json.dumps(got) + "\n")
    return not frozen


def again(name, apk, gpu=None):
    """After a freeze: what the emulator was doing, then another one with the same app."""
    if name:
        walk.radiography(name)
    walk.revive(gpu)
    walk.install(apk)
    theme("dark")


FREEZE_WAYS = [
    "",
    "sky.bar.ground.shadow.widgets.panel.tabs.live.aura",
    "sky.panel",
    "bar.ground.shadow",
    "widgets.pinned",
    "tabs",
    "live.aura",
    "native",
    "sky",
    "panel",
    "ground",
    "shadow",
    "bar",
    "backdrop.mosaic.title",
]


def trace_freeze():
    subprocess.run("sudo apt-get install -y gdb > /dev/null 2>&1", shell=True, timeout=300)
    theme("dark")
    began = time.time()
    for turn in range(4):
        for i, off in enumerate(FREEZE_WAYS if turn % 2 == 0 else FREEZE_WAYS[::-1]):
            if time.time() - began > 62 * 60:
                return
            if not survives(f"{off or 'whole'}-{turn}", "/", off):
                again(f"{(off or 'whole').replace('.', '_')[:40]}-{turn}", walk.TRACE)


def gpu_modes():
    emu = os.path.join(os.environ.get("ANDROID_HOME", "/usr/local/lib/android/sdk"), "emulator", "emulator")
    for args in (["-version"], ["-help-gpu"]):
        r = subprocess.run([emu, *args], capture_output=True, timeout=60)
        say(" ".join(args), (r.stdout + r.stderr).decode("utf8", "replace")[:1800])


def trace_gpu():
    """The same home on the emulator's newer way to draw."""
    subprocess.run("sudo apt-get install -y gdb > /dev/null 2>&1", shell=True, timeout=300)
    gpu_modes()
    again("", walk.TRACE, "swangle_indirect")
    say("renderer", shell("dumpsys SurfaceFlinger | grep -i 'GLES:' | head -2"))
    for turn in range(4):
        if not survives(f"swangle-{turn}"):
            again(f"swangle-{turn}", walk.TRACE)
    for turn in range(3):
        weigh(f"home-ours-{turn}", "/")
        weigh(f"chat-ours-{turn}", "/chat/ENT", chat=True)


def before_gpu():
    before_weigh()


def trace_gpu2():
    for turn in range(3, 6):
        weigh(f"home-ours-{turn}", "/")
        weigh(f"chat-ours-{turn}", "/chat/ENT", chat=True)
