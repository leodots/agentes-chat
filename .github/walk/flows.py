# The same errands on the code before this work and on the code after it: the same phone, team and pace. Each errand is
# learned first with nobody filming (where its controls are), then done by touch alone, so neither film waits for a search.
PLACES_Y, FIELD_Y = 828, 776
PLACE = {"Conversas": 81, "Drive": 161, "Agentes": 241, "Caixa": 321}


def mid(p, label, how="start", index=0, wait=4):
    at = p.find(label, how=how, index=index, wait=wait)
    if not at:
        say("  ? not here:", label)
        return None
    return at[0] + at[2] / 2, at[1] + at[3] / 2


def row_of(p, words):
    """A conversation's row in the list: its cell among the favorites says the same words and is narrow."""
    for i in range(4):
        at = p.find(words, how="start", index=i, wait=2)
        if not at:
            break
        if at[2] > 300:
            return at[0] + at[2] / 2, at[1] + at[3] / 2
    say("  ? no row:", words)
    return None


def old(p):
    """Whether this is the app before: its foot has the menu of places beside the system's search field."""
    if not hasattr(p, "is_old"):
        p.is_old = p.find("Ir para", how="start", wait=2) is not None
        say("  the app before" if p.is_old else "  the app after")
    return p.is_old


def start(p, world="review-home", path="/", look="dark"):
    p.open(world, path, look)
    p.tap(200, 24, wait=1.6)


def film(p, name):
    p.record(f"vs-{name}")
    time.sleep(0.9)


def places(p):
    """Drive, Agentes, Caixa and home again."""
    start(p)
    p.shot("vs-home")
    if old(p):
        go = mid(p, "Ir para") or (52, 822)
        p.tap(*go, wait=1.6)
        p.shot("vs-places-menu")
        spots = [mid(p, n) for n in ("Drive", "Agentes", "Caixa")]
        p.tap(*spots[0], wait=2.4)
        p.shot("vs-drive")
        out = mid(p, "Fechar", how="is")
        p.tap(*out, wait=2.0)
        film(p, "places")
        for spot in spots:
            p.tap(*go, wait=1.1)
            p.tap(*spot, wait=1.9)
            p.tap(*out, wait=1.4)
    else:
        film(p, "places")
        for name in ("Drive", "Agentes", "Caixa", "Conversas"):
            p.tap(PLACE[name], PLACES_Y, wait=1.9 if name != "Conversas" else 1.4)
    p.cut()


def workspace(p):
    """To another workspace."""
    start(p)
    if old(p):
        me = mid(p, "Você,") or (36, 84)
        p.tap(*me, wait=2.0)
        row = mid(p, "Ateliê Lagoa", index=0)
        p.tap(*row, wait=2.2)
        p.shot("vs-workspaces")
        there = mid(p, "Estúdio Norte")
        start(p)
        film(p, "workspace")
        for spot in (me, row, there):
            if spot:
                p.tap(*spot, wait=1.7)
    else:
        name = mid(p, "Ateliê Lagoa")
        p.tap(*name, wait=1.8)
        p.shot("vs-workspaces")
        there = mid(p, "Estúdio Norte")
        start(p)
        film(p, "workspace")
        for spot in (name, there):
            p.tap(*spot, wait=1.7)
    time.sleep(0.8)
    p.shot("vs-workspace-there")
    p.cut()


def answer(p):
    """From the list into a conversation, read up a little, answer, and back to the list."""
    start(p)
    p.drag(200, 640, 200, 430, speed=700, wait=1.8)
    row = row_of(p, "entregas, Tito")
    p.tap(200, row[1], wait=2.4)
    field = mid(p, "Mensagem")
    p.tap(*field, wait=1.8)
    p.ask("type", text="a", via="app", timeout=60)
    time.sleep(0.8)
    send = mid(p, "Enviar")
    p.ask("type", text="\b", via="app", timeout=60)
    time.sleep(0.8)
    p.shot("vs-answer-learned")
    start(p)
    film(p, "answer")
    p.drag(200, 640, 200, 430, speed=700, wait=1.4)
    p.tap(200, row[1], wait=1.9)
    p.drag(200, 300, 200, 620, speed=1500, wait=1.3)
    p.drag(200, 620, 200, 260, speed=2200, wait=1.3)
    p.tap(*field, wait=1.4)
    for word in ("Boa", ", obri", "gado!"):
        p.ask("type", text=word, via="app", timeout=60)
        time.sleep(0.12)
    time.sleep(0.5)
    p.tap(*send, wait=2.0)
    p.shot("vs-answer-sent")
    p.drag(3, 420, 340, 420, speed=700, before=0.02, wait=1.6)
    p.shot("vs-answer-back")
    p.cut()


def message(p):
    """Hold a message, react, and answer one by a swipe."""
    start(p, path="/chat/ENT")
    at = p.find("O frete apareceu zerado")
    x, y = 160, at[1] + at[3] / 2 + 10
    p.hold(x, y, 0.9, wait=2.6)
    p.shot("vs-held")
    react = mid(p, "Reagir com 🎉", how="is") or mid(p, "🎉", how="in")
    start(p, path="/chat/ENT")
    film(p, "message")
    p.hold(x, y, 0.9, wait=1.8)
    if react:
        p.tap(*react, wait=2.0)
    p.shot("vs-reacted")
    p.drag(110, y, 240, y, speed=420, after=0.5, wait=1.6)
    p.shot("vs-reply")
    p.cut()


def request(p):
    """Two requests waiting in one conversation, both decided."""
    start(p, world="review-dock", path="/chat/ENT")
    p.shot("vs-request")
    p.tree("vs-request")
    yes = mid(p, "Aprovar", how="is")
    film(p, "request")
    p.tap(*yes, wait=3.0)
    p.shot("vs-request-first")
    again = mid(p, "Aprovar", how="is")
    if again:
        p.tap(*again, wait=2.6)
    p.shot("vs-request-done")
    p.cut()


def search(p):
    """A conversation found by its name."""
    start(p)
    field = mid(p, "Buscar") if old(p) else (150, FIELD_Y)
    film(p, "search")
    p.tap(*field, wait=1.6)
    for letter in "entre":
        p.ask("type", text=letter, via="app", timeout=60)
        time.sleep(0.12)
    time.sleep(1.4)
    p.shot("vs-search")
    at = p.find("entregas", how="in")
    if at:
        p.tap(at[0] + at[2] / 2, at[1] + at[3] / 2, wait=2.4)
    p.shot("vs-search-opened")
    p.cut()


def rows(p):
    """The list read, a row's keys, a row held."""
    start(p)
    film(p, "rows")
    p.drag(200, 640, 200, 330, speed=900, wait=1.2)
    p.shot("vs-rows")
    row = row_of(p, "marketing, Mel")
    p.drag(340, row[1], 160, row[1], speed=520, after=0.3, wait=1.6)
    p.shot("vs-row-keys")
    p.drag(120, row[1], 300, row[1], speed=900, wait=1.4)
    row = row_of(p, "atendimento,") or row
    p.hold(200, row[1], 1.0, wait=2.0)
    p.shot("vs-row-held")
    p.tap(397, 868, wait=1.4)
    p.drag(200, 330, 200, 700, speed=1800, wait=1.4)
    p.cut()


def light(p):
    for path, name in (("/", "home"), ("/chat/ENT", "ent"), ("/chat/MKT", "mkt"), ("/chat/VEN", "ven"), ("/chat/dm-tito", "dm")):
        for look in ("light", "dark"):
            p.open("review-home", path, look)
            p.shot(f"vs-{name}-{look}")
    p.open("review-dock", "/chat/ENT", "light")
    p.shot("vs-request-light")


# The other workspace last: the app stays in it.
WALKS = [("iPhone 17", [places, answer, message, request, search, rows, light, workspace])]
