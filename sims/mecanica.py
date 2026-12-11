"""Mecânica: lançamento oblíquo, pêndulo, massa-mola, plano inclinado e colisões."""
import math

from nucleo.grafico import casas_para, passo_bonito
from nucleo.sim import GRAVIDADES, Acao, Caixa, Escolha, Simulacao, Slider, fundo_padrao
from nucleo.tela import COR, Mapa, conforme_tema, fmt, rgba, tema_claro

AREA = "Mecânica"


# ----- cores que mudam com o tema (sempre calculadas na hora do desenho) -----
def _estrutura():
    """Contorno de teto, parede, rampa, chão e marcações do trilho.
    No claro, COR["linha"] quase some no fundo branco e se confunde com a grade."""
    return conforme_tema(COR["linha"], "#A9B3BF")


def _piso():
    """Faixa do chão / trilho. No claro, COR["sup2"] some no fundo quase branco."""
    return conforme_tema(COR["sup2"], COR["linha"])


_HALO = ((-1.2, -1.2), (1.2, -1.2), (-1.2, 1.2), (1.2, 1.2))   # 4 cópias deslocadas = contorno de ~1 px


def _texto_halo(tela, txt, x, y, cor, tam=12, alinhar="center", base="middle"):
    """Rótulo em negrito que pode cair sobre a massa, o bloco ou outra seta.
    No tema claro ganha um contorno fino da cor do fundo (só em volta das letras), que o separa
    do que está atrás. No escuro é um tela.texto comum, como antes."""
    halo = conforme_tema(None, COR["fundo"])
    if halo:
        for dx, dy in _HALO:
            tela.texto(txt, x + dx, y + dy, halo, tam, alinhar, base, negrito=True)
    tela.texto(txt, x, y, cor, tam, alinhar, base, negrito=True)


def _seta(tela, x1, y1, x2, y2, cor, larg, cabeca=9.0, rotulo=None):
    """tela.seta com rótulo. No tema escuro é idêntica a tela.seta; no claro, o rótulo sai com halo."""
    if not rotulo or not tema_claro():
        tela.seta(x1, y1, x2, y2, cor, larg, cabeca, rotulo)
        return
    tam = math.hypot(x2 - x1, y2 - y1)
    if tam < 0.5:
        return
    tela.seta(x1, y1, x2, y2, cor, larg, cabeca)
    ux, uy = (x2 - x1) / tam, (y2 - y1) / tam
    # mesma posição do rótulo em Tela.seta
    _texto_halo(tela, rotulo, x2 + ux * 8 - uy * 10, y2 + uy * 8 + ux * 10, cor)


def eixos_metros(tela, mapa, xmax, ymax, x0=0.0, y0=0.0):
    """Eixos com marcações em metros (origem no canto inferior esquerdo da região)."""
    px = passo_bonito(xmax - x0, 6)
    py = passo_bonito(ymax - y0, 5)
    cx, cy = casas_para(px), casas_para(py)
    X0, Y0 = mapa.xy(x0, y0)
    tela.linha(X0, Y0, mapa.x(xmax), Y0, COR["fraco"], 1)
    tela.linha(X0, Y0, X0, mapa.y(ymax), COR["fraco"], 1)
    v = math.ceil(x0 / px) * px
    while v <= xmax + 1e-9:
        x = mapa.x(v)
        tela.linha(x, Y0, x, Y0 + 5, COR["fraco"], 1)
        tela.texto(fmt(v, cx), x, Y0 + 8, COR["fraco"], 11, "center", "top", mono=True)
        v += px
    v = math.ceil(y0 / py) * py
    while v <= ymax + 1e-9:
        y = mapa.y(v)
        if v > y0:
            tela.linha(X0 - 5, y, X0, y, COR["fraco"], 1)
            tela.texto(fmt(v, cy), X0 - 8, y, COR["fraco"], 11, "right", "middle", mono=True)
        v += py
    tela.texto("x (m)", mapa.x(xmax), Y0 - 6, COR["fraco"], 11, "right", "bottom", mono=True)
    tela.texto("y (m)", X0 + 6, mapa.y(ymax), COR["fraco"], 11, "left", "top", mono=True)


# =====================================================================
class Lancamento(Simulacao):
    id = "lancamento"
    titulo = "Lançamento oblíquo"
    area = AREA
    resumo = ("Um projétil é lançado com velocidade e ângulo escolhidos. Na horizontal o movimento "
              "é uniforme; na vertical, uniformemente variado por causa da gravidade.")
    grafico = {"series": [("altura y (m)", COR["teal"]), ("vy (m/s)", COR["ambar"])], "janela": None}
    teoria = r"""
<p>O lançamento oblíquo é a soma de dois movimentos independentes. A velocidade inicial
$v_0$ se divide em uma componente horizontal e uma vertical:</p>
$$v_{0x} = v_0\cos\theta \qquad v_{0y} = v_0\,\mathrm{sen}\,\theta$$
<h3>Horizontal: movimento uniforme (MU)</h3>
<p>Sem resistência do ar, nada acelera o projétil na horizontal: $v_x$ é constante.</p>
$$x = v_{0x}\,t$$
<h3>Vertical: movimento uniformemente variado (MUV)</h3>
<p>A gravidade freia o projétil na subida e o acelera na descida.</p>
$$y = h_0 + v_{0y}\,t - \frac{g\,t^2}{2} \qquad v_y = v_{0y} - g\,t$$
<h3>Alcance e altura máxima (lançado do chão)</h3>
$$A = \frac{v_0^2\,\mathrm{sen}\,2\theta}{g} \qquad H = \frac{v_0^2\,\mathrm{sen}^2\theta}{2g}$$
<p class="nota">Os pontos do rastro são marcados a cada 0,1 s. Repare que eles ficam igualmente
espaçados na horizontal (MU), mas não na vertical (MUV).</p>
"""
    desafios = (
        "Mantenha $v_0$ fixo e teste 30°, 45° e 60°. Qual ângulo dá o maior alcance?",
        "Compare 30° com 60° (ângulos complementares). O que acontece com o alcance? E com o tempo de voo?",
        "Troque a Terra pela Lua com o mesmo lançamento. Quantas vezes o alcance aumenta? Compare com $g_T/g_L$.",
        "Ligue a resistência do ar. O ângulo de maior alcance continua sendo 45°?",
        "No ponto mais alto da trajetória, a velocidade é zero? Observe os vetores.",
    )

    def parametros(self):
        return [
            Slider("v0", "Velocidade inicial", 1, 40, 20, 0.5, "m/s"),
            Slider("ang", "Ângulo de lançamento", 0, 90, 45, 1, "°"),
            Slider("h0", "Altura inicial", 0, 30, 0, 1, "m"),
            Escolha("g", "Gravidade", GRAVIDADES),
            Caixa("ar", "Resistência do ar", False, reinicia=True),
            Caixa("vetores", "Mostrar vetores de velocidade", True),
            Caixa("comparar", "Manter trajetórias anteriores", True),
            Acao("limpar", "Apagar trajetórias anteriores"),
        ]

    K_AR = 0.01  # coeficiente de arrasto por massa (1/m), da ordem de uma bola de beisebol

    def previsto(self):
        v0, g, h0 = self.p["v0"], self.p["g"], self.p["h0"]
        th = math.radians(self.p["ang"])
        vx, vy = v0 * math.cos(th), v0 * math.sin(th)
        tv = (vy + math.sqrt(vy * vy + 2 * g * h0)) / g
        return tv, vx * tv, h0 + vy * vy / (2 * g)

    def reiniciar(self):
        if not hasattr(self, "anteriores"):
            self.anteriores = []
        elif self.terminou_antes and self.p["comparar"] and len(self.rastro) > 3:
            self.anteriores.append((self.rastro, self.rotulo))
            self.anteriores = self.anteriores[-6:]
        th = math.radians(self.p["ang"])
        self.x, self.y = 0.0, self.p["h0"]
        self.vx = self.p["v0"] * math.cos(th)
        self.vy = self.p["v0"] * math.sin(th)
        self.rastro = [(self.x, self.y)]
        self.marcas = [(self.x, self.y)]
        self.prox_marca = 0.1
        self.ymax_real = self.y
        self.rotulo = f"{self.p['ang']:.0f}°, {fmt(self.p['v0'], 1)} m/s"
        self.terminou_antes = False

    def acao(self, nome):
        if nome == "limpar":
            self.anteriores = []

    def _deriv(self, vx, vy):
        g = self.p["g"]
        if self.p["ar"]:
            v = math.hypot(vx, vy)
            return -self.K_AR * v * vx, -g - self.K_AR * v * vy
        return 0.0, -g

    def passo(self, dt):
        n = max(1, int(math.ceil(dt / 0.004)))
        h = dt / n
        for _ in range(n):
            x0, y0, vx0, vy0 = self.x, self.y, self.vx, self.vy
            # Runge-Kutta 4
            a1 = self._deriv(vx0, vy0)
            a2 = self._deriv(vx0 + a1[0] * h / 2, vy0 + a1[1] * h / 2)
            a3 = self._deriv(vx0 + a2[0] * h / 2, vy0 + a2[1] * h / 2)
            a4 = self._deriv(vx0 + a3[0] * h, vy0 + a3[1] * h)
            k1 = (vx0, vy0)
            k2 = (vx0 + a1[0] * h / 2, vy0 + a1[1] * h / 2)
            k3 = (vx0 + a2[0] * h / 2, vy0 + a2[1] * h / 2)
            k4 = (vx0 + a3[0] * h, vy0 + a3[1] * h)
            self.x += h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
            self.y += h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
            self.vx += h / 6 * (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0])
            self.vy += h / 6 * (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1])
            self.ymax_real = max(self.ymax_real, self.y)
            if self.y < 0 and (self.t > 0 or self.vy < 0):
                f = y0 / (y0 - self.y) if y0 != self.y else 1.0
                self.x = x0 + (self.x - x0) * f
                self.vx = vx0 + (self.vx - vx0) * f
                self.vy = vy0 + (self.vy - vy0) * f
                self.y = 0.0
                self.rastro.append((self.x, self.y))
                self.terminou = True
                self.terminou_antes = True
                return
        if math.hypot(self.x - self.rastro[-1][0], self.y - self.rastro[-1][1]) > 0.05:
            self.rastro.append((self.x, self.y))
        while self.t + dt >= self.prox_marca:
            self.marcas.append((self.x, self.y))
            self.prox_marca += 0.1

    def desenhar(self, tela):
        W, H = tela.W, tela.H
        tv, A, Hm = self.previsto()
        xmax = max(A, 5.0)
        ymax = max(Hm, self.p["h0"], 2.0)
        for r, _ in self.anteriores:
            xmax = max(xmax, max(p[0] for p in r))
            ymax = max(ymax, max(p[1] for p in r))
        xmax *= 1.08
        ymax *= 1.15
        esq, base = 62, 46
        esc = min((W - esq - 24) / xmax, (H - base - 24) / ymax)
        m = Mapa(esc, esq, H - base)

        tela.limpar()
        tela.retangulo(0, H - base, W, base, conforme_tema(COR["superficie"], COR["sup2"]))   # chão
        eixos_metros(tela, m, xmax, ymax)

        # torre de lançamento
        h0 = self.p["h0"]
        if h0 > 0:
            tela.retangulo(m.x(0) - 14, m.y(h0), 14, h0 * esc, COR["sup2"], _estrutura(), 1)

        # trajetórias anteriores
        for i, (r, rot) in enumerate(self.anteriores):
            pts = [m.xy(*p) for p in r]
            tela.polilinha(pts, rgba(COR["fraco"], 0.55), 1.5)
            fx, fy = pts[-1]
            tela.texto(rot, fx, fy - 14 - 12 * (i % 2), COR["fraco"], 11, "center", "bottom", mono=True)

        # previsões (sem ar)
        tela.linha(m.x(0), m.y(Hm), m.x(xmax), m.y(Hm), rgba(COR["ambar"], 0.5), 1, (5, 5))
        tela.texto(f"H previsto = {fmt(Hm, 1)} m", m.x(xmax) - 4, m.y(Hm) - 6, COR["ambar"], 11,
                   "right", "bottom", mono=True)
        ax = m.x(A)
        tela.polilinha([(ax, m.y(0)), (ax - 6, m.y(0) + 10), (ax + 6, m.y(0) + 10)], None, 1,
                       fechar=True, preencher=COR["ambar"])
        tela.texto(f"A previsto = {fmt(A, 1)} m", ax, m.y(0) + 26, COR["ambar"], 11, "center", "top", mono=True)

        # canhão
        th = math.radians(self.p["ang"])
        cx, cy = m.xy(0, h0)
        tela.salvar()
        tela.transladar(cx, cy)
        tela.rotacionar(-th)
        tela.retangulo(-6, -7, 40, 14, COR["sup2"], COR["teal"], 1.5, raio=3)
        tela.restaurar()
        tela.circulo(cx, cy, 9, COR["linha"], COR["teal"], 1.5)

        # rastro e marcas a cada 0,1 s
        tela.polilinha([m.xy(*p) for p in self.rastro], rgba(COR["teal"], 0.5), 1.5)
        for p in self.marcas:
            X, Y = m.xy(*p)
            tela.circulo(X, Y, 2.5, COR["teal"])

        # projétil
        X, Y = m.xy(self.x, self.y)
        tela.circulo(X, Y, 7, COR["texto"], COR["teal"], 2)

        if self.p["vetores"]:
            ev = 70.0 / max(self.p["v0"], 1.0)
            tela.seta(X, Y, X + self.vx * ev, Y, COR["teal"], 2, rotulo="vx")
            tela.seta(X, Y, X, Y - self.vy * ev, COR["ambar"], 2, rotulo="vy")
            tela.seta(X, Y, X + self.vx * ev, Y - self.vy * ev, COR["texto"], 2.2, rotulo="v")

    def medidas(self):
        tv, A, Hm = self.previsto()
        r = [
            ("#Agora", ""),
            ("Posição x", fmt(self.x, 2, "m")),
            ("Altura y", fmt(self.y, 2, "m")),
            ("vx", fmt(self.vx, 2, "m/s")),
            ("vy", fmt(self.vy, 2, "m/s")),
            ("|v|", fmt(math.hypot(self.vx, self.vy), 2, "m/s")),
            ("Altura máxima atingida", fmt(self.ymax_real, 2, "m")),
            ("#Previsto pela teoria (sem ar)", ""),
            ("Tempo de voo", fmt(tv, 2, "s")),
            ("Alcance A", fmt(A, 2, "m")),
            ("Altura máxima H", fmt(Hm, 2, "m")),
        ]
        return r

    def amostra(self):
        return (self.y, self.vy)


# =====================================================================
class Pendulo(Simulacao):
    id = "pendulo"
    titulo = "Pêndulo simples"
    area = AREA
    resumo = ("Uma massa presa a um fio oscila sob a ação da gravidade. Descubra do que o "
              "período depende e do que ele não depende.")
    grafico = {"series": [("θ (graus)", COR["teal"])], "janela": 10}
    dica = "Arraste a massa para mudar o ângulo"
    teoria = r"""
<p>Quando o pêndulo é afastado da vertical, a componente do peso ao longo da trajetória,
$P\,\mathrm{sen}\,\theta$, puxa a massa de volta. É a <b>força restauradora</b>.</p>
$$F_{rest} = -\,m\,g\,\mathrm{sen}\,\theta$$
<h3>Período para pequenas oscilações</h3>
<p>Para ângulos pequenos (até uns 15°), $\mathrm{sen}\,\theta \approx \theta$ e o movimento
é um MHS, com período:</p>
$$T = 2\pi\sqrt{\frac{L}{g}}$$
<p>Repare que a massa <b>não aparece</b> na fórmula.</p>
<h3>Energia</h3>
$$E_c = \frac{m v^2}{2} \qquad E_p = m\,g\,L\,(1-\cos\theta) \qquad E_m = E_c + E_p$$
<p class="nota">Para ângulos grandes, o período real fica maior que o previsto pela fórmula.
Compare o "T medido" com o "T teórico" a 10° e a 80°.</p>
"""
    desafios = (
        "Mude a massa durante a oscilação. O período muda?",
        "Quadruplique o comprimento (0,5 m → 2 m). O que acontece com o período?",
        "Leve o pêndulo para a Lua. Quanto vale o período lá?",
        "Compare o T medido com o T teórico a 10°, 45° e 80°. A partir de que ângulo a fórmula falha?",
        "Ligue o amortecimento. Para onde vai a energia mecânica?",
    )

    def parametros(self):
        return [
            Slider("L", "Comprimento do fio", 0.2, 3.0, 1.0, 0.05, "m"),
            Slider("ang0", "Ângulo inicial", 2, 90, 20, 1, "°"),
            Slider("m", "Massa", 0.1, 5.0, 1.0, 0.1, "kg", reinicia=False),
            Escolha("g", "Gravidade", GRAVIDADES),
            Slider("b", "Amortecimento (atrito com o ar)", 0, 0.5, 0, 0.01, "1/s", reinicia=False),
            Caixa("forcas", "Mostrar forças", True),
        ]

    def reiniciar(self):
        self.th = math.radians(self.p["ang0"])
        self.w = 0.0
        self.arrastando = False
        self.T_medido = None
        self.ultimo_cruz = None
        self.rastro = []

    def _acel(self, th, w):
        return -(self.p["g"] / self.p["L"]) * math.sin(th) - self.p["b"] * w

    def passo(self, dt):
        if self.arrastando:
            return
        n = max(1, int(math.ceil(dt / 0.004)))
        h = dt / n
        for i in range(n):
            th, w = self.th, self.w
            k1t, k1w = w, self._acel(th, w)
            k2t, k2w = w + k1w * h / 2, self._acel(th + k1t * h / 2, w + k1w * h / 2)
            k3t, k3w = w + k2w * h / 2, self._acel(th + k2t * h / 2, w + k2w * h / 2)
            k4t, k4w = w + k3w * h, self._acel(th + k3t * h, w + k3w * h)
            self.th += h / 6 * (k1t + 2 * k2t + 2 * k3t + k4t)
            self.w += h / 6 * (k1w + 2 * k2w + 2 * k3w + k4w)
            # período: cruzamentos de θ = 0 subindo
            if th < 0 <= self.th:
                tc = self.t + h * i + h * (-th) / (self.th - th)
                if self.ultimo_cruz is not None:
                    self.T_medido = tc - self.ultimo_cruz
                self.ultimo_cruz = tc

    def _geom(self, tela):
        L = self.p["L"]
        esc = tela.H * 0.78 / max(L, 1.2)
        px, py = tela.W / 2, tela.H * 0.1
        return esc, px, py

    def desenhar(self, tela):
        fundo_padrao(tela)
        W, H = tela.W, tela.H
        L, m, g = self.p["L"], self.p["m"], self.p["g"]
        esc, px, py = self._geom(tela)
        self._ultima_geom = (esc, px, py)
        Lp = L * esc
        bx, by = px + Lp * math.sin(self.th), py + Lp * math.cos(self.th)

        # teto
        estr = _estrutura()
        tela.retangulo(px - 60, py - 10, 120, 10, COR["sup2"], estr, 1)
        for i in range(7):
            x = px - 55 + i * 18
            tela.linha(x, py - 10, x + 8, py - 18, estr, 1)
        # vertical e amplitude
        tela.linha(px, py, px, py + Lp + 20, estr, 1, (4, 4))
        a0 = math.radians(self.p["ang0"])
        tela.arco(px, py, Lp, math.pi / 2 - a0, math.pi / 2 + a0, rgba(COR["fraco"], 0.6), 1)
        # ângulo
        if abs(self.th) > 0.02:
            r = min(46, Lp * 0.4)
            a_ini, a_fim = math.pi / 2, math.pi / 2 - self.th
            tela.arco(px, py, r, min(a_ini, a_fim), max(a_ini, a_fim), COR["ambar"], 1.5)
            am = math.pi / 2 - self.th / 2
            tela.texto("θ", px + (r + 10) * math.cos(am), py + (r + 10) * math.sin(am), COR["ambar"], 13,
                       "center", "middle", negrito=True)
        # fio e massa
        tela.linha(px, py, bx, by, COR["texto"], 1.5)
        tela.circulo(px, py, 4, COR["texto"])
        rb = 8 + 5 * m ** (1 / 3)
        tela.circulo(bx, by, rb, COR["teal"] if not self.arrastando else COR["ambar"], COR["texto"], 1.5)

        if self.p["forcas"]:
            P = m * g
            T = m * (g * math.cos(self.th) + L * self.w ** 2)
            ef = min(70.0, H * 0.14) / P
            _seta(tela, bx, by, bx, by + P * ef, COR["vermelho"], 2.2, rotulo="P")
            ux, uy = (px - bx) / Lp, (py - by) / Lp
            _seta(tela, bx, by, bx + ux * T * ef, by + uy * T * ef, COR["azul"], 2.2, rotulo="T")
            # componente tangencial do peso (restauradora); o rótulo costuma cair sobre a massa
            Pt = -P * math.sin(self.th)
            tx, ty = math.cos(self.th), -math.sin(self.th)  # tangente no sentido de θ crescente (tela)
            _seta(tela, bx, by, bx + tx * Pt * ef, by + ty * Pt * ef, COR["ambar"], 2, rotulo="P·senθ")

        # régua
        um = 0.5 if L < 1.5 else 1.0
        tela.linha(W - 20 - um * esc, H - 24, W - 20, H - 24, COR["fraco"], 2)
        tela.texto(f"{fmt(um, 1)} m", W - 20 - um * esc / 2, H - 30, COR["fraco"], 11, "center", "bottom",
                   mono=True)

    def ponteiro(self, tipo, x, y):
        if not hasattr(self, "_ultima_geom"):
            return
        esc, px, py = self._ultima_geom
        Lp = self.p["L"] * esc
        bx, by = px + Lp * math.sin(self.th), py + Lp * math.cos(self.th)
        if tipo == "baixo" and math.hypot(x - bx, y - by) < 30:
            self.arrastando = True
            self.cursor = "grabbing"
        elif tipo == "move":
            if self.arrastando:
                self.th = math.atan2(x - px, max(y - py, -1e9))
                self.th = max(-math.pi * 0.95, min(math.pi * 0.95, self.th))
                self.w = 0.0
            else:
                self.cursor = "grab" if math.hypot(x - bx, y - by) < 30 else "default"
        elif tipo == "cima" and self.arrastando:
            self.arrastando = False
            self.cursor = "grab"
            self.T_medido = None
            self.ultimo_cruz = None
            self.definir("ang0", round(min(90, max(2, abs(math.degrees(self.th))))))

    def medidas(self):
        L, m, g = self.p["L"], self.p["m"], self.p["g"]
        v = L * abs(self.w)
        Ec = 0.5 * m * v * v
        Ep = m * g * L * (1 - math.cos(self.th))
        return [
            ("Ângulo θ", fmt(math.degrees(self.th), 1, "°")),
            ("Velocidade", fmt(v, 2, "m/s")),
            ("#Período", ""),
            ("T teórico 2π√(L/g)", fmt(2 * math.pi * math.sqrt(L / g), 3, "s")),
            ("T medido", fmt(self.T_medido, 3, "s") if self.T_medido else "aguardando…"),
            ("#Energia", ""),
            ("Cinética Ec", fmt(Ec, 3, "J")),
            ("Potencial Ep", fmt(Ep, 3, "J")),
            ("Mecânica Em", fmt(Ec + Ep, 3, "J")),
        ]

    def amostra(self):
        return (math.degrees(self.th),)


# =====================================================================
class MassaMola(Simulacao):
    id = "massa_mola"
    titulo = "Sistema massa-mola"
    area = AREA
    resumo = ("Um bloco preso a uma mola oscila em movimento harmônico simples (MHS). "
              "Acompanhe a troca entre energia cinética e potencial elástica.")
    grafico = {"series": [("x (m)", COR["teal"]), ("v (m/s)", COR["ambar"])], "janela": 10}
    dica = "Arraste o bloco para esticar ou comprimir a mola"
    teoria = r"""
<p>A mola exerce uma força proporcional à deformação $x$ e sempre contrária a ela
(<b>Lei de Hooke</b>):</p>
$$F = -k\,x$$
<p>Com essa força restauradora, o bloco executa um <b>movimento harmônico simples</b>:</p>
$$x(t) = A\cos(\omega t) \qquad \omega = \sqrt{\frac{k}{m}} \qquad T = 2\pi\sqrt{\frac{m}{k}}$$
<h3>Energia</h3>
$$E_c = \frac{m v^2}{2} \qquad E_p = \frac{k x^2}{2} \qquad E_m = \frac{k A^2}{2}$$
<p>Sem atrito, a energia mecânica é constante: nos extremos ela é toda potencial e, no
centro, toda cinética.</p>
<p class="nota">O período não depende da amplitude, só de $m$ e $k$.</p>
"""
    desafios = (
        "Dobre a amplitude. O período muda? E a energia mecânica, aumenta quantas vezes?",
        "Quadruplique a massa. O período dobra?",
        "Onde a velocidade é máxima? E a aceleração? Use o gráfico e as medidas.",
        "Ligue o atrito. Observe as barras de energia: para onde vai a energia perdida?",
    )

    def parametros(self):
        return [
            Slider("k", "Constante elástica k", 5, 100, 20, 1, "N/m", reinicia=False),
            Slider("m", "Massa do bloco", 0.2, 5, 1, 0.1, "kg", reinicia=False),
            Slider("A", "Amplitude inicial", 0.05, 0.5, 0.3, 0.01, "m"),
            Slider("b", "Atrito (amortecimento)", 0, 2, 0, 0.05, "kg/s", reinicia=False),
            Caixa("energia", "Mostrar barras de energia", True),
            Caixa("forca", "Mostrar força e velocidade", True),
        ]

    def reiniciar(self):
        self.x = self.p["A"]
        self.v = 0.0
        self.arrastando = False
        self.E_ref = 0.5 * self.p["k"] * self.x ** 2

    def ao_mudar(self, nome):
        if nome in ("k", "m"):
            self.E_ref = max(self._energia(), 1e-9)

    def _energia(self):
        return 0.5 * self.p["m"] * self.v ** 2 + 0.5 * self.p["k"] * self.x ** 2

    def passo(self, dt):
        if self.arrastando:
            return
        k, m, b = self.p["k"], self.p["m"], self.p["b"]
        n = max(1, int(math.ceil(dt / 0.002)))
        h = dt / n
        for _ in range(n):
            # Verlet com velocidade (estável e conserva bem a energia)
            a = (-k * self.x - b * self.v) / m
            self.x += self.v * h + 0.5 * a * h * h
            a2 = (-k * self.x - b * self.v) / m
            self.v += 0.5 * (a + a2) * h

    def _geom(self, tela):
        W, H = tela.W, tela.H
        esc = W * 0.3 / 0.5
        x_eq = W * 0.55
        y_chao = H * 0.45
        return esc, x_eq, y_chao

    def desenhar(self, tela):
        fundo_padrao(tela)
        W, H = tela.W, tela.H
        esc, x_eq, y_chao = self._geom(tela)
        k, m = self.p["k"], self.p["m"]
        lado = 36 + 14 * m ** (1 / 3)
        self._g = (esc, x_eq, y_chao, lado)
        parede = x_eq - 0.62 * esc
        bx = x_eq + self.x * esc  # centro do bloco

        tela.retangulo(0, y_chao, W, 6, _piso())
        tela.retangulo(parede - 16, y_chao - 120, 16, 120, COR["sup2"], _estrutura(), 1)
        tela.linha(x_eq, y_chao - lado - 26, x_eq, y_chao + 22, COR["fraco"], 1, (4, 4))
        tela.texto("x = 0", x_eq, y_chao + 26, COR["fraco"], 11, "center", "top", mono=True)
        A = self.p["A"]
        for s in (-1, 1):
            xa = x_eq + s * A * esc
            tela.linha(xa, y_chao + 2, xa, y_chao + 14, rgba(COR["fraco"], 0.6), 1)
        tela.mola(parede, y_chao - lado / 2, bx - lado / 2, y_chao - lado / 2,
                  espiras=14, largura=10 + k / 12, cor=COR["fraco"], larg=2)
        cor_bloco = COR["ambar"] if self.arrastando else COR["teal"]
        tela.retangulo(bx - lado / 2, y_chao - lado, lado, lado, rgba(cor_bloco, 0.25), cor_bloco, 2, raio=3)
        tela.texto(f"{fmt(m, 1)} kg", bx, y_chao - lado / 2, COR["texto"], 12, "center", "middle", mono=True)

        if self.p["forca"]:
            F = -k * self.x
            yF = y_chao - lado - 16
            tela.seta(bx, yF, bx + F * 4, yF, COR["vermelho"], 2.2, rotulo="F" if abs(F) > 2 else None)
            yv = y_chao - lado - 36
            tela.seta(bx, yv, bx + self.v * 60, yv, COR["azul"], 2.2, rotulo="v" if abs(self.v) > 0.15 else None)

        if self.p["energia"]:
            Ec = 0.5 * m * self.v ** 2
            Ep = 0.5 * k * self.x ** 2
            ref = max(self.E_ref, Ec + Ep, 1e-9)
            x0, larg = 140, W - 200
            y0 = H * 0.62
            for i, (nome, val, cor) in enumerate((("Cinética", Ec, COR["teal"]), ("Potencial", Ep, COR["ambar"]),
                                                  ("Mecânica", Ec + Ep, COR["texto"]))):
                y = y0 + i * 34
                tela.texto(nome, x0 - 12, y + 9, COR["texto"], 13, "right", "middle")
                tela.retangulo(x0, y, larg, 18, COR["superficie"], COR["linha"], 1)
                tela.retangulo(x0, y, larg * min(val / ref, 1.0), 18, cor)
                tela.texto(fmt(val, 3, "J"), x0 + larg + 8, y + 9, COR["fraco"], 12, "left", "middle", mono=True)

    def ponteiro(self, tipo, x, y):
        if not hasattr(self, "_g"):
            return
        esc, x_eq, y_chao, lado = self._g
        bx = x_eq + self.x * esc
        dentro = abs(x - bx) < lado / 2 + 8 and y_chao - lado - 8 < y < y_chao + 8
        if tipo == "baixo" and dentro:
            self.arrastando = True
            self.cursor = "grabbing"
            self._dx = x - bx
        elif tipo == "move":
            if self.arrastando:
                self.x = max(-0.55, min(0.55, (x - self._dx - x_eq) / esc))
                self.v = 0.0
            else:
                self.cursor = "grab" if dentro else "default"
        elif tipo == "cima" and self.arrastando:
            self.arrastando = False
            self.cursor = "grab"
            self.E_ref = max(self._energia(), 1e-9)

    def medidas(self):
        k, m = self.p["k"], self.p["m"]
        Ec = 0.5 * m * self.v ** 2
        Ep = 0.5 * k * self.x ** 2
        T = 2 * math.pi * math.sqrt(m / k)
        return [
            ("Posição x", fmt(self.x, 3, "m")),
            ("Velocidade v", fmt(self.v, 3, "m/s")),
            ("Aceleração a", fmt((-k * self.x - self.p["b"] * self.v) / m, 2, "m/s²")),
            ("Força da mola F = −kx", fmt(-k * self.x, 2, "N")),
            ("#MHS", ""),
            ("Período T = 2π√(m/k)", fmt(T, 3, "s")),
            ("Frequência f", fmt(1 / T, 3, "Hz")),
            ("#Energia", ""),
            ("Cinética", fmt(Ec, 3, "J")),
            ("Potencial elástica", fmt(Ep, 3, "J")),
            ("Mecânica", fmt(Ec + Ep, 3, "J")),
        ]

    def amostra(self):
        return (self.x, self.v)


# =====================================================================
class PlanoInclinado(Simulacao):
    id = "plano_inclinado"
    titulo = "Plano inclinado com atrito"
    area = AREA
    resumo = ("Um bloco sobre uma rampa. Decomponha o peso, compare com o atrito estático "
              "máximo e descubra o ângulo em que o bloco começa a deslizar.")
    grafico = {"series": [("v (m/s)", COR["teal"]), ("posição s (m)", COR["ambar"])], "janela": None}
    teoria = r"""
<p>O peso $P = m\,g$ se decompõe em uma componente <b>paralela</b> à rampa, que tende a fazer o
bloco descer, e uma <b>perpendicular</b>, equilibrada pela normal:</p>
$$P_x = P\,\mathrm{sen}\,\theta \qquad P_y = P\cos\theta = N$$
<h3>Atrito</h3>
<p>Parado, o atrito estático se ajusta até um valor máximo. Deslizando, vale o atrito cinético:</p>
$$f_{e,\,max} = \mu_e\,N \qquad f_c = \mu_c\,N$$
<p>O bloco começa a deslizar quando $P_x > \mu_e N$, isto é, quando:</p>
$$\mathrm{tg}\,\theta > \mu_e$$
<h3>Aceleração ao deslizar</h3>
$$a = g\,(\mathrm{sen}\,\theta - \mu_c\cos\theta)$$
<p class="nota">A massa se cancela na aceleração. Blocos leves e pesados descem juntos se os
coeficientes forem iguais.</p>
"""
    desafios = (
        "Com μe = 0,40, aumente o ângulo devagar. Em que ângulo o bloco começa a deslizar? Confira com tg θ = μe.",
        "Mude a massa e compare a aceleração. Ela depende de m?",
        "Com o bloco parado, o atrito vale μe·N? Compare 'Atrito atual' com 'Atrito estático máximo'.",
        "Zere os atritos. A aceleração vira g·sen θ?",
    )

    def parametros(self):
        return [
            Slider("ang", "Ângulo da rampa", 0, 60, 25, 1, "°"),
            Slider("m", "Massa do bloco", 0.5, 10, 2, 0.1, "kg"),
            Slider("mue", "Coef. de atrito estático μe", 0, 1, 0.4, 0.01, ""),
            Slider("muc", "Coef. de atrito cinético μc", 0, 1, 0.3, 0.01, ""),
            Caixa("comp", "Mostrar componentes do peso", True),
            Caixa("valores", "Mostrar valores das forças", True),
        ]

    G = 9.8
    LR = 6.0      # comprimento da rampa (m)
    LADO = 0.8    # lado do bloco (m)

    def reiniciar(self):
        self.s = 0.3
        self.v = 0.0
        self.movendo = False
        self._forcas()

    def _forcas(self):
        th = math.radians(self.p["ang"])
        m = self.p["m"]
        self.P = m * self.G
        self.Px = self.P * math.sin(th)
        self.N = self.P * math.cos(th)
        self.fe_max = self.p["mue"] * self.N
        if self.movendo:
            self.fat = self.p["muc"] * self.N
        elif self.Px > self.fe_max + 1e-12 and self.Px > self.p["muc"] * self.N:
            self.movendo = True
            self.fat = self.p["muc"] * self.N
        else:
            self.fat = self.Px
        self.a = (self.Px - self.fat) / m

    def passo(self, dt):
        if self.terminou:
            return
        self._forcas()
        if not self.movendo:
            return
        self.v += self.a * dt
        if self.v <= 0:
            self.v = 0.0
            self.movendo = False
            self._forcas()
            return
        self.s += self.v * dt
        fim = self.LR - self.LADO * 0.6
        if self.s >= fim:
            self.s = fim
            self.terminou = True

    def desenhar(self, tela):
        fundo_padrao(tela)
        W, H = tela.W, tela.H
        th = math.radians(self.p["ang"])
        c, s_ = math.cos(th), math.sin(th)
        Lpx = W * 0.8 / c
        if s_ > 1e-6:
            Lpx = min(Lpx, H * 0.62 / s_)
        esc = Lpx / self.LR
        Ax = (W - Lpx * c) / 2
        Cy = H * 0.86
        Ay = Cy - Lpx * s_
        Cx = Ax + Lpx * c
        estr = _estrutura()
        tela.polilinha([(Ax, Ay), (Ax, Cy), (Cx, Cy)], estr, 1.5, fechar=True,
                       preencher=conforme_tema(COR["superficie"], COR["sup2"]))
        tela.linha(Ax, Ay, Cx, Cy, COR["fraco"], 2)
        tela.linha(0, Cy, W, Cy, estr, 1)
        if th > 0.01:
            tela.arco(Cx, Cy, 50, math.pi, math.pi + th, COR["ambar"], 1.5)
            tela.texto(f"θ = {self.p['ang']:.0f}°", Cx - 62, Cy - 10, COR["ambar"], 13, "right", "bottom", mono=True)

        # bloco
        ux, uy = c, s_
        nx, ny = s_, -c                    # normal para fora da rampa (tela)
        lado = self.LADO * esc
        sx, sy = Ax + ux * self.s * esc, Ay + uy * self.s * esc
        gx, gy = sx + nx * lado / 2, sy + ny * lado / 2  # centro do bloco
        tela.salvar()
        tela.transladar(sx, sy)
        tela.rotacionar(th)
        cor = COR["teal"] if self.movendo else COR["azul"]
        tela.retangulo(-lado / 2, -lado, lado, lado, rgba(cor, 0.25), cor, 2, raio=2)
        tela.restaurar()

        # forças
        ef = min(110.0, H * 0.22) / self.P
        val = self.p["valores"]
        _seta(tela, gx, gy, gx, gy + self.P * ef, COR["vermelho"], 2.4,
              rotulo=f"P = {fmt(self.P, 1)} N" if val else "P")
        _seta(tela, gx, gy, gx + nx * self.N * ef, gy + ny * self.N * ef, COR["azul"], 2.4,
              rotulo=f"N = {fmt(self.N, 1)} N" if val else "N")
        if self.fat > 1e-6:
            bx, by = sx, sy
            _seta(tela, bx, by, bx - ux * self.fat * ef, by - uy * self.fat * ef, COR["ambar"], 2.4,
                  rotulo=f"Fat = {fmt(self.fat, 1)} N" if val else "Fat")
        if self.p["comp"]:
            px_, py_ = gx + ux * self.Px * ef, gy + uy * self.Px * ef
            tela.seta(gx, gy, px_, py_, rgba(COR["vermelho"], 0.75), 1.6, 7)
            tela.seta(gx, gy, gx - nx * self.N * ef, gy - ny * self.N * ef, rgba(COR["vermelho"], 0.75), 1.6, 7)
            tracejado = rgba(COR["vermelho"], conforme_tema(0.4, 0.55))
            tela.linha(px_, py_, gx, gy + self.P * ef, tracejado, 1, (4, 4))
            tela.linha(gx - nx * self.N * ef, gy - ny * self.N * ef, gx, gy + self.P * ef, tracejado, 1, (4, 4))
            _texto_halo(tela, "Px", px_ + 6, py_, COR["vermelho"], 12, "left", "middle")

        # estado
        if self.terminou:
            txt, cor = "Chegou à base da rampa", COR["teal"]
        elif self.movendo:
            txt, cor = "Deslizando (atrito cinético)", COR["teal"]
        else:
            txt, cor = "Em repouso (atrito estático segura o bloco)", COR["azul"]
        tela.texto(txt, 16, 24, cor, 14, negrito=True)

    def medidas(self):
        crit = math.degrees(math.atan(self.p["mue"]))
        return [
            ("Peso P = m·g", fmt(self.P, 2, "N")),
            ("Px = P·sen θ", fmt(self.Px, 2, "N")),
            ("Py = P·cos θ", fmt(self.N, 2, "N")),
            ("Normal N", fmt(self.N, 2, "N")),
            ("Atrito estático máximo μe·N", fmt(self.fe_max, 2, "N")),
            ("Atrito atual", fmt(self.fat, 2, "N")),
            ("Resultante", fmt(self.Px - self.fat, 2, "N")),
            ("#Movimento", ""),
            ("Aceleração", fmt(self.a, 2, "m/s²")),
            ("Velocidade", fmt(self.v, 2, "m/s")),
            ("Posição na rampa", fmt(self.s, 2, "m")),
            ("Ângulo crítico arctg μe", fmt(crit, 1, "°")),
        ]

    def amostra(self):
        return (self.v, self.s)


# =====================================================================
class Colisoes(Simulacao):
    id = "colisoes"
    titulo = "Colisões em uma dimensão"
    area = AREA
    resumo = ("Dois carrinhos colidem em um trilho sem atrito. A quantidade de movimento total "
              "se conserva sempre; a energia cinética, só nas colisões elásticas.")
    grafico = {"series": [("v1 (m/s)", COR["teal"]), ("v2 (m/s)", COR["ambar"]),
                          ("p total (kg·m/s)", COR["texto"])], "janela": None}
    teoria = r"""
<p>A <b>quantidade de movimento</b> (momento linear) de um corpo é:</p>
$$\vec p = m\,\vec v$$
<p>Em uma colisão, as forças entre os carrinhos são internas ao sistema. Por isso o momento
total se conserva:</p>
$$m_1 v_1 + m_2 v_2 = m_1 v_1' + m_2 v_2'$$
<h3>Coeficiente de restituição</h3>
$$e = \frac{\text{velocidade de afastamento}}{\text{velocidade de aproximação}} = \frac{v_2' - v_1'}{v_1 - v_2}$$
<p>Se $e = 1$, a colisão é <b>elástica</b> e a energia cinética se conserva. Se $e = 0$, é
<b>perfeitamente inelástica</b>: os carrinhos saem grudados e a perda de energia é a maior
possível. Entre os dois, a colisão é <b>parcialmente elástica</b>.</p>
"""
    desafios = (
        "Com massas iguais, $e = 1$ e o carrinho 2 parado, o que acontece? (Pense no bilhar.)",
        "Faça m1 muito maior que m2 em uma colisão elástica. Com que velocidade sai o carrinho leve?",
        "Com $e = 0$, quanta energia cinética é perdida? Para onde ela vai?",
        "Em todas as situações, observe a linha 'p total' no gráfico. Ela muda na colisão?",
    )

    def parametros(self):
        return [
            Slider("m1", "Massa do carrinho 1", 0.5, 10, 2, 0.5, "kg"),
            Slider("v1", "Velocidade inicial 1", -10, 10, 6, 0.5, "m/s"),
            Slider("m2", "Massa do carrinho 2", 0.5, 10, 2, 0.5, "kg"),
            Slider("v2", "Velocidade inicial 2", -10, 10, 0, 0.5, "m/s"),
            Slider("e", "Coef. de restituição e", 0, 1, 1, 0.05, ""),
            Caixa("barras", "Mostrar barras de momento e energia", True),
        ]

    LIM = 10.0

    def _larg(self, m):
        return 1.3 * m ** (1 / 3)

    def reiniciar(self):
        self.x1, self.x2 = -5.0, 3.0
        self.v1, self.v2 = self.p["v1"], self.p["v2"]
        self.colidiu = False
        m1, m2 = self.p["m1"], self.p["m2"]
        self.Ec0 = 0.5 * m1 * self.v1 ** 2 + 0.5 * m2 * self.v2 ** 2
        self.p0 = m1 * self.v1 + m2 * self.v2

    def passo(self, dt):
        m1, m2, e = self.p["m1"], self.p["m2"], self.p["e"]
        self.x1 += self.v1 * dt
        self.x2 += self.v2 * dt
        dist = (self._larg(m1) + self._larg(m2)) / 2
        if self.x2 - self.x1 <= dist and self.v1 > self.v2:
            u1, u2 = self.v1, self.v2
            pt = m1 * u1 + m2 * u2
            self.v1 = (pt - m2 * e * (u1 - u2)) / (m1 + m2)
            self.v2 = (pt + m1 * e * (u1 - u2)) / (m1 + m2)
            meio = (self.x1 + self.x2) / 2
            self.x1, self.x2 = meio - dist / 2, meio + dist / 2
            self.colidiu = True
        fora = lambda x: abs(x) > self.LIM + 1.5
        if (fora(self.x1) and fora(self.x2)) or self.t > 15:
            self.terminou = True

    def desenhar(self, tela):
        fundo_padrao(tela)
        W, H = tela.W, tela.H
        esc = (W - 40) / (2 * self.LIM)
        m = Mapa(esc, W / 2, H * 0.4)
        y = m.oy
        tela.retangulo(m.x(-self.LIM), y, 2 * self.LIM * esc, 6, _piso())
        estr = _estrutura()
        for xm in range(-10, 11, 2):
            tela.linha(m.x(xm), y + 6, m.x(xm), y + 12, estr, 1)
            tela.texto(str(xm), m.x(xm), y + 14, COR["fraco"], 10, "center", "top", mono=True)
        for xc, v, mass, cor, nome in ((self.x1, self.v1, self.p["m1"], COR["teal"], "1"),
                                       (self.x2, self.v2, self.p["m2"], COR["ambar"], "2")):
            w = self._larg(mass) * esc
            h = 22 + 10 * mass ** (1 / 3)
            X = m.x(xc)
            tela.retangulo(X - w / 2, y - h, w, h, rgba(cor, 0.25), cor, 2, raio=3)
            tela.circulo(X - w * 0.28, y - 1, 4, COR["fraco"])
            tela.circulo(X + w * 0.28, y - 1, 4, COR["fraco"])
            tela.texto(f"{fmt(mass, 1)} kg", X, y - h / 2, COR["texto"], 11, "center", "middle", mono=True)
            if abs(v) > 0.05:
                tela.seta(X, y - h - 14, X + v * 9, y - h - 14, cor, 2.2)
            tela.texto(f"v{nome} = {fmt(v, 2)} m/s", X, y - h - 26, cor, 12, "center", "bottom", mono=True)

        if self.p["barras"]:
            m1, m2 = self.p["m1"], self.p["m2"]
            p1, p2 = m1 * self.v1, m2 * self.v2
            E1, E2 = 0.5 * m1 * self.v1 ** 2, 0.5 * m2 * self.v2 ** 2
            topo = H * 0.56
            cx = W * 0.27
            escp = (W * 0.2) / max(abs(p1), abs(p2), abs(self.p0), 1e-6, abs(m1 * self.p["v1"]),
                                   abs(m2 * self.p["v2"]))
            tela.texto("Quantidade de movimento p (kg·m/s)", cx, topo, COR["fraco"], 12, "center", "top")
            tela.linha(cx, topo + 20, cx, topo + 120, _estrutura(), 1)
            for i, (rot, val, cor) in enumerate((("p1", p1, COR["teal"]), ("p2", p2, COR["ambar"]),
                                                 ("total", p1 + p2, COR["texto"]))):
                yy = topo + 26 + i * 32
                x0, x1 = sorted((cx, cx + val * escp))
                tela.retangulo(x0, yy, x1 - x0, 20, cor)
                tela.texto(f"{rot}: {fmt(val, 1)}", max(cx, cx + val * escp) + 6, yy + 10, COR["texto"], 11,
                           "left", "middle", mono=True)
            cx2 = W * 0.56
            escE = (W * 0.24) / max(self.Ec0, E1 + E2, 1e-6)
            tela.texto("Energia cinética (J)", cx2 + W * 0.12, topo, COR["fraco"], 12, "center", "top")
            for i, (rot, val, cor) in enumerate((("Ec1", E1, COR["teal"]), ("Ec2", E2, COR["ambar"]),
                                                 ("total", E1 + E2, COR["texto"]),
                                                 ("inicial", self.Ec0, COR["fraco"]))):
                yy = topo + 26 + i * 26
                tela.retangulo(cx2, yy, val * escE, 18, cor)
                tela.texto(f"{rot}: {fmt(val, 1)}", cx2 + val * escE + 6, yy + 9, COR["texto"], 11,
                           "left", "middle", mono=True)

    def medidas(self):
        m1, m2 = self.p["m1"], self.p["m2"]
        Ec = 0.5 * m1 * self.v1 ** 2 + 0.5 * m2 * self.v2 ** 2
        e = self.p["e"]
        tipo = "elástica" if e >= 0.999 else ("perfeitamente inelástica" if e <= 0.001 else "parcialmente elástica")
        perdida = (self.Ec0 - Ec) / self.Ec0 * 100 if self.Ec0 > 1e-9 else 0.0
        return [
            ("Tipo de colisão", tipo),
            ("Já colidiram?", "sim" if self.colidiu else "ainda não"),
            ("#Momento (kg·m/s)", ""),
            ("p1 = m1·v1", fmt(m1 * self.v1, 2)),
            ("p2 = m2·v2", fmt(m2 * self.v2, 2)),
            ("p total", fmt(m1 * self.v1 + m2 * self.v2, 2)),
            ("#Energia cinética", ""),
            ("Inicial", fmt(self.Ec0, 2, "J")),
            ("Atual", fmt(Ec, 2, "J")),
            ("Dissipada", fmt(perdida, 1, "%")),
        ]

    def amostra(self):
        return (self.v1, self.v2, self.p["m1"] * self.v1 + self.p["m2"] * self.v2)


SIMS = [Lancamento, Pendulo, MassaMola, PlanoInclinado, Colisoes]
