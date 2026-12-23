# Points on an iPhone 17: 402 x 874. The status bar ends at 62, the bar's controls sit at 84.
def up(p):
    """Back to the list's start."""
    p.drag(200, 300, 200, 760, speed=2200, wait=1.2)
    p.drag(200, 300, 200, 760, speed=2200, wait=1.6)


def home(p):
    p.open("review-home", "/", "dark")
    p.shot("home")
    p.tree("home")
    # The first touch of a walk is slow to land: one that does nothing, on the status bar.
    p.tap(200, 24, wait=2.0)
    p.record("home")
    p.drag(200, 640, 200, 300, speed=1400, wait=1.4)
    p.shot("home-scrolled")
    up(p)
    p.shot("home-dragged-back")
    p.drag(200, 640, 200, 300, speed=1400, wait=1.4)
    p.tap(76, 32, wait=1.8)
    p.shot("home-status-top")
    # The end of the list stands over the bar.
    for _ in range(4):
        p.drag(200, 700, 200, 180, speed=2600, wait=0.7)
    p.shot("home-end")
    p.tap(76, 32, wait=1.8)
    up(p)
    # The menu: by the name, then its "Mais", then another workspace.
    p.press("Ateliê Lagoa", how="start", wait=1.6)
    p.shot("menu")
    p.tree("menu")
    p.press("Mais", how="is", wait=1.2)
    p.shot("menu-more")
    p.drag(200, 700, 200, 420, speed=900, wait=1.0)
    p.shot("menu-more-scrolled")
    p.drag(200, 300, 200, 760, speed=1500, wait=1.0)
    p.press("Estúdio Norte", how="start", wait=2.4)
    p.shot("switched")
    # By a pull on the rows, back to the first workspace.
    p.drag(70, 640, 350, 640, speed=700, wait=1.4)
    p.shot("menu-pulled")
    p.press("Ateliê Lagoa", how="start", wait=2.0)
    # By a pull on the two shelves, at their start; closed by a push.
    p.drag(60, 430, 340, 430, speed=600, after=1.8, shot="menu-shelf-held", wait=1.2)
    p.shot("menu-shelf")
    p.drag(300, 470, 30, 470, speed=900, wait=1.2)
    p.shot("menu-closed")
    p.drag(60, 280, 340, 280, speed=600, wait=1.2)
    p.shot("menu-widgets")
    p.drag(300, 470, 30, 470, speed=900, wait=1.2)
    # A shelf that is not at its start only scrolls.
    p.drag(340, 430, 120, 430, speed=900, wait=1.0)
    p.drag(120, 430, 300, 430, speed=600, wait=1.0)
    p.shot("shelf-scrolled-back")
    p.cut()
    p.press("Ateliê Lagoa", how="start", hold=0.7, wait=1.8)
    p.shot("workspaces")
    p.tree("workspaces")


PLACES_Y, FIELD_Y = 828, 776
PLACE = {"chats": 81, "drive": 161, "agents": 241, "inbox": 321}


def bar(p):
    """The bar at the foot of the tabs: its places by tap and by slide, the list read under it, the search, "+"."""
    p.open("review-home", "/", "dark")
    p.tap(200, 24, wait=2.0)
    p.shot("bar-home")
    p.tree("bar-home")
    p.record("bar")
    for name in ("drive", "agents", "inbox"):
        p.tap(PLACE[name], PLACES_Y, wait=1.8)
        p.shot(f"bar-{name}")
        p.tree(f"bar-{name}")
    p.drag(PLACE["inbox"], PLACES_Y, 118, PLACES_Y, speed=380, after=2.4, shot="bar-slide-held", wait=1.6)
    p.shot("bar-slid")
    # Reading down the list the places step aside; back up they come again.
    p.drag(200, 640, 200, 430, speed=900, wait=1.2)
    p.shot("bar-reading")
    p.drag(200, 430, 200, 500, speed=700, wait=1.2)
    p.shot("bar-back-up")
    # The place in front, tapped, takes its list to the top.
    p.drag(200, 640, 200, 560, speed=300, wait=0.6)
    p.drag(200, 500, 200, 540, speed=500, wait=1.0)
    p.tap(PLACE["chats"], PLACES_Y, wait=1.8)
    p.shot("bar-to-top")
    # Four places in a hurry: the last one wins.
    for name in ("drive", "inbox", "agents", "chats", "inbox"):
        p.tap(PLACE[name], PLACES_Y, wait=0.05)
    time.sleep(2.0)
    p.shot("bar-hurry")
    p.tap(PLACE["chats"], PLACES_Y, wait=1.6)
    up(p)
    p.tap(150, FIELD_Y, wait=2.2)
    p.shot("bar-search")
    p.tree("bar-search")
    # At a person's pace: XCTest types sixty keys a second and drops some of them.
    for letter in "entre":
        p.ask("type", text=letter, via="app", timeout=60)
        time.sleep(0.12)
    time.sleep(1.4)
    p.shot("bar-typed")
    p.tree("bar-typed")
    at = p.find("entregas", how="in")
    if at:
        p.tap(at[0] + at[2] / 2, at[1] + at[3] / 2, wait=2.6)
        p.shot("bar-result")
        p.drag(3, 420, 340, 420, speed=700, before=0.02, wait=1.8)
        p.shot("bar-result-back")
    # One x: with the keyboard down it closes; while words are typed it empties them first. The field stands at the
    # foot of the screen with the keyboard down.
    p.tap(150, 826, wait=1.4)
    p.shot("bar-search-words")
    p.press("Limpar", how="start", wait=1.2)
    p.shot("bar-search-emptied")
    p.press("Fechar", how="start", wait=1.6)
    p.shot("bar-search-closed")
    p.tap(358, FIELD_Y, wait=2.2)
    p.shot("bar-new")
    p.cut()
    p.open("review-home", "/search", "dark")
    p.shot("bar-search-link")
    p.open("review-home", "/", "light")
    p.shot("bar-home-light")
    for name in ("drive", "agents", "inbox"):
        p.tap(PLACE[name], PLACES_Y, wait=1.6)
        p.shot(f"bar-{name}-light")
    p.tap(PLACE["chats"], PLACES_Y, wait=1.4)
    p.drag(200, 640, 200, 430, speed=900, wait=1.2)
    p.shot("bar-reading-light")
    up(p)
    p.tap(150, FIELD_Y, wait=2.0)
    p.shot("bar-search-light")


def rows(p):
    p.open("review-home", "/", "dark")
    p.drag(200, 640, 200, 330, speed=900, wait=1.2)
    p.shot("rows")
    p.tree("rows")
    p.record("rows")

    def y_of(name):
        """The middle of a row, brought between the bar and the field when it is out of there."""
        for _ in range(3):
            at = p.find(name, how="start")
            if not at:
                return None
            y = at[1] + at[3] / 2
            if 170 < y < 700:
                return y
            by = max(-300, min(300, 430 - y))
            p.drag(200, 430 - by / 2, 200, 430 + by / 2, speed=500, wait=1.0)
        return None

    y = y_of("marketing,") or 640
    p.drag(340, y, 250, y, speed=420, after=2.6, shot="row-keys-held", wait=1.2)
    p.shot("row-keys")
    p.tree("row-keys")
    p.tap(120, y, wait=1.2)
    p.shot("row-keys-closed")
    y = y_of("vendas,") or 410
    p.drag(370, y, 30, y, speed=900, after=2.4, shot="row-full-held", wait=1.8)
    p.shot("row-full")
    p.tree("row-full")
    y = y_of("atendimento,") or 560
    p.hold(200, y, 1.1, wait=2.0)
    p.shot("row-hold")
    p.tree("row-hold")
    # The preview itself opens the conversation, in the page's color.
    p.tap(200, 300, wait=2.6)
    p.shot("row-peek-opened")
    p.drag(3, 420, 340, 420, speed=700, before=0.02, wait=1.8)
    p.shot("row-peek-back")
    up(p)
    p.press("Não lidas", how="start", wait=1.6)
    p.shot("filter-unread")
    p.press("Esperando", how="start", wait=1.4)
    p.shot("filter-waiting")
    p.press("Todas", how="start", wait=1.2)
    p.drag(200, 640, 200, 330, speed=900, wait=1.2)
    # Into a conversation by its row, and out by the edge.
    y = y_of("artes,") or 700
    p.tap(200, y, wait=2.4)
    p.shot("row-opened")
    p.tree("row-opened")
    p.drag(3, 420, 340, 420, speed=700, before=0.02, wait=1.8)
    p.shot("row-back")
    p.cut()


def lists(p):
    """The menu at the end of the words over the list, and everything read at once."""
    p.open("review-home", "/", "dark")
    p.tap(200, 24, wait=2.0)
    p.record("lists")
    p.press("Ver as conversas", how="start", wait=1.6)
    p.shot("views")
    p.tree("views")
    p.press("Marcar tudo como lido", how="start", wait=2.0)
    p.shot("all-read")
    p.press("Não lidas", how="start", wait=0.5)
    p.shot("none-unread")
    time.sleep(1.5)
    p.shot("none-unread-2")
    time.sleep(3)
    p.shot("none-unread-5")
    p.press("Esperando", how="start", wait=1.6)
    p.shot("none-then-waiting")
    p.press("Todas", how="start", wait=1.6)
    p.shot("none-then-all")
    p.cut()


def chat(p):
    p.open("review-home", "/chat/ENT", "dark")
    p.shot("chat")
    p.tree("chat")
    p.record("chat")
    at = p.find("O frete apareceu zerado")
    if at:
        x, y = 160, at[1] + at[3] / 2 + 14
        p.hold(x, y, 0.9, wait=3.6)
        p.shot("chat-hold")
        p.tree("chat-hold")
        p.press("Reagir com 🎉", how="is", wait=1.6)
        p.shot("chat-reacted")
        # The second one, its views already read; then a finger that slides from the words to a reaction.
        p.hold(x, y - 20, 0.8, wait=1.6)
        p.shot("chat-hold-again")
        p.tap(396, 120, wait=1.2)
    mine = p.find("Ótimo. Manda um cupom")
    if mine:
        y = mine[1] + mine[3] / 2
        p.hold(280, y, 0.9, wait=1.8)
        p.shot("chat-hold-mine")
        p.press("Reagir com ❤️", how="is", wait=1.6)
        p.shot("chat-reacted-mine")
    at = p.find("Achei: o cupom antigo")
    if at:
        y = at[1] + at[3] / 2 + 14
        p.drag(110, y, 230, y, speed=420, after=2.4, shot="chat-reply-held", wait=1.4)
        p.shot("chat-reply")
    p.press("Mensagem", how="start", wait=1.8)
    p.shot("chat-keyboard")
    p.tree("chat-keyboard")
    p.ask("type", text="Boa, obrigado!", via="app", timeout=150)
    time.sleep(0.8)
    p.shot("chat-typed")
    p.press("Enviar", how="start", wait=2.0)
    p.shot("chat-sent")
    p.drag(200, 300, 200, 640, speed=1500, wait=1.2)
    p.shot("chat-up")
    p.drag(200, 560, 200, 200, speed=2200, wait=1.4)
    # Words left unsent, then out by the edge: the row says them.
    p.press("Mensagem", how="start", wait=1.6)
    p.ask("type", text="Vejo isso depois do almoço", via="app", timeout=150)
    time.sleep(0.6)
    p.drag(3, 420, 330, 420, speed=260, before=0.02, after=1.8, shot="chat-back-held", wait=1.8)
    p.shot("chat-back")
    p.tree("chat-back")
    p.drag(200, 640, 200, 470, speed=900, wait=1.4)
    p.shot("row-draft")
    p.cut()


def dock(p):
    p.open("review-dock", "/chat/ENT", "dark")
    p.shot("dock")
    p.tree("dock")
    p.record("dock")
    p.press("Próximo pedido", how="in", wait=1.6)
    p.shot("dock-next")
    # Down by its handle, up again.
    at = p.find("Recolher o pedido", how="is")
    y = at[1] + at[3] / 2 if at else 653
    p.drag(201, y, 201, y + 130, speed=500, wait=1.6)
    p.shot("dock-folded")
    p.tree("dock-folded")
    p.press("pedidos esperando", how="in", wait=1.6)
    p.shot("dock-unfolded")
    p.press("Aprovar", how="is", wait=2.4)
    p.shot("dock-approved")
    p.press("Recusar", how="is", wait=2.4)
    p.shot("dock-declined")
    p.cut()
    p.open("review-dock", "/chat/ENT", "light")
    p.shot("dock-light")
    at = p.find("Recolher o pedido", how="is")
    y = at[1] + at[3] / 2 if at else 653
    p.drag(201, y, 201, y + 130, speed=500, wait=1.6)
    p.shot("dock-folded-light")


def away(p):
    """A request scrolled out of view: its pill beside the way back, both themes."""
    for look, end in (("dark", ""), ("light", "-light")):
        p.open("review-home", "/chat/ENT", look)
        if not end:
            p.record("away")
        for _ in range(4):
            p.drag(200, 260, 200, 700, speed=1800, wait=1.0)
        time.sleep(0.8)
        p.shot(f"chat-away{end}")
        if end:
            continue
        p.tree("chat-away")
        p.press("espera sua aprovação", how="in", wait=2.0)
        p.shot("chat-away-seen")
        for _ in range(4):
            p.drag(200, 260, 200, 700, speed=1800, wait=1.0)
        p.press("Ir para as mensagens mais recentes", how="start", wait=1.8)
        p.shot("chat-away-latest")
        p.cut()


def live(p):
    """The conversation goes on while it is open: an agent works and answers, a person writes, a request arrives."""
    p.open("review-live", "/chat/ENT", "dark", wait=0.1)
    p.record("live")
    time.sleep(29)
    p.shot("live-asked")
    p.press("Aprovar", how="is", wait=2.4)
    p.shot("live-approved")
    p.cut()
    # The same while the person reads further up.
    p.open("review-live", "/chat/ENT", "dark", wait=0.4)
    p.record("live-away")
    for _ in range(2):
        p.drag(200, 260, 200, 700, speed=1800, wait=0.5)
    time.sleep(25)
    p.shot("live-away")
    p.tree("live-away")
    p.press("mensagens mais recentes", how="in", wait=2.0)
    p.shot("live-back")
    p.cut()


def thread(p):
    """A question answered in its thread: the line under it, the thread, and back."""
    for look, end in (("dark", ""), ("light", "-light")):
        p.open("review-home", "/chat/GER", look)
        p.shot(f"chat-ger{end}" if not end else "chat-ger-thread-light")
        if not end:
            p.tree("chat-ger")
        p.press("3 respostas", how="in", wait=2.4)
        p.shot(f"thread{end}")
        if not end:
            p.tree("thread")
            p.drag(3, 420, 340, 420, speed=700, before=0.02, wait=1.8)
            p.shot("thread-back")


def glass(p):
    """The name's glass over a conversation: opened cold, then from its row, many times."""
    for n in range(5):
        p.open("review-home", "/chat/" + ("ENT", "MKT", "ATE", "BOM", "GER")[n], "dark")
        p.shot(f"glass-cold-{n}")
    p.open("review-home", "/", "dark")
    p.tap(200, 24, wait=1.5)
    p.drag(200, 640, 200, 330, speed=900, wait=1.4)
    for n, name in enumerate(("entregas,", "marketing,", "atendimento,", "artes,", "vendas,", "geral,") * 2):
        at = p.find(name, how="start")
        if not at or at[1] < 150 or at[1] > 700:
            say("  ? no row", name, at)
            continue
        p.tap(200, at[1] + at[3] / 2, wait=1.8)
        p.shot(f"glass-row-{n}")
        p.drag(3, 420, 340, 420, speed=900, before=0.02, wait=1.4)


def short(p):
    """A short conversation opened again and again always stands at the same height."""
    p.open("review-home", "/", "dark")
    p.tap(200, 24, wait=1.5)
    p.drag(200, 640, 200, 330, speed=900, wait=1.4)
    for name in ("artes,", "geral,"):
        for n in range(3):
            at = p.find(name, how="start")
            if not at:
                say("  ? no row", name)
                continue
            p.tap(200, at[1] + at[3] / 2, wait=2.0)
            p.shot(f"short-{name[:-1]}-{n}")
            p.tree(f"short-{name[:-1]}-{n}")
            p.drag(3, 420, 340, 420, speed=900, before=0.02, wait=1.6)


def light(p):
    p.open("review-home", "/", "light")
    p.shot("home-light")
    p.drag(200, 640, 200, 300, speed=1400, wait=1.4)
    p.shot("home-scrolled-light")
    up(p)
    p.drag(70, 640, 350, 640, speed=700, wait=1.6)
    p.shot("menu-light")
    p.drag(300, 470, 30, 470, speed=900, wait=1.4)
    p.drag(200, 640, 200, 330, speed=900, wait=1.4)
    at = p.find("atendimento,", how="start")
    p.hold(200, at[1] + at[3] / 2 if at else 560, 1.1, wait=2.0)
    p.shot("row-hold-light")
    for name in ("ENT", "MKT", "GER"):
        p.open("review-home", f"/chat/{name}", "light")
        p.shot(f"chat-{name.lower()}-light")
        if name == "ENT":
            at = p.find("O frete apareceu zerado")
            if at:
                p.hold(160, at[1] + at[3] / 2 + 14, 0.9, wait=3.2)
                p.shot("chat-hold-light")


def more(p):
    for name in ("MKT", "ATE", "BOM"):
        p.open("review-home", f"/chat/{name}", "dark")
        p.shot(f"chat-{name.lower()}")
    p.open("review-home", "/chat/dm-tito", "dark")
    p.shot("dm")
    p.tree("dm")
    p.open("review-home", "/activity", "dark")
    p.shot("inbox")
    p.tree("inbox")
    p.open("review-home", "/agents", "dark")
    p.shot("agents")
    p.tree("agents")


def merged(p):
    """What came in from main, on this look: files, a picture with no words, an answered question, the AI's screens."""
    p.open("review-merged", "/chat/ENT", "dark")
    p.shot("m-chat")
    p.tree("m-chat")
    p.drag(200, 300, 200, 560, speed=900, wait=1.2)
    p.shot("m-chat-up")
    p.drag(200, 300, 200, 560, speed=900, wait=1.2)
    p.shot("m-chat-up-2")
    p.open("review-merged", "/chat/ENT", "light")
    p.drag(200, 300, 200, 560, speed=900, wait=1.2)
    p.shot("m-chat-up-light")
    p.open("review-merged-bubbles", "/chat/ENT", "dark")
    p.drag(200, 300, 200, 560, speed=900, wait=1.2)
    p.shot("m-bubbles-up")
    p.open("review-merged", "/approval/ap-liga", "dark")
    p.shot("m-allow")
    p.open("review-merged", "/chat/00000000-0000-4000-8000-000000000028", "dark")
    p.shot("m-not-in")
    for name, path in (
        ("me", "/me"), ("settings", "/settings"), ("ai-accounts", "/ai-accounts"), ("usage", "/usage"),
        ("connect-ai", "/connect-ai"), ("agent", "/agent/otto"), ("agent-ai", "/agent-ai/otto"),
        ("who-uses", "/who-uses?idle=1"), ("tasks", "/task-manager"), ("store", "/connectors/store"),
        ("notifications", "/me/notifications"), ("chat-look", "/me/chat-look"),
    ):
        p.open("review-merged", path, "dark")
        p.shot(f"m-{name}")
    for name, path in (("settings", "/settings"), ("ai-accounts", "/ai-accounts"), ("connect-ai", "/connect-ai")):
        p.open("review-merged", path, "light")
        p.shot(f"m-{name}-light")


def text(p):
    """The same screens at the largest of the ordinary text sizes, then at an accessibility one."""
    for size, end in (
        ("extra-extra-extra-large", "xxxl"),
        ("accessibility-large", "ax"),
        ("accessibility-extra-extra-extra-large", "ax5"),
    ):
        p.sim("ui", "content_size", size)
        p.open("review-home", "/", "dark")
        p.shot(f"home-{end}")
        p.drag(200, 640, 200, 300, speed=1400, wait=1.4)
        p.shot(f"home-scrolled-{end}")
        p.press("Ateliê Lagoa", how="start", wait=1.8)
        p.shot(f"menu-{end}")
        p.open("review-home", "/chat/ENT", "dark")
        p.shot(f"chat-{end}")
        p.drag(200, 260, 200, 700, speed=1800, wait=1.0)
        p.drag(200, 260, 200, 700, speed=1800, wait=1.4)
        p.shot(f"chat-away-{end}")
        p.open("review-dock", "/chat/ENT", "dark")
        p.shot(f"dock-{end}")
    p.sim("ui", "content_size", "large")


def large(p):
    """The same home and conversation on the widest iPhone: 440 x 956."""
    p.open("review-home", "/", "dark")
    p.shot("home")
    p.tree("home")
    p.press("Ateliê Lagoa", how="start", wait=1.6)
    p.shot("menu")
    p.open("review-home", "/chat/ENT", "dark")
    p.shot("chat")
    p.tree("chat")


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


def fixes(p):
    """What the last fixes changed: a slow tap, a preview nobody opened, a place's own top, another workspace."""
    edge = lambda: p.drag(3, 420, 340, 420, speed=700, before=0.02, wait=1.8)
    p.open("review-home", "/", "dark")
    p.tap(200, 24, wait=1.6)
    p.record("fixes")
    p.drag(200, 640, 200, 330, speed=900, wait=1.8)
    for ms in (250, 300, 350):
        p.hold(200, row(p, "artes,") or 410, ms / 1000, wait=1.8)
        say(f"  FIXES {ms} ms: {now(p)}")
        edge()
    p.hold(200, row(p, "geral,") or 400, 1.0, wait=1.8)
    p.shot("fix-peek")
    p.tap(370, 640, wait=2.2)
    p.tap(200, row(p, "artes,") or 400, wait=2.2)
    say(f"  FIXES a tap after a preview: {now(p)}")
    p.shot("fix-after-peek")
    edge()
    # The places folded as the list is read, then another workspace: they are all there again.
    p.press("Ateliê Lagoa", how="start", wait=1.6)
    p.press("Estúdio Norte", how="start", wait=2.6)
    p.shot("fix-other-workspace")
    # Pulled to refresh, a place still goes back to its own top.
    for name, x in (("drive", 161), ("agents", 241), ("inbox", 321)):
        p.tap(x, 828, wait=2.0)
        p.drag(200, 300, 200, 640, speed=800, after=0.4, wait=4.0)
        # Down the list, then back up some: the places fold and come again, the list still far from its top.
        p.drag(200, 660, 200, 260, speed=900, wait=1.0)
        p.drag(200, 330, 200, 470, speed=700, wait=1.4)
        p.shot(f"fix-down-{name}")
        p.tap(x, 828, wait=2.0)
        p.shot(f"fix-top-{name}")
    # Places tapped in a hurry: the last one asked for is the one that shows.
    for x in (81, 161, 241, 321, 161):
        p.tap(x, 828, wait=0.12)
    time.sleep(1.4)
    p.shot("fix-hurry")
    # The search over Agentes, its words emptied by the x before it closes.
    p.tap(241, 828, wait=1.8)
    p.tap(150, 776, wait=2.0)
    for letter in "ent":
        p.ask("type", text=letter, via="app", timeout=60)
        time.sleep(0.12)
    time.sleep(1.2)
    p.drag(200, 200, 200, 470, speed=700, wait=1.4)
    p.tap(150, 826, wait=1.8)
    p.shot("fix-search-words")
    p.press("Limpar", how="start", wait=1.2)
    p.shot("fix-search-emptied")
    p.press("Fechar", how="start", wait=1.6)
    p.shot("fix-search-closed")
    p.cut()
    # The app opens in the workspace it was left in: the walks after this one are the first one's.
    p.tap(PLACE["chats"], PLACES_Y, wait=1.6)
    p.press("Estúdio Norte", how="start", wait=1.6)
    p.press("Ateliê Lagoa", how="start", wait=2.4)
    p.shot("fix-back-home")


def sizes(p):
    """The text sizes a person picks in Appearance, the app's own: its largest and its smallest."""
    for world, end in (("review-merged-xl", "xl"), ("review-merged-xs", "xs")):
        p.open(world, "/", "dark")
        p.shot(f"size-home-{end}")
        p.tap(200, 24, wait=1.4)
        p.drag(200, 640, 200, 300, speed=1400, wait=1.4)
        p.shot(f"size-rows-{end}")
        p.press("Ateliê Lagoa", how="start", wait=1.8)
        p.shot(f"size-menu-{end}")
        p.open(world, "/chat/ENT", "dark")
        p.shot(f"size-chat-{end}")
        p.drag(200, 300, 200, 560, speed=900, wait=1.2)
        p.shot(f"size-chat-up-{end}")
        p.drag(200, 300, 200, 560, speed=900, wait=1.2)
        p.shot(f"size-chat-up2-{end}")


WALKS = [("iPhone 17", [merged, bar, home, rows, lists, chat, live, dock, away, thread, more, short, light, fixes, sizes, text]), ("iPhone 18 Pro Max", [large])]
