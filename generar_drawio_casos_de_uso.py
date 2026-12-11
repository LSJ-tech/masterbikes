"""Convierte los diagramas de casos de uso de MasterBikes a archivos de draw.io (.drawio).

Lee las posiciones de los scripts generar_diagrama_casos_de_uso.py (3 actores) y
generar_diagrama_casos_de_uso_completo.py (7 actores) SIN modificarlos ni volver a escribir sus PNG,
y escribe diagrama_casos_de_uso.drawio y diagrama_casos_de_uso_completo.drawio.
Cada óvalo, actor, grupo y flecha queda como un objeto editable; las flechas están unidas a sus óvalos.
"""
import html
import re
import os
import xml.etree.ElementTree as ET

CARPETA = os.path.dirname(os.path.abspath(__file__))
PT = 100 / 72  # puntos de matplotlib (dpi 100) -> pixeles de draw.io


def capturar(nombre_script):
    src = open(os.path.join(CARPETA, nombre_script), encoding="utf-8").read()
    corte = src.index("# ---------------- Titulo")
    parte_a, parte_b = src[:corte], src[corte:]
    parte_b = re.sub(r"fig\.savefig\(.*\)\n", "", parte_b)
    ns = {"__name__": "captura"}
    exec(compile(parte_a, nombre_script, "exec"), ns)
    rec = {"uc": [], "rel": [], "assoc": [], "actor": [], "group": [], "text": [], "plot": [], "rect": [], "arrow": []}
    dentro = [0]
    ax = ns["ax"]

    def envolver_ax(nombre, destino):
        orig = getattr(ax, nombre)

        def f(*a, **k):
            if not dentro[0]:
                destino(a, k)
            return orig(*a, **k)
        setattr(ax, nombre, f)

    envolver_ax("text", lambda a, k: rec["text"].append((a, k)))
    envolver_ax("plot", lambda a, k: rec["plot"].append((a, k)))
    envolver_ax("add_patch", lambda a, k: rec["rect"].append(a[0]) if a[0].__class__.__name__ == "Rectangle" else None)
    envolver_ax("annotate", lambda a, k: rec["arrow"].append((a, k)))

    def hook(nombre, grabar):
        orig = ns[nombre]

        def f(*a, **k):
            grabar(a, k)
            dentro[0] += 1
            try:
                return orig(*a, **k)
            finally:
                dentro[0] -= 1
        ns[nombre] = f

    def g_uc(a, k):
        key, text, x, y = a[:4]
        resto = list(a[4:])
        w = k.get("w", ns["EW"])
        h = k.get("h", ns["EH"])
        nums = [v for v in resto if isinstance(v, (int, float))]
        if len(nums) >= 1:
            w = nums[0]
        if len(nums) >= 2:
            h = nums[1]
        rec["uc"].append(dict(key=key, text=text, x=x, y=y, w=w, h=h))

    hook("uc", g_uc)
    hook("rel", lambda a, k: rec["rel"].append(dict(src=a[0], dst=a[1], label=a[2], via=k.get("via"))))
    hook("actor_assoc", lambda a, k: rec["assoc"].append((a[0], a[1])))
    hook("draw_actor", lambda a, k: rec["actor"].append((a[0], a[1], a[2])))
    hook("group", lambda a, k: rec["group"].append((a[0], a[1], a[2], a[3], a[4])))
    exec(compile(parte_b, nombre_script, "exec"), ns)
    rec["CODE"] = ns["CODE"]
    rec["W"], rec["H"] = ns["W"], ns["H"]
    return rec


class Dibujo:
    def __init__(self):
        self.celdas = []
        self.n = 2

    def nuevo_id(self):
        self.n += 1
        return "c%d" % self.n

    @staticmethod
    def esc(t):
        return html.escape(t, quote=True).replace("\n", "&lt;br&gt;")

    def vertice(self, valor, estilo, x, y, w, h, parent="1"):
        i = self.nuevo_id()
        self.celdas.append(
            '<mxCell id="%s" value="%s" style="%s" vertex="1" parent="%s"><mxGeometry x="%.1f" y="%.1f" width="%.1f" height="%.1f" as="geometry"/></mxCell>'
            % (i, self.esc(valor) if valor else "", estilo, parent, x, y, w, h))
        return i

    def arista(self, estilo, src=None, dst=None, puntos=None, p_ini=None, p_fin=None, valor=""):
        i = self.nuevo_id()
        attrs = 'id="%s" value="%s" style="%s" edge="1" parent="1"' % (i, self.esc(valor), estilo)
        if src:
            attrs += ' source="%s"' % src
        if dst:
            attrs += ' target="%s"' % dst
        geo = '<mxGeometry relative="1" as="geometry">'
        if p_ini:
            geo += '<mxPoint x="%.1f" y="%.1f" as="sourcePoint"/>' % p_ini
        if p_fin:
            geo += '<mxPoint x="%.1f" y="%.1f" as="targetPoint"/>' % p_fin
        if puntos:
            geo += '<Array as="points">' + "".join('<mxPoint x="%.1f" y="%.1f"/>' % p for p in puntos) + "</Array>"
        geo += "</mxGeometry>"
        self.celdas.append("<mxCell %s>%s</mxCell>" % (attrs, geo))
        return i

    def xml(self, ancho, alto, nombre):
        cuerpo = "\n        ".join(self.celdas)
        return ('<?xml version="1.0" encoding="UTF-8"?>\n<mxfile host="app.diagrams.net" agent="MasterBikes" version="24.0.0">\n'
                '  <diagram name="%s" id="casos-de-uso">\n'
                '    <mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="%d" pageHeight="%d" math="0" shadow="0">\n'
                '      <root>\n        <mxCell id="0"/>\n        <mxCell id="1" parent="0"/>\n        %s\n      </root>\n    </mxGraphModel>\n  </diagram>\n</mxfile>\n'
                % (html.escape(nombre), ancho, alto, cuerpo))


def convertir(script, salida, titulo):
    r = capturar(script)
    d = Dibujo()
    NEGRO = "strokeColor=#000000;"
    # --- rectangulo del sistema y textos sueltos
    for p in r["rect"]:
        x, y = p.get_xy()
        d.vertice("", "rounded=0;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#777777;strokeWidth=2;", x, y, p.get_width(), p.get_height())
    for a, k in r["text"]:
        x, y, t = a[0], a[1], a[2]
        fs = k.get("fontsize", 12) * PT
        lineas = t.count("\n") + 1
        ancho = max(len(l) for l in t.split("\n")) * fs * 0.58 + 20
        alto = fs * 1.5 * lineas + 8
        ha = k.get("ha", "center")
        estilo = "text;html=1;strokeColor=none;fillColor=none;whiteSpace=wrap;verticalAlign=middle;fontSize=%d;" % round(fs)
        estilo += "align=left;" if ha == "left" else "align=center;"
        st = 0
        if k.get("fontweight") == "bold":
            st |= 1
        if k.get("style") == "italic":
            st |= 2
        if st:
            estilo += "fontStyle=%d;" % st
        col = k.get("color")
        if col and col.startswith("#"):
            estilo += "fontColor=%s;" % col
        x0 = x if ha == "left" else x - ancho / 2
        d.vertice(t, estilo, x0, y - alto / 2, ancho, alto)
    # --- grupos
    for x0, y0, x1, y1, titulo_g in r["group"]:
        d.vertice(titulo_g, "rounded=1;arcSize=3;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#000000;strokeWidth=1.8;verticalAlign=top;spacingTop=8;fontStyle=1;fontSize=%d;" % round(15 * PT), x0, y0, x1 - x0, y1 - y0)
    # --- casos de uso (óvalo + etiqueta con el código)
    ids = {}
    for u in r["uc"]:
        i = d.vertice(u["text"], "ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#000000;strokeWidth=1.4;fontSize=%d;" % round(12.5 * PT), u["x"] - u["w"] / 2, u["y"] - u["h"] / 2, u["w"], u["h"])
        ids[u["key"]] = i
        bx = u["x"] - 0.707 * u["w"] / 2 + 8
        by = u["y"] - 0.707 * u["h"] / 2 + 5
        rx = (bx - 50) - (u["x"] - u["w"] / 2)
        ry = (by - 17) - (u["y"] - u["h"] / 2)
        d.vertice("CU-%02d" % r["CODE"][u["key"]], "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#000000;fontStyle=1;fontSize=12;spacing=0;", rx, ry, 50, 17, parent=i)
    # --- actores
    actores = {}
    for x, y, nombre in r["actor"]:
        i = d.vertice(nombre, "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;strokeColor=#000000;fillColor=#FFFFFF;strokeWidth=2;fontStyle=1;fontSize=%d;" % round(14 * PT), x - 24, y - 69, 48, 131)
        actores[(x, y - 10)] = i
    # --- asociaciones actor - caso de uso
    for pt, key in r["assoc"]:
        d.arista("endArrow=none;html=1;strokeColor=#000000;strokeWidth=1.4;edgeStyle=none;", src=actores[tuple(pt)], dst=ids[key])
    # --- relaciones include / extend
    for rel in r["rel"]:
        d.arista("edgeStyle=none;html=1;dashed=1;dashPattern=5 3;endArrow=open;endFill=0;strokeColor=#000000;strokeWidth=1.3;fontStyle=2;fontSize=13;labelBackgroundColor=#FFFFFF;",
                 src=ids[rel["src"]], dst=ids[rel["dst"]], puntos=rel["via"], valor=rel["label"])
    # --- líneas sueltas (corredor de Iniciar sesión, generalizaciones)
    for a, k in r["plot"]:
        xs, ys = list(a[0]), list(a[1])
        pts = list(zip(xs, ys))
        d.arista("endArrow=none;html=1;strokeColor=#000000;strokeWidth=1.4;edgeStyle=none;", p_ini=pts[0], p_fin=pts[-1], puntos=pts[1:-1] or None)
    for a, k in r["arrow"]:
        ap = k.get("arrowprops", {})
        if ap.get("arrowstyle") == "-|>":
            d.arista("html=1;endArrow=block;endFill=0;strokeColor=#000000;strokeWidth=1.4;edgeStyle=none;", p_ini=tuple(k["xytext"]), p_fin=tuple(k["xy"]))
    open(os.path.join(CARPETA, salida), "w", encoding="utf-8").write(d.xml(int(r["W"]), int(r["H"]), titulo))
    ET.parse(os.path.join(CARPETA, salida))  # comprueba que el XML esté bien formado
    return len(r["uc"]), len(r["rel"]) + len(r["assoc"]), len(r["actor"])


if __name__ == "__main__":
    for script, salida, tit in [
        ("generar_diagrama_casos_de_uso.py", "diagrama_casos_de_uso.drawio", "Casos de uso (3 actores)"),
        ("generar_diagrama_casos_de_uso_completo.py", "diagrama_casos_de_uso_completo.drawio", "Casos de uso completo (7 actores)"),
    ]:
        n = convertir(script, salida, tit)
        print(salida, "casos de uso:", n[0], "| relaciones y asociaciones:", n[1], "| actores:", n[2])
