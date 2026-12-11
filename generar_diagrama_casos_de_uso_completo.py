"""Diagrama de casos de uso COMPLETO de MasterBikes (7 actores, 55 casos de uso).

Es un archivo aparte: no reemplaza ni modifica diagrama_casos_de_uso.png (el de 3 actores).
Los casos de uso CU-01 a CU-31 son los mismos del diagrama de 3 actores; CU-32 a CU-55 son
los de las historias de Administrador, Cajero, Bodega y Supervisor.
"""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Rectangle, FancyBboxPatch, Circle

OUT = "C:/Python/masterbikes/diagrama_casos_de_uso_completo.png"
W, H = 2850, 2960

fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(H, 0)
ax.axis("off")

BLACK = "#000000"
items = {}
EW, EH = 330, 58

CODE = {
    "reg": 1, "validar": 2, "login": 3, "recuperar": 4, "correo": 5, "pago": 6,
    "cat": 7, "comprar": 8, "dom": 9, "seg": 10, "solrep": 11, "estrep": 12, "hist": 13, "solarr": 14, "ofertas": 15,
    "v_stock": 16, "v_pedido": 17, "v_agrdes": 18, "v_cambio": 19, "v_confarr": 20, "v_entarr": 21, "v_devol": 22, "v_danos": 23,
    "t_revsol": 24, "t_eval": 25, "t_stockrep": 26, "t_cotizar": 27, "t_resp": 28, "t_avance": 29, "t_imprev": 30, "t_entrep": 31,
    "a_prod": 32, "a_cuenta": 33, "a_ofcrear": 34, "a_ofpub": 35,
    "c_pagocompra": 36, "c_buscar": 37, "c_anular": 38, "c_arriendo": 39, "c_repar": 40, "c_oferta": 41,
    "b_preparar": 42, "b_local": 43, "b_despacho": 44, "b_falla": 45, "b_shimano": 46, "b_entrada": 47, "b_salida": 48, "b_stock": 49, "b_alerta": 50,
    "s_revisar": 51, "s_aprobar": 52, "s_rechazar": 53, "s_resumen": 54, "s_local": 55,
}


def uc(key, text, x, y, w=EW, h=EH):
    items[key] = dict(x=x, y=y, w=w, h=h)
    ax.add_patch(Ellipse((x, y), w, h, fc="white", ec=BLACK, lw=1.4, zorder=3))
    ax.text(x, y, text, ha="center", va="center", fontsize=12, zorder=4, linespacing=1.12)
    bx, by = x - 0.707 * w / 2 + 8, y - 0.707 * h / 2 + 5
    ax.text(bx, by, "CU-%02d" % CODE[key], ha="right", va="bottom", fontsize=9, fontweight="bold",
            color=BLACK, zorder=6, bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=BLACK, lw=1.0))


def bp(key, tx, ty):
    it = items[key]
    dx, dy = tx - it["x"], ty - it["y"]
    a, b = it["w"] / 2, it["h"] / 2
    t = 1 / math.sqrt((dx / a) ** 2 + (dy / b) ** 2)
    return it["x"] + dx * t, it["y"] + dy * t


def actor_assoc(actor, key):
    ax_, ay_ = actor
    b = items[key]
    tipx = b["x"] - b["w"] / 2 if ax_ < b["x"] else b["x"] + b["w"] / 2
    ax.plot([ax_, tipx], [ay_, b["y"]], color=BLACK, lw=1.3, zorder=2)


def rel(src, dst, label, via=None, lab_f=0.5, lab_off=(0, 0)):
    s, d = items[src], items[dst]
    pts = [(s["x"], s["y"])]
    if via:
        pts += via
    pts.append((d["x"], d["y"]))
    start = bp(src, *pts[1])
    end = bp(dst, *pts[-2])
    path = [start] + pts[1:-1] + [end]
    for i in range(len(path) - 2):
        ax.plot([path[i][0], path[i + 1][0]], [path[i][1], path[i + 1][1]], color=BLACK, lw=1.2, ls=(0, (5, 3)), zorder=2)
    ax.annotate("", xy=path[-1], xytext=path[-2],
                arrowprops=dict(arrowstyle="->", color=BLACK, lw=1.2, ls=(0, (5, 3)), shrinkA=0, shrinkB=0, mutation_scale=15), zorder=2)
    segs = [(path[i], path[i + 1]) for i in range(len(path) - 1)]
    sa, sb = max(segs, key=lambda sg: math.hypot(sg[1][0] - sg[0][0], sg[1][1] - sg[0][1]))
    lx = sa[0] + (sb[0] - sa[0]) * lab_f + lab_off[0]
    ly = sa[1] + (sb[1] - sa[1]) * lab_f + lab_off[1]
    ax.text(lx, ly, label, fontsize=9.5, color=BLACK, style="italic", ha="center", va="center", zorder=5,
            bbox=dict(fc="white", ec="none", pad=1.0, alpha=0.9))


def draw_actor(x, y, name):
    ax.add_patch(Circle((x, y - 52), 17, fc="white", ec=BLACK, lw=2, zorder=3))
    ax.plot([x, x], [y - 35, y + 20], color=BLACK, lw=2, zorder=3)
    ax.plot([x - 28, x + 28], [y - 15, y - 15], color=BLACK, lw=2, zorder=3)
    ax.plot([x, x - 24], [y + 20, y + 62], color=BLACK, lw=2, zorder=3)
    ax.plot([x, x + 24], [y + 20, y + 62], color=BLACK, lw=2, zorder=3)
    ax.text(x, y + 92, name, ha="center", va="center", fontsize=14, fontweight="bold", zorder=3, linespacing=1.1)
    return (x, y - 10)


def group(x0, y0, x1, y1, title):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=14",
                                fc="white", ec=BLACK, lw=1.8, zorder=1))
    ax.text((x0 + x1) / 2, y0 + 30, title, ha="center", va="center", fontsize=15, fontweight="bold", zorder=2)


# ---------------- Titulo y limite del sistema ----------------
ax.text(W / 2, 36, "Diagrama de casos de uso completo - Sistema MasterBikes", ha="center", va="center", fontsize=24, fontweight="bold")
BX0, BX1, BY0, BY1 = 240, W - 240, 252, H - 70
ax.add_patch(Rectangle((BX0, BY0), BX1 - BX0, BY1 - BY0, fc="none", ec="#777777", lw=2.2, zorder=0))
ax.text(BX0 + 20, BY0 + 18, "Sistema MasterBikes", ha="left", va="center", fontsize=16, fontweight="bold", color="#555555")

XA, XB, XS = 590, 2260, 1425       # centros de columna: izquierda, derecha y servicios compartidos
GL0, GL1 = 290, 890                # grupos izquierda
GR0, GR1 = 1960, 2560              # grupos derecha
ROW = 80


def col(group_y0, n):
    return [group_y0 + 70 + 40 + ROW * i for i in range(n)]


# ---------------- Izquierda ----------------
# Cliente
gy = 290
group(GL0, gy, GL1, gy + 900, "CLIENTE")
ys = col(gy, 10)
for k, t, y in zip(["reg", "cat", "comprar", "dom", "seg", "solrep", "estrep", "hist", "solarr", "ofertas"],
                   ["Registrarse", "Ver catálogo", "Comprar", "Despacho a domicilio", "Revisar seguimiento\ndel despacho",
                    "Solicitar reparación", "Revisar estado\nde la reparación", "Ver historial\nde mantenciones", "Solicitar arriendo", "Ver ofertas"], ys):
    uc(k, t, XA, y)
cli_y = (ys[0] + ys[-1]) / 2
# Administrador
gy = 1230
group(GL0, gy, GL1, gy + 420, "ADMINISTRADOR")
ys = col(gy, 4)
for k, t, y in zip(["a_prod", "a_cuenta", "a_ofcrear", "a_ofpub"],
                   ["Registrar producto", "Crear cuenta de trabajador", "Crear oferta", "Publicar oferta"], ys):
    uc(k, t, XA, y)
adm_y = (ys[0] + ys[-1]) / 2
# Cajero
gy = 1690
group(GL0, gy, GL1, gy + 580, "CAJERO")
ys = col(gy, 6)
for k, t, y in zip(["c_pagocompra", "c_buscar", "c_anular", "c_arriendo", "c_repar", "c_oferta"],
                   ["Registrar pago de compra", "Buscar pedido\nde la plataforma", "Anular venta", "Cobrar arriendo y depósito",
                    "Cobrar reparación", "Aplicar oferta en caja"], ys):
    uc(k, t, XA, y)
caj_y = (ys[0] + ys[-1]) / 2
# Supervisor
gy = 2310
group(GL0, gy, GL1, gy + 500, "SUPERVISOR")
ys = col(gy, 5)
for k, t, y in zip(["s_revisar", "s_aprobar", "s_rechazar", "s_resumen", "s_local"],
                   ["Revisar bicicletas armadas", "Aprobar bicicleta", "Rechazar bicicleta",
                    "Obtener resumen de\nventas y servicios", "Ver resumen por local"], ys):
    uc(k, t, XA, y)
sup_y = (ys[0] + ys[-1]) / 2

# ---------------- Derecha ----------------
gy = 290
group(GR0, gy, GR1, gy + 740, "VENDEDOR")
ys = col(gy, 8)
for k, t, y in zip(["v_stock", "v_pedido", "v_agrdes", "v_cambio", "v_confarr", "v_entarr", "v_devol", "v_danos"],
                   ["Consultar stock", "Armar pedido", "Agregar despacho", "Cambiar producto\ncon falla", "Confirmar arriendo",
                    "Registrar entrega de\nla bicicleta arrendada", "Registrar devolución", "Registrar daños\no atraso"], ys):
    uc(k, t, XB, y)
ven_y = (ys[0] + ys[-1]) / 2
gy = 1070
group(GR0, gy, GR1, gy + 740, "TÉCNICO")
ys = col(gy, 8)
for k, t, y in zip(["t_revsol", "t_eval", "t_cotizar", "t_stockrep", "t_resp", "t_avance", "t_imprev", "t_entrep"],
                   ["Revisar solicitudes\nde reparación", "Evaluar solicitud", "Cotizar reparación", "Consultar stock\nde repuestos",
                    "Registrar respuesta\ndel cliente", "Actualizar avance", "Registrar imprevisto",
                    "Registrar entrega de\nla bicicleta reparada"], ys):
    uc(k, t, XB, y)
tec_y = (ys[0] + ys[-1]) / 2
gy = 1850
group(GR0, gy, GR1, gy + 820, "ESPECIALISTA DE BODEGA")
ys = col(gy, 9)
for k, t, y in zip(["b_preparar", "b_local", "b_despacho", "b_falla", "b_shimano", "b_entrada", "b_salida", "b_stock", "b_alerta"],
                   ["Preparar pedido", "Entregar pedido en el local", "Despachar pedido\na domicilio", "Registrar falla de producto",
                    "Consultar partes SHIMANO", "Registrar entrada de insumos", "Registrar salida\na producción",
                    "Consultar stock de insumos", "Alertar stock bajo el mínimo"], ys):
    uc(k, t, XB, y)
bod_y = (ys[0] + ys[-1]) / 2

# ---------------- Servicios compartidos ----------------
group(XS - 200, 300, XS + 200, 1420, "")
ax.text(XS, 1385, "Servicios compartidos", ha="center", va="center", fontsize=15, fontweight="bold", color="#555555", zorder=2)
SW = 270
uc("login", "Iniciar sesión", XS, 470, w=SW)
uc("validar", "Validar datos", XS, 690, w=SW)
uc("recuperar", "Recuperar clave", XS, 910, w=SW)
uc("correo", "Enviar correo\nal cliente", XS, 1120, w=SW)
uc("pago", "Verificar pago", XS, 1320, w=SW)

# ---------------- Actores ----------------
LX, RX = 110, W - 110
a_cli = draw_actor(LX, cli_y, "Cliente")
a_adm = draw_actor(LX, adm_y, "Administrador")
a_caj = draw_actor(LX, caj_y, "Cajero")
a_sup = draw_actor(LX, sup_y, "Supervisor")
a_ven = draw_actor(RX, ven_y, "Vendedor")
a_tec = draw_actor(RX, tec_y, "Técnico")
a_bod = draw_actor(RX, bod_y, "Especialista\nde bodega")
# actor abstracto
TX, TY = XS, 140
a_trab = draw_actor(TX, TY, "Trabajador\n(actor general)")

# ---------------- Asociaciones ----------------
for k in ["cat", "comprar", "reg", "seg", "solrep", "estrep", "hist", "solarr", "ofertas"]:
    actor_assoc(a_cli, k)
for k in ["a_prod", "a_cuenta", "a_ofcrear", "a_ofpub"]:
    actor_assoc(a_adm, k)
for k in ["c_pagocompra", "c_anular", "c_arriendo", "c_repar"]:
    actor_assoc(a_caj, k)
for k in ["s_revisar", "s_resumen"]:
    actor_assoc(a_sup, k)
for k in ["v_stock", "v_pedido", "v_confarr", "v_entarr", "v_devol"]:
    actor_assoc(a_ven, k)
for k in ["t_revsol", "t_eval", "t_cotizar", "t_stockrep", "t_resp", "t_avance", "t_entrep"]:
    actor_assoc(a_tec, k)
for k in ["b_preparar", "b_local", "b_despacho", "b_shimano", "b_entrada", "b_salida", "b_stock"]:
    actor_assoc(a_bod, k)

# Trabajador -> Iniciar sesion
lg = items["login"]
ax.plot([TX, TX], [TY + 20, lg["y"] - lg["h"] / 2], color=BLACK, lw=1.3, zorder=2)

# Generalizacion: cada cargo de trabajador es un Trabajador (flecha con triangulo hueco)
CY = TY - 10
for (ax_, ay_), off, side in [(a_adm, 165, "L"), (a_caj, 190, "L"), (a_sup, 215, "L"), (a_ven, 165, "R"), (a_tec, 190, "R"), (a_bod, 215, "R")]:
    xs = ax_ + (off - 110) if side == "L" else ax_ - (off - 110)
    xs = off if side == "L" else W - off
    ytop = ay_ - 70
    ax.plot([ax_ + (35 if side == "L" else -35), xs], [ay_ - 12, ay_ - 12], color=BLACK, lw=1.3, zorder=2)
    ax.plot([xs, xs], [ay_ - 12, CY], color=BLACK, lw=1.3, zorder=2)
    tipx = TX - 36 if side == "L" else TX + 36
    ax.annotate("", xy=(tipx, CY), xytext=(xs, CY),
                arrowprops=dict(arrowstyle="-|>", fc="white", ec=BLACK, lw=1.3, shrinkA=0, shrinkB=0, mutation_scale=22), zorder=2)

# ---------------- Relaciones <<include>> / <<extend>> ----------------
INC, EXT = "«include»", "«extend»"
rel("comprar", "cat", EXT)
rel("dom", "comprar", EXT)
for k in ["comprar", "seg", "solrep", "estrep", "hist", "solarr", "ofertas"]:
    rel(k, "login", INC, lab_f=0.62)
rel("reg", "validar", INC, lab_f=0.6)
rel("login", "validar", INC)
rel("recuperar", "login", EXT, via=[(XS + 175, 910), (XS + 175, 470)], lab_f=0.5)
rel("recuperar", "correo", INC)
rel("reg", "correo", INC, via=[(1000, 290 + 70 + 40), (1000, 1120)], lab_f=0.5)

rel("v_pedido", "v_stock", INC)
rel("v_agrdes", "v_pedido", EXT, via=[(XB - 192, 290 + 70 + 40 + ROW * 2), (XB - 192, 290 + 70 + 40 + ROW)], lab_f=0.5, lab_off=(-42, 0))
rel("v_cambio", "v_pedido", EXT, via=[(XB - 222, 290 + 70 + 40 + ROW * 3), (XB - 222, 290 + 70 + 40 + ROW)], lab_f=0.5, lab_off=(-42, 0))
rel("v_danos", "v_devol", EXT, via=[(XB - 192, 290 + 70 + 40 + ROW * 7), (XB - 192, 290 + 70 + 40 + ROW * 6)], lab_f=0.5, lab_off=(-42, 0))
rel("v_confarr", "correo", INC, lab_f=0.35)
rel("v_entarr", "pago", INC, lab_f=0.35)
rel("t_entrep", "pago", INC, lab_f=0.35)
rel("t_avance", "correo", INC, lab_f=0.35)
rel("t_cotizar", "correo", INC, lab_f=0.35)
rel("t_eval", "correo", INC, lab_f=0.35)
rel("t_cotizar", "t_stockrep", INC)
rel("t_imprev", "t_avance", EXT, via=[(XB - 192, 1070 + 70 + 40 + ROW * 6), (XB - 192, 1070 + 70 + 40 + ROW * 5)], lab_f=0.5, lab_off=(-42, 0))

# Administrador, Cajero, Bodega, Supervisor
rel("a_prod", "validar", INC, lab_f=0.4)
rel("a_cuenta", "validar", INC, lab_f=0.4)
rel("a_ofcrear", "validar", INC, lab_f=0.4)
rel("a_cuenta", "correo", INC, lab_f=0.5)
rel("a_ofpub", "correo", INC, lab_f=0.5)
rel("c_pagocompra", "c_buscar", INC, via=[(XA + 190, 1690 + 70 + 40), (XA + 190, 1690 + 70 + 40 + ROW)], lab_f=0.5, lab_off=(42, 0))
rel("c_anular", "c_pagocompra", EXT, via=[(XA + 222, 1690 + 70 + 40 + ROW * 2), (XA + 222, 1690 + 70 + 40)], lab_f=0.5, lab_off=(42, 0))
rel("c_oferta", "c_arriendo", EXT, via=[(XA + 190, 1690 + 70 + 40 + ROW * 5), (XA + 190, 1690 + 70 + 40 + ROW * 3)], lab_f=0.5, lab_off=(42, 0))
rel("c_oferta", "c_repar", EXT, via=[(XA + 222, 1690 + 70 + 40 + ROW * 5), (XA + 222, 1690 + 70 + 40 + ROW * 4)], lab_f=0.5, lab_off=(42, 0))
rel("b_falla", "b_preparar", EXT, via=[(XB - 192, 1850 + 70 + 40 + ROW * 3), (XB - 192, 1850 + 70 + 40)], lab_f=0.5, lab_off=(-42, 0))
rel("b_alerta", "b_salida", EXT, via=[(XB - 192, 1850 + 70 + 40 + ROW * 8), (XB - 192, 1850 + 70 + 40 + ROW * 6)], lab_f=0.5, lab_off=(-42, 0))
rel("s_aprobar", "s_revisar", EXT, via=[(XA + 190, 2310 + 70 + 40 + ROW), (XA + 190, 2310 + 70 + 40)], lab_f=0.5, lab_off=(42, 0))
rel("s_rechazar", "s_revisar", EXT, via=[(XA + 222, 2310 + 70 + 40 + ROW * 2), (XA + 222, 2310 + 70 + 40)], lab_f=0.5, lab_off=(42, 0))
rel("s_local", "s_resumen", EXT, via=[(XA + 190, 2310 + 70 + 40 + ROW * 4), (XA + 190, 2310 + 70 + 40 + ROW * 3)], lab_f=0.5, lab_off=(42, 0))

ax.text(W / 2, H - 30, "Los cargos de trabajador (Vendedor, Técnico, Cajero, Especialista de bodega, Supervisor y Administrador) son un Trabajador, que inicia sesión (CU-03).",
        ha="center", va="center", fontsize=12.5, style="italic", color="#333333")

fig.savefig(OUT, dpi=100, facecolor="white")
print("ok")
