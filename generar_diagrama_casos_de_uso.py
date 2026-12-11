import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Rectangle, FancyBboxPatch, Circle

W, H = 2400, 2000
OUT = "C:/Python/masterbikes/diagrama_casos_de_uso.png"

COL = {
    "cli": ("#D6E9FB", "#F2F8FE", "#2B6CB0"),
    "ven": ("#D9F2D9", "#F3FBF3", "#2F855A"),
    "tec": ("#FFE5C2", "#FFF8EE", "#C05621"),
    "com": ("#E8E8E8", "#F7F7F7", "#555555"),
}

fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(H, 0)
ax.axis("off")

EW, EH = 300, 58
items = {}


# Codigo de cada caso de uso: es el mismo que usa la columna "CU del diagrama" del Excel
CODE = {
    "reg": 1, "validar": 2, "login": 3, "recuperar": 4, "correo": 5, "pago": 6,
    "cat": 7, "comprar": 8, "dom": 9, "seg": 10, "solrep": 11, "estrep": 12, "hist": 13,
    "solarr": 14, "ofertas": 15,
    "v_stock": 16, "v_pedido": 17, "v_agrdes": 18, "v_cambio": 19, "v_confarr": 20,
    "v_entarr": 21, "v_devol": 22, "v_danos": 23,
    "t_revsol": 24, "t_eval": 25, "t_stockrep": 26, "t_cotizar": 27, "t_resp": 28,
    "t_avance": 29, "t_imprev": 30, "t_entrep": 31,
}


def uc(key, text, x, y, kind, w=EW, h=EH):
    items[key] = dict(x=x, y=y, w=w, h=h, kind=kind)
    ax.add_patch(Ellipse((x, y), w, h, fc=COL[kind][0], ec="#444444", lw=1.4, zorder=3))
    ax.text(x, y, text, ha="center", va="center", fontsize=12.5, zorder=4, linespacing=1.15)
    # etiqueta con el codigo, sobre el borde superior izquierdo del ovalo
    bx, by = x - 0.707 * w / 2 + 8, y - 0.707 * h / 2 + 5
    ax.text(bx, by, "CU-%02d" % CODE[key], ha="right", va="bottom", fontsize=9.5, fontweight="bold",
            color=COL[kind][2], zorder=6,
            bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=COL[kind][2], lw=1.1))


def bp(key, tx, ty):
    it = items[key]
    dx, dy = tx - it["x"], ty - it["y"]
    a, b = it["w"] / 2, it["h"] / 2
    t = 1 / math.sqrt((dx / a) ** 2 + (dy / b) ** 2)
    return it["x"] + dx * t, it["y"] + dy * t


def assoc(k1, k2):
    a, b = items[k1], items[k2]
    p1 = bp(k1, b["x"], b["y"])
    p2 = bp(k2, a["x"], a["y"])
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#333333", lw=1.5, zorder=2)


def actor_assoc(actor, key):
    ax_, ay_ = actor
    b = items[key]
    tipx = b["x"] - b["w"] / 2 if ax_ < b["x"] else b["x"] + b["w"] / 2
    ax.plot([ax_, tipx], [ay_, b["y"]], color="#333333", lw=1.4, zorder=2)


def rel(src, dst, label, side="mid", lab_off=(0, 0), color="#444444", via=None, lab_seg=None, lab_f=0.5):
    s, d = items[src], items[dst]
    pts = [(s["x"], s["y"])]
    if via:
        pts += via
    pts.append((d["x"], d["y"]))
    start = bp(src, *pts[1])
    end = bp(dst, *pts[-2])
    path = [start] + pts[1:-1] + [end]
    for i in range(len(path) - 2):
        ax.plot([path[i][0], path[i + 1][0]], [path[i][1], path[i + 1][1]],
                color=color, lw=1.3, ls=(0, (5, 3)), zorder=2)
    last = (path[-2], path[-1])
    ax.annotate("", xy=last[1], xytext=last[0],
                arrowprops=dict(arrowstyle="->", color=color, lw=1.3, ls=(0, (5, 3)),
                                shrinkA=0, shrinkB=0, mutation_scale=16), zorder=2)
    # etiqueta sobre el tramo mas largo
    segs = [(path[i], path[i + 1]) for i in range(len(path) - 1)]
    if lab_seg is not None:
        sa, sb = segs[lab_seg]
        f = lab_f
    else:
        sa, sb = max(segs, key=lambda sg: math.hypot(sg[1][0] - sg[0][0], sg[1][1] - sg[0][1]))
        f = 0.5 if side == "mid" else (0.35 if side == "near_src" else 0.68)
    lx = sa[0] + (sb[0] - sa[0]) * f + lab_off[0]
    ly = sa[1] + (sb[1] - sa[1]) * f + lab_off[1]
    vertical = abs(sb[0] - sa[0]) < 6
    if vertical:
        ax.text(lx + 8, ly, label, fontsize=10, color="#333333", style="italic", ha="left", va="center", zorder=5)
    else:
        ax.text(lx, ly, label, fontsize=10, color="#333333", style="italic", ha="center", va="center", zorder=5,
                bbox=dict(fc="white", ec="none", pad=1.2, alpha=0.92))


def draw_actor(x, y, name, color="#222222"):
    ax.add_patch(Circle((x, y - 52), 17, fc="white", ec=color, lw=2, zorder=3))
    ax.plot([x, x], [y - 35, y + 20], color=color, lw=2, zorder=3)
    ax.plot([x - 28, x + 28], [y - 15, y - 15], color=color, lw=2, zorder=3)
    ax.plot([x, x - 24], [y + 20, y + 62], color=color, lw=2, zorder=3)
    ax.plot([x, x + 24], [y + 20, y + 62], color=color, lw=2, zorder=3)
    ax.text(x, y + 92, name, ha="center", va="center", fontsize=16, fontweight="bold", zorder=3)
    return (x, y - 10)


def group(x0, y0, x1, y1, title, kind):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=14",
                                fc=COL[kind][1], ec=COL[kind][2], lw=1.8, zorder=1))
    ax.text((x0 + x1) / 2, y0 + 30, title, ha="center", va="center", fontsize=15, fontweight="bold",
            color=COL[kind][2], zorder=2)


# ---------------- Titulo y limite del sistema ----------------
ax.text(W / 2, 42, "Diagrama de casos de uso - Sistema MasterBikes", ha="center", va="center",
        fontsize=24, fontweight="bold")
ax.add_patch(Rectangle((215, 85), 2070 - 215, 1700 - 85, fc="none", ec="#777777", lw=2.2, zorder=0))
ax.text(235, 112, "Sistema MasterBikes", ha="left", va="center", fontsize=16, fontweight="bold", color="#555555")

# ---------------- Columna Cliente ----------------
XA = 470
group(250, 140, 700, 1215, "Lo que hace el CLIENTE", "cli")
ya = {k: 215 + 105 * i for i, k in enumerate(
    ["reg", "cat", "comprar", "dom", "seg", "solrep", "estrep", "hist", "solarr", "ofertas"])}
uc("reg", "Registrarse", XA, ya["reg"], "cli")
uc("cat", "Ver catálogo", XA, ya["cat"], "cli")
uc("comprar", "Comprar", XA, ya["comprar"], "cli")
uc("dom", "Despacho a domicilio", XA, ya["dom"], "cli")
uc("seg", "Revisar seguimiento\ndel despacho", XA, ya["seg"], "cli")
uc("solrep", "Solicitar reparación", XA, ya["solrep"], "cli")
uc("estrep", "Revisar estado\nde la reparación", XA, ya["estrep"], "cli")
uc("hist", "Ver historial\nde mantenciones", XA, ya["hist"], "cli")
uc("solarr", "Solicitar arriendo", XA, ya["solarr"], "cli")
uc("ofertas", "Ver ofertas", XA, ya["ofertas"], "cli")

# ---------------- Columna servicios compartidos ----------------
XB = 1075
group(930, 440, 1220, 1130, "", "com")
ax.text(1075, 468, "Servicios\ncompartidos", ha="center", va="center", fontsize=15, fontweight="bold",
        color=COL["com"][2], linespacing=1.1, zorder=2)
yb = {"validar": 590, "login": 700, "recuperar": 810, "correo": 925, "pago": 1065}
BW = 240
uc("validar", "Validar datos", XB, yb["validar"], "com", w=BW)
uc("login", "Iniciar sesión", XB, yb["login"], "com", w=BW)
uc("recuperar", "Recuperar clave", XB, yb["recuperar"], "com", w=BW)
uc("correo", "Enviar correo\nal cliente", XB, yb["correo"], "com", w=BW)
uc("pago", "Verificar pago", XB, yb["pago"], "com", w=BW)

# ---------------- Vendedor ----------------
XR, XL = 1850, 1530
RH = 86
group(1290, 140, 2020, 845, "Lo que hace el VENDEDOR", "ven")
yv = lambda i: 245 + RH * i
uc("v_cambio", "Cambiar producto\ncon falla", XL, yv(0), "ven", w=260)
uc("v_stock", "Consultar stock", XR, yv(0), "ven", w=250, h=54)
uc("v_pedido", "Armar pedido", XR, yv(1), "ven", w=250, h=54)
uc("v_agrdes", "Agregar despacho", XL, yv(2), "ven", w=260, h=54)
uc("v_confarr", "Confirmar arriendo", XR, yv(3), "ven", w=250, h=54)
uc("v_entarr", "Registrar entrega de\nla bicicleta arrendada", XR, yv(4), "ven", w=270)
uc("v_devol", "Registrar devolución", XR, yv(5), "ven", w=250, h=54)
uc("v_danos", "Registrar daños\no atraso", XL, yv(6), "ven", w=260)

# ---------------- Tecnico ----------------
group(1290, 880, 2020, 1655, "Lo que hace el TÉCNICO", "tec")
yt = lambda i: 985 + RH * i
uc("t_revsol", "Revisar solicitudes\nde reparación", XR, yt(0), "tec", w=270)
uc("t_eval", "Evaluar solicitud", XR, yt(1), "tec", w=250, h=54)
uc("t_cotizar", "Cotizar reparación", XR, yt(2), "tec", w=250, h=54)
uc("t_stockrep", "Consultar stock\nde repuestos", XR, yt(3), "tec", w=250)
uc("t_resp", "Registrar respuesta\ndel cliente", XR, yt(4), "tec", w=260)
uc("t_avance", "Actualizar avance", XR, yt(5), "tec", w=250, h=54)
uc("t_imprev", "Registrar imprevisto", XL, yt(6), "tec", w=260, h=54)
uc("t_entrep", "Registrar entrega de\nla bicicleta reparada", XR, yt(7), "tec", w=270)

# ---------------- Actores ----------------
cli_pt = draw_actor(110, 700, "Cliente")
ven_pt = draw_actor(2200, 500, "Vendedor")
tec_pt = draw_actor(2200, 1250, "Técnico")

# ---------------- Asociaciones ----------------
for k in ["cat", "comprar", "reg", "seg", "solrep", "estrep", "hist", "solarr", "ofertas"]:
    actor_assoc(cli_pt, k)
for k in ["v_stock", "v_pedido", "v_confarr", "v_entarr", "v_devol"]:
    actor_assoc(ven_pt, k)
for k in ["t_revsol", "t_eval", "t_cotizar", "t_stockrep", "t_resp", "t_avance", "t_entrep"]:
    actor_assoc(tec_pt, k)
# Iniciar sesion: Vendedor y Tecnico

# ---------------- Relaciones ----------------
INC, EXT = "«include»", "«extend»"
rel("comprar", "cat", EXT)
rel("dom", "comprar", EXT)
for k in ["comprar", "seg", "solrep", "estrep", "hist", "solarr", "ofertas"]:
    rel(k, "login", INC, side="far")
rel("reg", "validar", INC)
rel("login", "validar", INC)
rel("recuperar", "login", EXT)
rel("recuperar", "correo", INC)
rel("reg", "correo", INC, via=[(1244, ya["reg"]), (1244, yb["correo"])], lab_seg=0, lab_f=0.62)

rel("v_pedido", "v_stock", INC)
rel("v_agrdes", "v_pedido", EXT)
rel("v_cambio", "v_pedido", EXT)
rel("v_danos", "v_devol", EXT)
def lane(src, dst, label, lx):
    rel(src, dst, label, via=[(lx, items[src]["y"]), (lx, items[dst]["y"])], lab_seg=0, lab_f=0.42)

lane("v_confarr", "correo", INC, 1306)
lane("v_entarr", "pago", INC, 1318)
lane("t_entrep", "pago", INC, 1330)
lane("t_avance", "correo", INC, 1342)
lane("t_cotizar", "correo", INC, 1354)
lane("t_eval", "correo", INC, 1366)
rel("t_cotizar", "t_stockrep", INC)
rel("t_imprev", "t_avance", EXT)

# Iniciar sesion: Vendedor y Tecnico (por el corredor superior)
LX = 1272
login = items["login"]
tipx = login["x"] + login["w"] / 2
for pt in (ven_pt, tec_pt):
    x0, y0 = pt[0] + 30, pt[1] - 10 + 0
    ax.plot([x0, 2335, 2335], [y0, y0, 72], color="#333333", lw=1.4, zorder=2) if pt is tec_pt else ax.plot([x0, 2335], [y0, y0], color="#333333", lw=1.4, zorder=2)
ax.plot([2335, LX, LX, tipx], [72, 72, login["y"], login["y"]], color="#333333", lw=1.4, zorder=2)


# ---------------- Leyenda ----------------
LY = 1745
ax.add_patch(FancyBboxPatch((235, LY), 1835, 215, boxstyle="round,pad=0,rounding_size=10", fc="#FFFFFF", ec="#777777", lw=1.6))
ax.text(255, LY + 28, "Cómo leer este diagrama", fontsize=15, fontweight="bold", va="center")
def leg_line(y, kind, text):
    x0, x1 = 265, 360
    if kind == "solid":
        ax.plot([x0, x1], [y, y], color="#333333", lw=1.5)
    else:
        ax.plot([x0, x1], [y, y], color="#444444", lw=1.3, ls=(0, (5, 3)))
        ax.annotate("", xy=(x1, y), xytext=(x1 - 12, y), arrowprops=dict(arrowstyle="->", color="#444444", lw=1.3, mutation_scale=16))
    ax.text(385, y, text, fontsize=12.5, va="center")
ax.text(1500, LY + 28, "Muñeco = persona que usa el sistema.     Óvalo = algo que esa persona puede hacer.", fontsize=12.5, va="center", ha="center")
leg_line(LY + 75, "solid", "Línea continua: la persona participa en ese caso de uso.")
leg_line(LY + 118, "dash", "«include»: para hacer esto, SIEMPRE hay que hacer también lo otro (ej.: Comprar siempre pide Iniciar sesión).")
leg_line(LY + 161, "dash", "«extend»: lo otro es opcional y solo se agrega cuando hace falta (ej.: Despacho a domicilio se agrega a Comprar).")
ax.text(1150, LY + 197, "Ver catálogo es público: no pide iniciar sesión.      CU-nn = código del caso de uso, el mismo de la columna «CU del diagrama» del Excel.", fontsize=12.5, va="center", ha="center", style="italic")

fig.savefig(OUT, dpi=110, facecolor="white")
print("ok")
