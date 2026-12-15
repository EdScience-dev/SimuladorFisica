"""Eletricidade: campo elétrico de cargas, Lei de Ohm com associação de resistores e circuito RC."""
import math

from nucleo.sim import Acao, Caixa, Escolha, Simulacao, Slider, fundo_padrao
from nucleo.tela import COR, conforme_tema, fmt, fmt_cient, misturar, rgba

AREA = "Eletricidade"
K = 8.99e9          # constante eletrostática (N·m²/C²)


# =====================================================================
class CampoEletrico(Simulacao):
    id = "campo_eletrico"
    titulo = "Campo elétrico de cargas pontuais"
    area = AREA
    resumo = ("Monte uma distribuição de cargas e veja as linhas de campo, o mapa do potencial e "
              "como uma carga de prova é empurrada pelo campo.")
    dica = "Arraste as cargas · clique para adicionar · solte fora do palco para remover"
    teoria = r"""
<p>Uma carga $Q$ cria ao seu redor um <b>campo elétrico</b>. Em um ponto à distância $d$:</p>
$$E = \frac{k\,|Q|}{d^2} \qquad k = 8{,}99\times10^{9}\ \mathrm{N\,m^2/C^2}$$
<p>O campo aponta para <b>fora</b> das cargas positivas e para <b>dentro</b> das negativas. Com
várias cargas, os campos se somam como vetores (superposição).</p>
<h3>Força sobre uma carga</h3>
$$\vec F = q\,\vec E$$
<h3>Potencial elétrico</h3>
<p>O potencial é uma grandeza escalar (não tem direção):</p>
$$V = \frac{k\,Q}{d}$$
<p>As faixas mais marcadas no mapa do potencial são <b>equipotenciais</b>: linhas de mesmo $V$. Elas
cruzam as linhas de campo sempre em ângulo reto.</p>
<p class="nota">As linhas de campo nunca se cruzam. Onde elas estão mais juntas, o campo é mais
intenso.</p>
"""
    desafios = (
        "Passe o mouse em pontos a 0,5 m e a 1 m de uma carga isolada. O campo cai pela metade ou a um quarto?",
        "No dipolo, procure um ponto onde o campo seja zero. Ele existe? E com duas cargas positivas?",
        "Nas placas paralelas, compare o campo em vários pontos entre as placas. O que você percebe?",
        "Solte cargas de prova perto do dipolo. A trajetória segue exatamente a linha de campo? Por quê?",
        "Ligue o mapa do potencial. Onde ficam as equipotenciais em relação às linhas de campo?",
    )

    def parametros(self):
        return [
            Escolha("config", "Configuração inicial", [
                ("uma", "Uma carga positiva"), ("dipolo", "Dipolo (+ e −)"),
                ("iguais", "Duas cargas positivas"), ("placas", "Placas paralelas (capacitor)"),
                ("vazio", "Vazio (monte a sua)")]),
            Escolha("clique", "Clique no palco para…", [
                ("mais", "adicionar carga +1 µC"), ("menos", "adicionar carga −1 µC"),
                ("mais2", "adicionar carga +2 µC"), ("menos2", "adicionar carga −2 µC"),
                ("prova", "soltar uma carga de prova (+)")], reinicia=False),
            Caixa("linhas", "Linhas de campo", True),
            Caixa("vetores", "Vetores do campo (grade)", False),
            Caixa("potencial", "Mapa do potencial e equipotenciais", False),
            Acao("limpar_prova", "Remover cargas de prova"),
            Acao("limpar", "Remover todas as cargas"),
        ]

    def reiniciar(self):
        c = self.p["config"]
        if c == "uma":
            self.cargas = [[0.0, 0.0, 2.0]]
        elif c == "dipolo":
            self.cargas = [[-0.6, 0.0, 2.0], [0.6, 0.0, -2.0]]
        elif c == "iguais":
            self.cargas = [[-0.6, 0.0, 2.0], [0.6, 0.0, 2.0]]
        elif c == "placas":
            self.cargas = [[-0.5, -0.9 + 0.18 * k, 0.4] for k in range(11)] + \
                          [[0.5, -0.9 + 0.18 * k, -0.4] for k in range(11)]
        else:
            self.cargas = []
        self.provas = []
        self.arrastando = None
        self.mouse = None
        self._chave = None
        self._camada = None

    def acao(self, nome):
        if nome == "limpar_prova":
            self.provas = []
        elif nome == "limpar":
            self.cargas = []
            self.provas = []

    # ----- física -----
    def campo(self, x, y):
        ex = ey = v = 0.0
        for cx, cy, q in self.cargas:
            dx, dy = x - cx, y - cy
            r2 = dx * dx + dy * dy
            if r2 < 1e-6:
                r2 = 1e-6
            r = math.sqrt(r2)
            kq = K * q * 1e-6
            e = kq / (r2 * r)
            ex += e * dx
            ey += e * dy
            v += kq / r
        return ex, ey, v

    Q_M = 1.2e-4  # carga/massa da carga de prova (C/kg): escolhido para o movimento ser visível

    def passo(self, dt):
        xm, ym = self._limites if hasattr(self, "_limites") else (3.0, 2.0)
        vivas = []
        for p in self.provas:
            restante = dt
            viva = True
            while restante > 0 and viva:
                ex, ey, _ = self.campo(p[0], p[1])
                ax, ay = self.Q_M * ex, self.Q_M * ey
                v = math.hypot(p[2], p[3]) + math.hypot(ax, ay) * restante
                h = min(restante, 0.008 / max(v, 1e-6), 0.02)
                p[2] += ax * h
                p[3] += ay * h
                p[0] += p[2] * h
                p[1] += p[3] * h
                restante -= h
                for cx, cy, q in self.cargas:
                    if math.hypot(p[0] - cx, p[1] - cy) < 0.05:
                        viva = False
                if abs(p[0]) > xm + 0.5 or abs(p[1]) > ym + 0.5:
                    viva = False
            r = p[4]
            if not r or math.hypot(p[0] - r[-1][0], p[1] - r[-1][1]) > 0.01:
                r.append((p[0], p[1]))
                if len(r) > 600:
                    del r[:100]
            if viva:
                vivas.append(p)
        self.provas = vivas

    def linhas_de_campo(self, xm, ym):
        pos = [c for c in self.cargas if c[2] > 0]
        neg = [c for c in self.cargas if c[2] < 0]
        inicio, sentido = (pos, 1.0) if pos else (neg, -1.0)
        ds = 0.025
        linhas = []
        for c in inicio:
            n = max(3, int(round(8 * math.sqrt(abs(c[2])))))
            for k in range(n):
                a = 2 * math.pi * (k + 0.5) / n
                x, y = c[0] + 0.06 * math.cos(a), c[1] + 0.06 * math.sin(a)
                pts = [(c[0], c[1]), (x, y)]
                for _ in range(500):
                    ex, ey, _ = self.campo(x, y)
                    e = math.hypot(ex, ey)
                    if e == 0:
                        break
                    mx, my = x + sentido * ex / e * ds / 2, y + sentido * ey / e * ds / 2
                    ex, ey, _ = self.campo(mx, my)
                    e = math.hypot(ex, ey)
                    if e == 0:
                        break
                    x += sentido * ex / e * ds
                    y += sentido * ey / e * ds
                    pts.append((x, y))
                    if abs(x) > xm + 0.3 or abs(y) > ym + 0.3:
                        break
                    fim = next((o for o in self.cargas if o is not c and math.hypot(x - o[0], y - o[1]) < 0.05), None)
                    if fim is not None:
                        pts.append((fim[0], fim[1]))
                        break
                linhas.append((pts, sentido))
        return linhas

    # ----- desenho -----
    def _montar_camada(self, tela, esc, ox, oy, xm, ym):
        cam = tela.nova_camada()
        cam.limpar()
        cam.grade(40)
        if self.p["potencial"] and self.cargas:
            px = 5 if len(self.cargas) <= 4 else 8   # muitas cargas: resolução menor, para não travar
            gw, gh = max(2, int(tela.W / px)), max(2, int(tela.H / px))
            buf = bytearray(gw * gh * 4)
            # tabela de cores do mapa (lida do tema na hora de montar a camada):
            # no escuro, |V| maior = cor mais viva sobre o fundo escuro;
            # no claro, |V| maior = tom mais forte sobre o fundo quase branco
            fundo, vermelho, azul = conforme_tema(
                ((18, 21, 26), (217, 105, 95), (111, 168, 245)),
                ((249, 250, 251), (222, 106, 88), (82, 136, 222)))
            dV = 4000.0
            i = 0
            for j in range(gh):
                y = (oy - (j + 0.5) * tela.H / gh) / esc
                for k in range(gw):
                    x = ((k + 0.5) * tela.W / gw - ox) / esc
                    _, _, V = self.campo(x, y)
                    a = math.tanh(abs(V) / 20000.0) * 0.75
                    banda = (abs(V) / dV) % 1.0
                    if banda < 0.1 or banda > 0.95:
                        a = min(1.0, a + 0.25)
                    alvo = vermelho if V > 0 else azul
                    buf[i] = int(fundo[0] + (alvo[0] - fundo[0]) * a)
                    buf[i + 1] = int(fundo[1] + (alvo[1] - fundo[1]) * a)
                    buf[i + 2] = int(fundo[2] + (alvo[2] - fundo[2]) * a)
                    buf[i + 3] = 255
                    i += 4
            cam.pixels(buf, gw, gh, 0, 0, tela.W, tela.H)
        if self.p["linhas"] and self.cargas:
            for pts, sentido in self.linhas_de_campo(xm, ym):
                px = [(ox + x * esc, oy - y * esc) for x, y in pts]
                cam.polilinha(px, rgba(COR["texto"], 0.55), 1.3)
                if len(px) > 8:
                    m = len(px) // 2
                    (x1, y1), (x2, y2) = px[m - 1], px[m + 1]
                    if sentido < 0:
                        x1, y1, x2, y2 = x2, y2, x1, y1
                    cam.seta(x1, y1, x2, y2, rgba(COR["texto"], 0.8), 1.3, 8)
        if self.p["vetores"] and self.cargas:
            passo = 38
            forte = self._ambar_forte()
            y = passo / 2
            while y < tela.H:
                x = passo / 2
                while x < tela.W:
                    ex, ey, _ = self.campo((x - ox) / esc, (oy - y) / esc)
                    e = math.hypot(ex, ey)
                    if e > 0:
                        L = 16 * min(1.0, (e / 40000.0) ** 0.35)
                        cor = misturar(COR["linha"], forte, min(1.0, (e / 60000.0) ** 0.4))
                        cam.seta(x - ex / e * L / 2, y + ey / e * L / 2, x + ex / e * L / 2, y - ey / e * L / 2,
                                 cor, 1.4, 6)
                    x += passo
                y += passo
        return cam

    def _ambar_forte(self):
        """Âmbar dos vetores e da sonda; no tema claro, sobre o mapa do potencial, um tom mais escuro."""
        return conforme_tema(COR["ambar"], "#8C4A06" if self.p["potencial"] else COR["ambar"])

    def desenhar(self, tela):
        W, H = tela.W, tela.H
        esc = min(W, H) / 3.0
        ox, oy = W / 2, H / 2
        xm, ym = W / 2 / esc, H / 2 / esc
        self._limites = (xm, ym)
        self._geo = (esc, ox, oy)
        chave = (tuple(tuple(c) for c in self.cargas), W, H, self.p["linhas"], self.p["vetores"],
                 self.p["potencial"])
        if chave != self._chave:
            self._camada = self._montar_camada(tela, esc, ox, oy, xm, ym)
            self._chave = chave
        if self._camada is not None and self._camada.canvas is not None:
            tela.desenhar_camada(self._camada)
        else:
            fundo_padrao(tela)

        # cargas de prova
        for p in self.provas:
            tela.polilinha([(ox + x * esc, oy - y * esc) for x, y in p[4]], rgba(COR["verde"], 0.7), 1.5)
            tela.circulo(ox + p[0] * esc, oy - p[1] * esc, 4.5, COR["verde"])

        # cargas fonte
        for c in self.cargas:
            X, Y = ox + c[0] * esc, oy - c[1] * esc
            r = 7 + 4 * math.sqrt(abs(c[2]))
            cor = COR["vermelho"] if c[2] > 0 else COR["azul"]
            tela.circulo(X, Y, r + 5, rgba(cor, 0.25))
            tela.circulo(X, Y, r, cor, COR["texto"] if c is self.arrastando else None, 2)
            tela.texto("+" if c[2] > 0 else "−", X, Y + 1, COR["fundo"], int(r * 1.5), "center", "middle",
                       negrito=True)

        # sonda no ponteiro
        if self.mouse and self.cargas and self.arrastando is None:
            mx, my = self.mouse
            ex, ey, V = self.campo((mx - ox) / esc, (oy - my) / esc)
            e = math.hypot(ex, ey)
            sonda = self._ambar_forte()
            tela.circulo(mx, my, 3, sonda)
            if e > 0:
                L = 40
                tela.seta(mx, my, mx + ex / e * L, my - ey / e * L, sonda, 2, rotulo="E")
            caixa = f"E = {fmt_cient(e, 3)} N/C   V = {fmt_cient(V, 3)} V"
            tx = mx + 14 if mx < W - 260 else mx - 14
            tela.texto(caixa, tx, my - 14, COR["texto"], 12, "left" if mx < W - 260 else "right", "bottom",
                       mono=True, fundo=rgba(COR["fundo"], 0.85))

        # régua de 1 m
        tela.linha(W - 20 - esc, 22, W - 20, 22, COR["fraco"], 2)
        tela.texto("1 m", W - 20 - esc / 2, 16, COR["fraco"], 11, "center", "bottom", mono=True,
                   fundo=conforme_tema(None, rgba(COR["fundo"], 0.8) if self.p["potencial"] else None))

    def ponteiro(self, tipo, x, y):
        if not hasattr(self, "_geo"):
            return
        esc, ox, oy = self._geo
        wx, wy = (x - ox) / esc, (oy - y) / esc
        if tipo == "baixo":
            perto = min(self.cargas, key=lambda c: math.hypot(c[0] - wx, c[1] - wy), default=None)
            if perto is not None and math.hypot(perto[0] - wx, perto[1] - wy) * esc < 18:
                self.arrastando = perto
                self.cursor = "grabbing"
                return
            modo = self.p["clique"]
            if modo == "prova":
                self.provas.append([wx, wy, 0.0, 0.0, [(wx, wy)]])
            else:
                q = {"mais": 1.0, "menos": -1.0, "mais2": 2.0, "menos2": -2.0}[modo]
                self.cargas.append([wx, wy, q])
        elif tipo == "move":
            self.mouse = (x, y)
            if self.arrastando is not None:
                self.arrastando[0], self.arrastando[1] = wx, wy
            else:
                perto = any(math.hypot(c[0] - wx, c[1] - wy) * esc < 18 for c in self.cargas)
                self.cursor = "grab" if perto else "crosshair"
        elif tipo == "cima":
            if self.arrastando is not None:
                W, H = 2 * ox, 2 * oy
                if x < 0 or y < 0 or x > W or y > H:
                    self.cargas = [c for c in self.cargas if c is not self.arrastando]
                self.arrastando = None
                self.cursor = "grab"

    def medidas(self):
        r = [("Cargas no palco", str(len(self.cargas))),
             ("Carga total", fmt(sum(c[2] for c in self.cargas), 1, "µC")),
             ("Cargas de prova", str(len(self.provas)))]
        if self.mouse and hasattr(self, "_geo"):
            esc, ox, oy = self._geo
            mx, my = self.mouse
            wx, wy = (mx - ox) / esc, (oy - my) / esc
            ex, ey, V = self.campo(wx, wy)
            # campo nulo não tem direção (atan2(0, 0) daria 0°)
            ang = math.degrees(math.atan2(ey, ex)) if (ex or ey) else math.nan
            r += [("#No ponteiro do mouse", ""),
                  ("Posição", f"({fmt(wx, 2)}; {fmt(wy, 2)}) m"),
                  ("Campo E", fmt_cient(math.hypot(ex, ey), 3, "N/C")),
                  ("Direção de E", fmt(ang, 0, "°")),
                  ("Potencial V", fmt_cient(V, 3, "V")),
                  ("Força em 1 µC", fmt_cient(math.hypot(ex, ey) * 1e-6, 3, "N"))]
        return r


# ---------------------------------------------------------------- desenho de circuitos
class Circuito:
    """Ajuda a desenhar circuitos em coordenadas normalizadas (0..1) dentro de uma margem."""

    def __init__(self, tela, mx=80, my=60, topo_extra=0):
        self.tela = tela
        # em palcos pequenos as margens encolhem, senão a largura/altura útil fica zero ou negativa
        # (circuito espelhado). Até 360 × 200 px nada muda.
        mx = min(mx, tela.W / 4)
        topo_extra = min(topo_extra, tela.H / 8)
        my = min(my, (tela.H - topo_extra) / 4)
        self.x0, self.y0 = mx, my + topo_extra
        self.w = tela.W - 2 * mx
        self.h = tela.H - 2 * my - topo_extra

    def p(self, u, v):
        return self.x0 + u * self.w, self.y0 + v * self.h

    def pts(self, lista):
        return [self.p(u, v) for u, v in lista]


def comprimento(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def ponto_em(pts, s):
    for a, b in zip(pts, pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        if s <= seg:
            f = s / seg if seg else 0
            return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        s -= seg
    return pts[-1]


def desenhar_cargas(tela, pts, fase, cor, espaco=24.0):
    """Bolinhas igualmente espaçadas ao longo de um fio, deslocadas por `fase` (px)."""
    L = comprimento(pts)
    if L < 1:
        return
    n = int(L // espaco)
    c = tela.ctx
    c.beginPath()
    for j in range(n):
        s = (fase + j * espaco) % L
        x, y = ponto_em(pts, s)
        c.moveTo(x + 3.2, y)
        c.arc(x, y, 3.2, 0, 2 * math.pi)
    c.fillStyle = cor
    c.fill()


def resistor(tela, x1, y1, x2, y2, brilho=0.0, rotulo=None, lado=1):
    """Resistor em zigue-zague entre (x1,y1) e (x2,y2); `brilho` (0..1) = aquecimento."""
    tam = math.hypot(x2 - x1, y2 - y1)
    if tam < 1e-9:   # palco degenerado: não há onde desenhar
        return
    ux, uy = (x2 - x1) / tam, (y2 - y1) / tam
    nx, ny = -uy, ux
    if brilho > 0.02:
        tela.linha(x1, y1, x2, y2, rgba(COR["vermelho"], 0.35 * brilho), 22 * brilho + 6)
    tela.linha(x1, y1, x2, y2, COR["fundo"], 16)
    pts = [(x1, y1)]
    n = 8
    for i in range(1, n):
        s = tam * i / n
        lado_z = 8 if i % 2 else -8
        pts.append((x1 + ux * s + nx * lado_z, y1 + uy * s + ny * lado_z))
    pts.append((x2, y2))
    tela.polilinha(pts, misturar(COR["fraco"], COR["ambar"], brilho), 2.2)
    if rotulo:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        linhas = rotulo.split("\n")
        if abs(uy) > 0.5:  # vertical: texto ao lado
            for k, txt in enumerate(linhas):
                tela.texto(txt, mx + 18 * lado, my - 8 * (len(linhas) - 1) + 16 * k,
                           COR["texto"] if k == 0 else COR["fraco"], 12,
                           "left" if lado > 0 else "right", "middle", mono=True)
        elif lado > 0:  # horizontal: texto embaixo (dentro do circuito)
            for k, txt in enumerate(linhas):
                tela.texto(txt, mx, my + 16 + 16 * k, COR["texto"] if k == 0 else COR["fraco"], 12,
                           "center", "top", mono=True)
        else:           # horizontal: texto em cima
            for k, txt in enumerate(linhas):
                tela.texto(txt, mx, my - 18 - 16 * (len(linhas) - 1 - k),
                           COR["texto"] if k == 0 else COR["fraco"], 12, "center", "bottom", mono=True)


def bateria(tela, x, y1, y2, rotulo):
    """Bateria vertical: polo + em cima (placa longa), − embaixo."""
    ym = (y1 + y2) / 2
    tela.linha(x, y1, x, ym - 8, COR["fraco"], 2)
    tela.linha(x, ym + 8, x, y2, COR["fraco"], 2)
    tela.linha(x - 18, ym - 8, x + 18, ym - 8, COR["texto"], 3)
    tela.linha(x - 10, ym + 8, x + 10, ym + 8, COR["texto"], 5)
    tela.texto("+", x + 22, ym - 16, COR["vermelho"], 14, "left", "middle", negrito=True)
    tela.texto("−", x + 22, ym + 16, COR["azul"], 14, "left", "middle", negrito=True)
    tela.texto(rotulo, x - 26, ym, COR["ambar"], 13, "right", "middle", mono=True, negrito=True)


def velocidade_px(i):
    """Velocidade visual das cargas (px/s): cresce com a corrente, sem estourar."""
    return math.copysign(min(90 * abs(i) ** 0.6, 400), i)


# =====================================================================
class LeiDeOhm(Simulacao):
    id = "circuito"
    titulo = "Lei de Ohm e associação de resistores"
    area = AREA
    resumo = ("Uma bateria alimenta três resistores em série, em paralelo ou em associação mista. "
              "Veja a corrente em cada ramo, a tensão em cada resistor e quem esquenta mais.")
    teoria = r"""
<p>A <b>1ª Lei de Ohm</b> relaciona a tensão $U$ sobre um resistor, sua resistência $R$ e a
corrente $i$ que o atravessa:</p>
$$U = R\,i$$
<p>A potência dissipada (efeito Joule) é:</p>
$$P = U\,i = R\,i^2 = \frac{U^2}{R}$$
<h3>Associação em série</h3>
<p>A mesma corrente passa por todos; as tensões se somam.</p>
$$R_{eq} = R_1 + R_2 + R_3$$
<h3>Associação em paralelo</h3>
<p>Todos ficam sob a mesma tensão; as correntes se somam (lei dos nós).</p>
$$\frac{1}{R_{eq}} = \frac{1}{R_1} + \frac{1}{R_2} + \frac{1}{R_3}$$
<h3>Associação mista (R1 em série com R2 ∥ R3)</h3>
$$R_{eq} = R_1 + \frac{R_2\,R_3}{R_2 + R_3}$$
<p class="nota">As bolinhas mostram o movimento das cargas: quanto mais rápidas, maior a corrente.
O brilho avermelhado dos resistores indica a potência dissipada.</p>
"""
    desafios = (
        "Em série, qual resistor esquenta mais: o de maior ou o de menor resistência? E em paralelo?",
        "No paralelo, some as correntes dos três ramos. O resultado bate com a corrente total? (Lei dos nós.)",
        "No paralelo, a $R_{eq}$ é maior ou menor que o menor dos resistores?",
        "Na associação mista, qual resistor recebe a corrente total?",
        "Troque o sentido para 'real (elétrons)'. O que muda no desenho? E nos valores?",
    )

    def parametros(self):
        return [
            Escolha("assoc", "Associação", [("serie", "Série"), ("paralelo", "Paralelo"),
                                            ("misto", "Mista: R1 + (R2 ∥ R3)")], reinicia=False),
            Slider("U", "Tensão da bateria", 1, 24, 12, 0.5, "V", reinicia=False),
            Slider("R1", "Resistor R1", 1, 100, 10, 1, "Ω", reinicia=False),
            Slider("R2", "Resistor R2", 1, 100, 20, 1, "Ω", reinicia=False),
            Slider("R3", "Resistor R3", 1, 100, 30, 1, "Ω", reinicia=False),
            Escolha("sentido", "Sentido da corrente mostrado",
                    [("conv", "Convencional (cargas +)"), ("real", "Real (elétrons)")], reinicia=False),
            Caixa("valores", "Mostrar valores nos resistores", True),
        ]

    def reiniciar(self):
        self.fases = {}

    def resolver(self):
        U, R1, R2, R3 = self.p["U"], self.p["R1"], self.p["R2"], self.p["R3"]
        a = self.p["assoc"]
        if a == "serie":
            Req = R1 + R2 + R3
            I = U / Req
            i1 = i2 = i3 = I
        elif a == "paralelo":
            Req = 1 / (1 / R1 + 1 / R2 + 1 / R3)
            I = U / Req
            i1, i2, i3 = U / R1, U / R2, U / R3
        else:
            Rp = R2 * R3 / (R2 + R3)
            Req = R1 + Rp
            I = U / Req
            i1 = I
            Up = I * Rp
            i2, i3 = Up / R2, Up / R3
        return Req, I, (i1, i2, i3), (i1 * R1, i2 * R2, i3 * R3)

    def trechos(self, I, i):
        """Fios como (pontos normalizados, corrente no sentido dos pontos)."""
        i1, i2, i3 = i
        a = self.p["assoc"]
        if a == "serie":
            return [([(0, 0.4), (0, 0), (1, 0), (1, 1), (0, 1), (0, 0.6)], I)]
        if a == "paralelo":
            return [
                ([(0, 0.4), (0, 0), (0.35, 0)], I),
                ([(0.35, 0), (0.65, 0)], i2 + i3),
                ([(0.65, 0), (1, 0)], i3),
                ([(0.35, 0), (0.35, 1)], i1),
                ([(0.65, 0), (0.65, 1)], i2),
                ([(1, 0), (1, 1)], i3),
                ([(1, 1), (0.65, 1)], i3),
                ([(0.65, 1), (0.35, 1)], i2 + i3),
                ([(0.35, 1), (0, 1), (0, 0.6)], I),
            ]
        return [
            ([(0, 0.4), (0, 0), (0.6, 0)], I),
            ([(0.6, 0), (1, 0)], i3),
            ([(0.6, 0), (0.6, 1)], i2),
            ([(1, 0), (1, 1)], i3),
            ([(1, 1), (0.6, 1)], i3),
            ([(0.6, 1), (0, 1), (0, 0.6)], I),
        ]

    def resistores(self):
        """Posição de cada resistor: (u1, v1, u2, v2, lado do texto)."""
        a = self.p["assoc"]
        if a == "serie":
            return [(0.18, 0, 0.42, 0, 1), (0.58, 0, 0.82, 0, 1), (1, 0.3, 1, 0.7, -1)]
        if a == "paralelo":
            return [(0.35, 0.3, 0.35, 0.7, 1), (0.65, 0.3, 0.65, 0.7, 1), (1, 0.3, 1, 0.7, -1)]
        return [(0.18, 0, 0.42, 0, 1), (0.6, 0.3, 0.6, 0.7, 1), (1, 0.3, 1, 0.7, -1)]

    def passo(self, dt):
        Req, I, i, _ = self.resolver()
        sinal = -1 if self.p["sentido"] == "real" else 1
        chave = self.p["assoc"]
        for k, (_, corrente) in enumerate(self.trechos(I, i)):
            self.fases[(chave, k)] = self.fases.get((chave, k), 0.0) + sinal * velocidade_px(corrente) * dt

    def desenhar(self, tela):
        fundo_padrao(tela)
        Req, I, i, U_r = self.resolver()
        cir = Circuito(tela, mx=max(90, tela.W * 0.13), my=max(50, tela.H * 0.14))
        chave = self.p["assoc"]
        real = self.p["sentido"] == "real"
        cor_carga = COR["azul"] if real else COR["ambar"]

        trechos = self.trechos(I, i)
        for pts, _ in trechos:
            tela.polilinha(cir.pts(pts), COR["fraco"], 2)
        for k, (pts, _) in enumerate(trechos):
            desenhar_cargas(tela, cir.pts(pts), self.fases.get((chave, k), 0.0), cor_carga)

        x, y1 = cir.p(0, 0.4)
        _, y2 = cir.p(0, 0.6)
        tela.linha(x, y1 - 1, x, y2 + 1, COR["fundo"], 8)
        bateria(tela, x, y1, y2, fmt(self.p["U"], 1, "V"))

        Rs = (self.p["R1"], self.p["R2"], self.p["R3"])
        for n, ((u1, v1, u2, v2, lado), R, ir, ur) in enumerate(zip(self.resistores(), Rs, i, U_r), 1):
            P = ur * ir
            brilho = min(1.0, (P / 8.0) ** 0.5)
            rot = f"R{n} = {R:.0f} Ω"
            if self.p["valores"]:
                rot += f"\nU = {fmt(ur, 2)} V\ni = {fmt(ir, 3)} A\nP = {fmt(P, 2)} W"
            X1, Y1 = cir.p(u1, v1)
            X2, Y2 = cir.p(u2, v2)
            resistor(tela, X1, Y1, X2, Y2, brilho, rot, lado)

        tela.texto(f"Req = {fmt(Req, 2)} Ω    i total = {fmt(I, 3)} A", 16, 24, COR["teal"], 14,
                   mono=True, negrito=True)
        leg = "● elétrons (sentido real)" if real else "● cargas positivas (sentido convencional)"
        tela.texto(leg, tela.W - 16, 24, cor_carga, 12, "right", mono=True)

    def medidas(self):
        Req, I, i, U_r = self.resolver()
        r = [("#Circuito", ""),
             ("Resistência equivalente", fmt(Req, 2, "Ω")),
             ("Corrente total", fmt(I, 3, "A")),
             ("Potência total", fmt(self.p["U"] * I, 2, "W"))]
        for n, (ir, ur) in enumerate(zip(i, U_r), 1):
            r += [(f"#Resistor R{n}", ""),
                  (f"Tensão U{n}", fmt(ur, 2, "V")),
                  (f"Corrente i{n}", fmt(ir, 3, "A")),
                  (f"Potência P{n}", fmt(ur * ir, 2, "W"))]
        return r


# =====================================================================
class CircuitoRC(Simulacao):
    id = "rc"
    titulo = "Carga e descarga de um capacitor (RC)"
    area = AREA
    resumo = ("Um capacitor se carrega através de um resistor. Mude a chave para descarregá-lo e "
              "descubra o papel da constante de tempo τ = RC.")
    grafico = {"series": [("Vc (V)", COR["teal"]), ("VR = R·i (V)", COR["ambar"])]}
    dica = "Clique na chave para alternar entre carga e descarga"
    teoria = r"""
<p>Um capacitor armazena carga elétrica. A carga $q$ é proporcional à tensão entre as placas:</p>
$$q = C\,V_C$$
<h3>Carga</h3>
<p>Ligado à bateria através de $R$, o capacitor não se carrega instantaneamente:</p>
$$V_C(t) = E\left(1 - e^{-t/\tau}\right) \qquad \tau = R\,C$$
<h3>Descarga</h3>
$$V_C(t) = V_0\,e^{-t/\tau}$$
<p>A corrente é máxima no início e cai exponencialmente: $i = V_R / R$.</p>
<h3>O significado de τ</h3>
<p>Após $1\tau$ o capacitor atinge cerca de <b>63%</b> da carga final; após $5\tau$, mais de
<b>99%</b>. Na prática, considera-se "carregado" depois de 5τ.</p>
<p class="nota">A cada instante, a tensão da bateria se divide entre o resistor e o capacitor:
$E = V_R + V_C$ durante a carga.</p>
"""
    desafios = (
        "Com R = 10 kΩ e C = 100 µF, quanto vale τ? Meça no gráfico o tempo para chegar a 63% de E.",
        "Dobre R. O capacitor carrega mais rápido ou mais devagar? E se dobrar C?",
        "Durante a carga, some $V_R + V_C$ em vários instantes. O que você obtém?",
        "Na descarga, a corrente muda de sentido? Observe o sinal de VR (proporcional a i) no gráfico.",
        "Ligue 'Alternar a chave sozinho' e observe a forma de onda de Vc.",
    )

    def parametros(self):
        return [
            Slider("E", "Tensão da bateria E", 1, 20, 10, 0.5, "V", reinicia=False),
            Slider("R", "Resistência R", 1, 100, 10, 1, "kΩ", reinicia=False),
            Slider("C", "Capacitância C", 10, 1000, 100, 10, "µF", reinicia=False),
            Acao("chave", "Alternar a chave (carga ⇄ descarga)"),
            Caixa("auto", "Alternar a chave sozinho a cada 5τ", False),
        ]

    def reiniciar(self):
        self.Vc = 0.0
        self.carregando = True
        self.ultima_troca = 0.0
        self.fases = [0.0, 0.0, 0.0, 0.0]

    def tau(self):
        return self.p["R"] * 1e3 * self.p["C"] * 1e-6

    def janela_grafico(self):
        return max(10 * self.tau(), 0.5)

    def acao(self, nome):
        if nome == "chave":
            self.carregando = not self.carregando
            self.ultima_troca = self.t

    def corrente(self):
        Es = self.p["E"] if self.carregando else 0.0
        return (Es - self.Vc) / (self.p["R"] * 1e3)

    def passo(self, dt):
        tau = self.tau()
        Es = self.p["E"] if self.carregando else 0.0
        self.Vc = Es + (self.Vc - Es) * math.exp(-dt / tau)
        if self.p["auto"] and self.t - self.ultima_troca >= 5 * tau:
            self.acao("chave")
        i_ma = self.corrente() * 1e3
        v = velocidade_px(i_ma)
        # trechos: 0 = do capacitor até a chave, 1 = trilho de baixo, 2 = ramo da bateria, 3 = ramo B
        self.fases[0] += v * dt
        self.fases[1] += v * dt
        if self.carregando:
            self.fases[2] += v * dt
        else:
            self.fases[3] += -v * dt

    # geometria (normalizada)
    PIVO = (0.42, 0.0)
    A = (0.24, 0.0)
    B = (0.30, 0.34)

    def desenhar(self, tela):
        fundo_padrao(tela)
        cir = Circuito(tela, mx=max(90, tela.W * 0.13), my=max(50, tela.H * 0.15), topo_extra=10)
        self._cir = cir
        i = self.corrente()
        E = self.p["E"]

        bat = [(0, 0.4), (0, 0), self.A]                       # bateria (+) até o terminal A
        ramo_b = [self.B, (self.B[0], 1)]                      # terminal B até o trilho de baixo
        topo = [self.PIVO, (1, 0), (1, 0.42)]                  # chave → resistor → placa de cima
        baixo = [(1, 0.58), (1, 1), (self.B[0], 1)]            # placa de baixo → trilho
        volta = [(self.B[0], 1), (0, 1), (0, 0.6)]             # trilho → bateria (−)

        for pts in (bat, ramo_b, topo, baixo, volta):
            tela.polilinha(cir.pts(pts), COR["fraco"], 2)
        cor_q = COR["ambar"]
        desenhar_cargas(tela, cir.pts(topo), self.fases[0], cor_q)
        desenhar_cargas(tela, cir.pts(baixo), self.fases[1], cor_q)
        desenhar_cargas(tela, cir.pts(volta + []), self.fases[2], cor_q)
        desenhar_cargas(tela, cir.pts(bat), self.fases[2], cor_q)
        desenhar_cargas(tela, cir.pts(ramo_b), self.fases[3], cor_q)

        # bateria
        x, y1 = cir.p(0, 0.4)
        _, y2 = cir.p(0, 0.6)
        tela.linha(x, y1 - 1, x, y2 + 1, COR["fundo"], 8)
        bateria(tela, x, y1, y2, fmt(E, 1, "V"))

        # chave
        px, py = cir.p(*self.PIVO)
        ax, ay = cir.p(*self.A)
        bx, by = cir.p(*self.B)
        tela.linha(ax + 1, ay, px - 1, py, COR["fundo"], 6)
        destino = (ax, ay) if self.carregando else (bx, by)
        tela.linha(px, py, destino[0], destino[1], COR["texto"], 3)
        for (tx, ty), nome in (((ax, ay), "A"), ((bx, by), "B")):
            tela.circulo(tx, ty, 5, COR["fundo"], COR["texto"], 2)
            tela.texto(nome, tx - 10, ty - 8, COR["fraco"], 12, "right", "bottom", mono=True)
        tela.circulo(px, py, 5, COR["texto"])
        estado = "CARGA (chave em A)" if self.carregando else "DESCARGA (chave em B)"
        tela.texto(estado, px, py - 30, COR["teal"] if self.carregando else COR["rosa"], 13, "center",
                   "bottom", mono=True, negrito=True)
        self._chave_px = (px, py, ax, ay, bx, by)

        # resistor
        r1 = cir.p(0.58, 0)
        r2 = cir.p(0.84, 0)
        VR = i * self.p["R"] * 1e3
        resistor(tela, r1[0], r1[1], r2[0], r2[1], min(1.0, abs(i) * 1e3 / 2),
                 f"R = {self.p['R']:.0f} kΩ\nVR = {fmt(VR, 2)} V")

        # capacitor
        cx, cy1 = cir.p(1, 0.42)
        _, cy2 = cir.p(1, 0.58)
        meia = 34
        tela.linha(cx - meia, cy1, cx + meia, cy1, COR["texto"], 4)
        tela.linha(cx - meia, cy2, cx + meia, cy2, COR["texto"], 4)
        n = int(round(7 * min(1.0, abs(self.Vc) / max(E, 1e-9))))
        for k in range(n):
            xx = cx - meia + 6 + k * (2 * meia - 12) / 6
            tela.texto("+", xx, cy1 - 10, COR["vermelho"], 13, "center", "middle", negrito=True)
            tela.texto("−", xx, cy2 + 11, COR["azul"], 13, "center", "middle", negrito=True)
        tela.texto(f"C = {self.p['C']:.0f} µF", cx - meia - 10, (cy1 + cy2) / 2 - 9, COR["texto"], 12,
                   "right", "middle", mono=True)
        tela.texto(f"Vc = {fmt(self.Vc, 2)} V", cx - meia - 10, (cy1 + cy2) / 2 + 9, COR["fraco"], 12,
                   "right", "middle", mono=True)

        tela.texto(f"τ = RC = {fmt(self.tau(), 2)} s", 16, 24, COR["teal"], 14, mono=True, negrito=True)
        pct = self.Vc / E * 100 if E else 0
        tela.texto(f"Vc = {fmt(pct, 1)}% de E", 16, 44, COR["fraco"], 12, mono=True)

    def ponteiro(self, tipo, x, y):
        if not hasattr(self, "_chave_px"):
            return
        px, py, ax, ay, bx, by = self._chave_px
        perto = min(math.hypot(x - (px + ax) / 2, y - (py + ay) / 2),
                    math.hypot(x - (px + bx) / 2, y - (py + by) / 2), math.hypot(x - px, y - py)) < 40
        if tipo == "baixo" and perto:
            self.acao("chave")
        elif tipo == "move":
            self.cursor = "pointer" if perto else "default"

    def medidas(self):
        i = self.corrente()
        R = self.p["R"] * 1e3
        C = self.p["C"] * 1e-6
        return [
            ("Chave", "carga (A)" if self.carregando else "descarga (B)"),
            ("Constante de tempo τ = RC", fmt(self.tau(), 3, "s")),
            ("Tempo desde a última troca", fmt(self.t - self.ultima_troca, 2, "s")),
            ("… em unidades de τ", fmt((self.t - self.ultima_troca) / self.tau(), 2, "τ")),
            ("#Valores", ""),
            ("Tensão no capacitor Vc", fmt(self.Vc, 3, "V")),
            ("Tensão no resistor VR", fmt(i * R, 3, "V")),
            ("Corrente i", fmt(i * 1e3, 3, "mA")),
            ("Carga q = C·Vc", fmt_cient(C * self.Vc, 3, "C")),
            ("Energia U = C·Vc²/2", fmt(0.5 * C * self.Vc ** 2 * 1e3, 3, "mJ")),
        ]

    def amostra(self):
        return (self.Vc, self.corrente() * self.p["R"] * 1e3)


SIMS = [CampoEletrico, LeiDeOhm, CircuitoRC]
