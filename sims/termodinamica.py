"""Termodinâmica: gás ideal com partículas, transformações gasosas (1ª lei) e condução de calor."""
import math
import random

from nucleo.grafico import casas_para, passo_bonito
from nucleo.sim import Caixa, Escolha, Simulacao, Slider, fundo_padrao
from nucleo.tela import COR, conforme_tema, fmt, misturar, rgba

AREA = "Termodinâmica"
R_GAS = 8.314  # J/(mol·K)


def cor_temperatura(f):
    """f = 0 (frio, azul) … 1 (quente, vermelho).

    O meio da escala é quase branco no tema escuro; no claro ele sumiria no fundo branco,
    então vira um cinza médio (contraste ≈ 3:1 com o branco)."""
    f = min(1.0, max(0.0, f))
    meio = conforme_tema("#E7E9EC", "#878E9A")
    if f < 0.5:
        return misturar("#3B6FD8", meio, f * 2)
    return misturar(meio, "#E0533F", (f - 0.5) * 2)


# =====================================================================
class GasIdeal(Simulacao):
    id = "gas_ideal"
    titulo = "Gás ideal: partículas, pressão e temperatura"
    area = AREA
    resumo = ("Partículas em movimento caótico dentro de uma caixa com pistão. A pressão nasce dos "
              "choques com as paredes; a temperatura mede a agitação das partículas.")
    grafico = {"series": [("P medida", COR["teal"]), ("P prevista = NkT/V", COR["ambar"])], "janela": 15}
    teoria = r"""
<p>No modelo do <b>gás ideal</b>, as partículas são pequenas, se movem ao acaso e só interagem nos
choques. A <b>pressão</b> é o efeito médio dos choques com as paredes; a <b>temperatura</b> mede a
energia cinética média das partículas:</p>
$$\overline{E_c} \propto T$$
<h3>Equação de Clapeyron</h3>
$$P\,V = n\,R\,T \qquad\text{ou}\qquad P\,V = N\,k\,T$$
<p>com $N$ partículas e $k$ a constante de Boltzmann. Desta equação saem as leis de Boyle
($PV$ = constante a $T$ fixa), Charles e Gay-Lussac.</p>
<h3>Distribuição de velocidades</h3>
<p>As partículas não têm todas a mesma velocidade. O histograma segue a distribuição de
Maxwell-Boltzmann (curva), que se alarga quando o gás esquenta.</p>
<p class="nota">A simulação é em 2D e usa unidades arbitrárias (u.a.): o "volume" é a área da caixa e a
pressão é força por comprimento de parede. As relações entre P, V, N e T são as mesmas.</p>
<p class="nota">A pressão medida fica alguns por cento acima da prevista porque as partículas têm tamanho
e ocupam parte do volume, como em um gás real (correção de van der Waals). Desligue as colisões entre
partículas e veja a razão se aproximar de 1.</p>
"""
    desafios = (
        "Mantenha T fixa e reduza o volume pela metade. A pressão dobra? (Lei de Boyle.)",
        "Dobre a temperatura com volume fixo. O que acontece com a pressão? E com o histograma?",
        "Dobre o número de partículas. A pressão dobra?",
        "Desligue 'paredes a temperatura constante' e comprima o gás. A temperatura muda? Por quê?",
        "Desligue as colisões entre partículas e comece de novo. O histograma continua parecido com a curva?",
    )

    def parametros(self):
        return [
            Slider("N", "Número de partículas N", 10, 150, 60, 1, ""),
            Slider("T", "Temperatura das paredes", 100, 1000, 300, 10, "K", reinicia=False),
            Slider("V", "Volume (largura da caixa)", 0.5, 1.5, 1.0, 0.05, "u.a.", reinicia=False),
            Caixa("termo", "Paredes a temperatura constante", True),
            Caixa("colisoes", "Colisões entre partículas", True),
            Caixa("histo", "Mostrar histograma de velocidades", True),
        ]

    RP = 0.014        # raio das partículas
    LY = 1.0          # altura da caixa
    KT300 = 1.0       # kT a 300 K (unidades da simulação, massa = 1)

    def kT_alvo(self):
        return self.KT300 * self.p["T"] / 300.0

    def reiniciar(self):
        rnd = random.Random(7)
        N = int(self.p["N"])
        self.Lx = self.p["V"]
        kT = self.kT_alvo()
        self.ps = []
        for _ in range(N):
            x = rnd.uniform(self.RP, self.Lx - self.RP)
            y = rnd.uniform(self.RP, self.LY - self.RP)
            v = math.sqrt(2 * kT) * math.sqrt(-math.log(1 - rnd.random()))  # Maxwell 2D
            a = rnd.uniform(0, 2 * math.pi)
            self.ps.append([x, y, v * math.cos(a), v * math.sin(a)])
        self.vp = 0.0
        self.P_med = self.P_prev()

    def kT_medido(self):
        if not self.ps:
            return 0.0
        return sum(p[2] * p[2] + p[3] * p[3] for p in self.ps) / (2 * len(self.ps))

    def P_prev(self):
        return len(self.ps) * self.kT_medido() / (self.Lx * self.LY)

    def passo(self, dt):
        if dt <= 0:
            return
        n = max(1, int(math.ceil(dt / 0.006)))
        h = dt / n
        impulso = 0.0
        R = self.RP
        for _ in range(n):
            # pistão anda até o volume pedido
            alvo = self.p["V"]
            self.vp = max(-0.3, min(0.3, (alvo - self.Lx) / h))
            if abs(alvo - self.Lx) < 1e-4:
                self.vp = 0.0
            self.Lx += self.vp * h
            Lx, Ly = self.Lx, self.LY
            for p in self.ps:
                p[0] += p[2] * h
                p[1] += p[3] * h
                if p[0] < R:
                    p[0] = R
                    if p[2] < 0:
                        impulso += -2 * p[2]
                        p[2] = -p[2]
                elif p[0] > Lx - R:
                    p[0] = Lx - R
                    if p[2] > self.vp:
                        impulso += 2 * (p[2] - self.vp)
                        p[2] = 2 * self.vp - p[2]
                if p[1] < R:
                    p[1] = R
                    if p[3] < 0:
                        impulso += -2 * p[3]
                        p[3] = -p[3]
                elif p[1] > Ly - R:
                    p[1] = Ly - R
                    if p[3] > 0:
                        impulso += 2 * p[3]
                        p[3] = -p[3]
            if self.p["colisoes"]:
                self._colisoes()
        # termostato
        if self.p["termo"]:
            kT = self.kT_medido()
            if kT > 0:
                fator = math.sqrt(1 + (self.kT_alvo() / kT - 1) * min(1.0, dt / 0.3))
                for p in self.ps:
                    p[2] *= fator
                    p[3] *= fator
        P_inst = impulso / (dt * 2 * (self.Lx + self.LY))
        self.P_med += (P_inst - self.P_med) * min(1.0, dt / 2.0)

    def _colisoes(self):
        cel = 2.2 * self.RP
        grade = {}
        for i, p in enumerate(self.ps):
            grade.setdefault((int(p[0] / cel), int(p[1] / cel)), []).append(i)
        d2min = (2 * self.RP) ** 2
        ps = self.ps
        for (cx, cy), lista in grade.items():
            for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (1, -1)):
                outra = grade.get((cx + dx, cy + dy))
                if not outra:
                    continue
                for i in lista:
                    a = ps[i]
                    for j in outra:
                        if dx == 0 and dy == 0 and j <= i:
                            continue
                        b = ps[j]
                        rx, ry = b[0] - a[0], b[1] - a[1]
                        d2 = rx * rx + ry * ry
                        if d2 >= d2min or d2 == 0:
                            continue
                        vx, vy = b[2] - a[2], b[3] - a[3]
                        aprox = vx * rx + vy * ry
                        if aprox >= 0:
                            continue
                        f = aprox / d2
                        a[2] += f * rx
                        a[3] += f * ry
                        b[2] -= f * rx
                        b[3] -= f * ry

    def desenhar(self, tela):
        fundo_padrao(tela)
        W, H = tela.W, tela.H
        histo = self.p["histo"]
        area_w = W * (0.6 if histo else 0.9)
        esc = min((area_w - 40) / 1.5, (H - 70) / self.LY)
        x0, y0 = 24, (H - self.LY * esc) / 2 + 10
        # caixa
        tela.retangulo(x0, y0, self.Lx * esc, self.LY * esc, rgba(COR["superficie"], 0.6))
        cor_par = COR["ambar"] if self.p["termo"] else COR["fraco"]
        tela.polilinha([(x0 + self.Lx * esc, y0), (x0, y0), (x0, y0 + self.LY * esc),
                        (x0 + self.Lx * esc, y0 + self.LY * esc)], cor_par, 3)
        xp = x0 + self.Lx * esc
        tela.retangulo(xp, y0 - 6, 10, self.LY * esc + 12, COR["sup2"], COR["texto"], 1.5)
        tela.linha(xp + 10, y0 + self.LY * esc / 2, min(W, xp + 60), y0 + self.LY * esc / 2, COR["texto"], 4)
        tela.texto("pistão", xp + 14, y0 - 10, COR["fraco"], 11, "left", "bottom", mono=True)
        # partículas, agrupadas por faixa de velocidade (menos chamadas ao canvas)
        kT = max(self.kT_alvo(), 1e-9)
        vref = math.sqrt(2 * kT)
        faixas = [[] for _ in range(6)]
        for p in self.ps:
            v = math.hypot(p[2], p[3])
            faixas[min(5, int(v / vref * 2.2))].append(p)
        c = tela.ctx
        r = max(2.5, self.RP * esc)
        for k, grupo in enumerate(faixas):
            if not grupo:
                continue
            c.beginPath()
            for p in grupo:
                X, Y = x0 + p[0] * esc, y0 + (self.LY - p[1]) * esc
                c.moveTo(X + r, Y)
                c.arc(X, Y, r, 0, 2 * math.pi)
            c.fillStyle = cor_temperatura(k / 5)
            c.fill()
        tela.texto("cor = velocidade (azul lenta · vermelha rápida)", x0, H - 14, COR["fraco"], 11, mono=True)
        if histo:
            self._histograma(tela, area_w + 10, y0, W - area_w - 30, self.LY * esc)

    def _histograma(self, tela, x, y, w, h):
        if w < 80:
            return
        kT_vis = max(self.kT_medido(), 1e-9)
        vmax = 4.5  # faixa fixa: o histograma se alarga visivelmente quando T sobe
        nb = 14
        dv = vmax / nb
        cont = [0] * nb
        for p in self.ps:
            k = int(math.hypot(p[2], p[3]) / dv)
            if k < nb:
                cont[k] += 1
        N = max(len(self.ps), 1)
        # curva de Maxwell-Boltzmann 2D: f(v) = (v/kT) exp(-v²/2kT)
        curva = [(v, N * dv * v / kT_vis * math.exp(-v * v / (2 * kT_vis)))
                 for v in (vmax * i / 80 for i in range(81))]
        ymax = max(max(cont), max(cy for _, cy in curva), 1) * 1.15
        tela.retangulo(x, y, w, h, COR["superficie"], COR["linha"], 1)
        tela.texto("Velocidades das partículas", x + w / 2, y - 8, COR["texto"], 12, "center", "bottom")
        bw = w / nb
        for k, n in enumerate(cont):
            bh = n / ymax * (h - 20)
            tela.retangulo(x + k * bw + 1, y + h - bh, bw - 2, bh, rgba(COR["teal"], 0.55))
        tela.polilinha([(x + v / vmax * w, y + h - cy / ymax * (h - 20)) for v, cy in curva], COR["ambar"], 2)
        tela.texto("v →", x + w - 4, y + h + 14, COR["fraco"], 11, "right", "middle", mono=True)
        tela.texto("Maxwell-Boltzmann", x + w - 6, y + 14, COR["ambar"], 11, "right", "middle", mono=True)

    def medidas(self):
        kT = self.kT_medido()
        T = kT / self.KT300 * 300
        V = self.Lx * self.LY
        N = len(self.ps)
        Pp = self.P_prev()
        return [
            ("Partículas N", str(N)),
            ("Temperatura medida", fmt(T, 0, "K")),
            ("Volume V", fmt(V, 3, "u.a.")),
            ("#Pressão", ""),
            ("Medida (choques nas paredes)", fmt(self.P_med, 1, "u.a.")),
            ("Prevista P = NkT/V", fmt(Pp, 1, "u.a.")),
            ("Razão medida / prevista", fmt(self.P_med / Pp if Pp else 0, 3)),
            ("#Agitação", ""),
            ("Velocidade quadrática média", fmt(math.sqrt(2 * kT), 2, "u.a.")),
        ]

    def amostra(self):
        return (self.P_med, self.P_prev())


# =====================================================================
class Transformacoes(Simulacao):
    id = "transformacoes"
    titulo = "Transformações gasosas e 1ª lei"
    area = AREA
    resumo = ("Um mol de gás ideal sofre uma transformação isotérmica, isobárica, isocórica ou "
              "adiabática. Acompanhe o diagrama P×V, o trabalho, o calor e a energia interna.")
    teoria = r"""
<p>A <b>1ª lei da termodinâmica</b> é a conservação da energia aplicada a um gás:</p>
$$Q = \tau + \Delta U$$
<p>O calor $Q$ recebido vira trabalho $\tau$ realizado pelo gás e/ou aumento da energia interna $\Delta U$.
Para um gás ideal monoatômico:</p>
$$\Delta U = \tfrac{3}{2}\,n\,R\,\Delta T$$
<p>O <b>trabalho</b> é a área sob a curva no diagrama P×V (positivo na expansão).</p>
<h3>As quatro transformações</h3>
<p><b>Isotérmica</b> ($T$ constante): $PV$ = constante, $\Delta U = 0$, $Q = \tau = nRT\ln(V_f/V_i)$.<br>
<b>Isobárica</b> ($P$ constante): $\tau = P\,\Delta V$, $Q = \tfrac{5}{2}nR\Delta T$.<br>
<b>Isocórica</b> ($V$ constante): $\tau = 0$, $Q = \Delta U$.<br>
<b>Adiabática</b> ($Q = 0$): $PV^{\gamma}$ = constante com $\gamma = 5/3$, $\tau = -\Delta U$.</p>
<p class="nota">Estado inicial: n = 1 mol, P = 100 kPa, T = 300 K (V ≈ 24,9 L). Unidades: kPa·L = J.</p>
"""
    desafios = (
        "Na isotérmica, compare Q e τ. Para onde vai o calor recebido?",
        "Expanda o gás de forma isotérmica e depois adiabática até o mesmo volume. Em qual a pressão final é menor? Por quê?",
        "Na adiabática, o gás esfria ao expandir. De onde vem a energia para o trabalho?",
        "Na isocórica o gás recebe calor, mas não realiza trabalho. Onde fica a energia?",
        "Compare o trabalho de uma isobárica e de uma isotérmica com o mesmo V final. Qual tem área maior?",
    )

    def parametros(self):
        return [
            Escolha("proc", "Transformação", [("isot", "Isotérmica (T constante)"), ("isob", "Isobárica (P constante)"),
                                              ("isoc", "Isocórica (V constante)"), ("adia", "Adiabática (Q = 0)")]),
            Slider("Vf", "Volume final (isotérmica, isobárica, adiabática)", 10, 50, 40, 1, "L"),
            Slider("Tf", "Temperatura final (isocórica)", 100, 600, 500, 10, "K"),
            Caixa("isotermas", "Mostrar isotermas no diagrama", True),
        ]

    N_MOL = 1.0
    P0 = 100.0     # kPa
    T0 = 300.0     # K
    GAMA = 5 / 3
    DURACAO = 4.0  # s

    def V0(self):
        return self.N_MOL * R_GAS * self.T0 / self.P0   # kPa·L = J → L

    def estado(self, s):
        """(P kPa, V L, T K, trabalho J, calor J, ΔU J) na fração s do processo."""
        nR = self.N_MOL * R_GAS
        V0, P0, T0 = self.V0(), self.P0, self.T0
        proc = self.p["proc"]
        if proc == "isoc":
            V = V0
            T = T0 + s * (self.p["Tf"] - T0)
            P = nR * T / V
            W = 0.0
        else:
            V = V0 + s * (self.p["Vf"] - V0)
            if proc == "isot":
                T = T0
                P = nR * T / V
                W = nR * T0 * math.log(V / V0)
            elif proc == "isob":
                P = P0
                T = P * V / nR
                W = P0 * (V - V0)
            else:
                P = P0 * (V0 / V) ** self.GAMA
                T = P * V / nR
                W = (P0 * V0 - P * V) / (self.GAMA - 1)
        dU = 1.5 * nR * (T - T0)
        return P, V, T, W, W + dU, dU

    def reiniciar(self):
        self.s = 0.0
        rnd = random.Random(3)
        self.bolinhas = [[rnd.random(), rnd.random(), rnd.uniform(-1, 1), rnd.uniform(-1, 1)] for _ in range(36)]
        self.caminho = [self.estado(k / 100) for k in range(101)]

    def passo(self, dt):
        self.s = min(1.0, self.s + dt / self.DURACAO)
        P, V, T, *_ = self.estado(self.s)
        vel = 0.6 * math.sqrt(T / 300)
        for b in self.bolinhas:
            b[0] += b[2] * vel * dt
            b[1] += b[3] * vel * dt
            for k in (0, 1):
                if b[k] < 0:
                    b[k], b[k + 2] = -b[k], abs(b[k + 2])
                elif b[k] > 1:
                    b[k], b[k + 2] = 2 - b[k], -abs(b[k + 2])
        if self.s >= 1.0:
            self.terminou = True

    def desenhar(self, tela):
        fundo_padrao(tela)
        W, H = tela.W, tela.H
        P, V, T, Wt, Q, dU = self.estado(self.s)
        _, _, _, Wa, Qa, _ = self.estado(max(0.0, self.s - 0.02))
        dQ, dW = Q - Qa, Wt - Wa

        # ---- cilindro (esquerda)
        cw = min(W * 0.26, 220)
        cx0 = W * 0.04 + 10
        base_y = H - 60
        alt_max = H - 140
        alt = alt_max * V / 55.0
        topo = base_y - alt
        adiab = self.p["proc"] == "adia"
        if adiab:
            tela.retangulo(cx0 - 10, 40, cw + 20, base_y - 30, rgba(COR["fraco"], 0.15))
            tela.texto("isolado termicamente", cx0 + cw / 2, 34, COR["fraco"], 11, "center", "bottom", mono=True)
        cor_gas = cor_temperatura((T - 100) / 500)
        tela.retangulo(cx0, topo, cw, alt, rgba(cor_gas, 0.18))
        tela.polilinha([(cx0, 50), (cx0, base_y), (cx0 + cw, base_y), (cx0 + cw, 50)], COR["texto"], 2.5)
        tela.retangulo(cx0 + 2, topo - 12, cw - 4, 12, COR["sup2"], COR["texto"], 1.5)
        tela.linha(cx0 + cw / 2, topo - 12, cx0 + cw / 2, topo - 40, COR["texto"], 4)
        c = tela.ctx
        c.beginPath()
        for b in self.bolinhas:
            X, Y = cx0 + 6 + b[0] * (cw - 12), topo + 6 + b[1] * max(alt - 12, 1)
            c.moveTo(X + 3.5, Y)
            c.arc(X, Y, 3.5, 0, 2 * math.pi)
        c.fillStyle = cor_gas
        c.fill()
        if abs(dQ) > 1e-6 and not self.terminou:
            corq = COR["vermelho"] if dQ > 0 else COR["azul"]
            for k in range(3):
                xa = cx0 + cw * (0.25 + 0.25 * k)
                if dQ > 0:
                    tela.seta(xa, base_y + 40, xa, base_y + 8, corq, 3)
                else:
                    tela.seta(xa, base_y + 8, xa, base_y + 40, corq, 3)
            tela.texto("Q > 0 (recebe calor)" if dQ > 0 else "Q < 0 (cede calor)", cx0 + cw / 2, base_y + 48,
                       corq, 11, "center", "top", mono=True)
        if abs(dW) > 1e-6 and not self.terminou:
            corw = COR["ambar"]
            xw = cx0 + cw + 18
            if dW > 0:
                tela.seta(xw, topo + 10, xw, topo - 30, corw, 3)
            else:
                tela.seta(xw, topo - 30, xw, topo + 10, corw, 3)
            tela.texto("τ > 0" if dW > 0 else "τ < 0", xw + 8, topo - 10, corw, 12, "left", "middle", mono=True)
        tela.texto(f"T = {fmt(T, 0)} K", cx0 + cw / 2, topo + 18, COR["texto"], 13, "center", "middle",
                   mono=True, negrito=True, fundo=rgba(COR["fundo"], 0.6))

        # ---- diagrama P×V (direita)
        gx0 = cx0 + cw + 125
        gx1 = W - 20
        gy0, gy1 = 30, H - 50
        if gx1 - gx0 < 120:
            return
        Pmax = max(max(e[0] for e in self.caminho), 150.0) * 1.15
        Vmax = 55.0
        X = lambda v: gx0 + v / Vmax * (gx1 - gx0)
        Y = lambda p: gy1 - p / Pmax * (gy1 - gy0)
        tela.retangulo(gx0, gy0, gx1 - gx0, gy1 - gy0, rgba(COR["superficie"], 0.7), COR["linha"], 1)
        pp = passo_bonito(Pmax, 5)
        v = 0.0
        while v <= Pmax:
            tela.linha(gx0, Y(v), gx1, Y(v), COR["linha"], 1)
            tela.texto(fmt(v, casas_para(pp)), gx0 - 6, Y(v), COR["fraco"], 11, "right", "middle", mono=True)
            v += pp
        for v in range(0, 56, 10):
            tela.linha(X(v), gy0, X(v), gy1, COR["linha"], 1)
            tela.texto(str(v), X(v), gy1 + 6, COR["fraco"], 11, "center", "top", mono=True)
        tela.texto("V (L)", gx1, gy1 + 22, COR["fraco"], 11, "right", "top", mono=True)
        tela.texto("P (kPa)", gx0 + 4, gy0 + 4, COR["fraco"], 11, "left", "top", mono=True)
        nR = self.N_MOL * R_GAS
        if self.p["isotermas"]:
            for Tiso in (150, 300, 450, 600):
                pts = [(X(vv), Y(nR * Tiso / vv)) for vv in (5 + k * 0.5 for k in range(101))
                       if nR * Tiso / vv <= Pmax]
                tela.polilinha(pts, rgba(cor_temperatura((Tiso - 100) / 500), conforme_tema(0.35, 0.7)), 1.2)
                if pts:
                    # no claro a isoterma (mais forte) cortaria os dígitos: o rótulo ganha um fundo
                    tela.texto(f"{Tiso} K", pts[-1][0] - 2, pts[-1][1] - 6,
                               conforme_tema(rgba(COR["fraco"], 0.9), COR["fraco"]), 10,
                               "right", "bottom", mono=True,
                               fundo=conforme_tema(None, rgba(COR["superficie"], 0.85)))
        # área = trabalho
        k = int(self.s * 100)
        trecho = [(X(e[1]), Y(e[0])) for e in self.caminho[:k + 1]] + [(X(V), Y(P))]
        if len(trecho) > 1 and abs(V - self.V0()) > 1e-6:
            area = trecho + [(X(V), Y(0)), (X(self.V0()), Y(0))]
            tela.polilinha(area, None, 1, fechar=True,
                           preencher=rgba(COR["ambar"] if V > self.V0() else COR["vermelho"], 0.22))
        tela.polilinha([(X(e[1]), Y(e[0])) for e in self.caminho], rgba(COR["texto"], conforme_tema(0.25, 0.45)), 1.5)
        tela.polilinha(trecho, COR["teal"], 3)
        tela.circulo(X(self.V0()), Y(self.P0), 5, COR["texto"])
        tela.texto("inicial", X(self.V0()) + 8, Y(self.P0) - 8, COR["texto"], 11, "left", "bottom", mono=True)
        tela.circulo(X(V), Y(P), 6, COR["teal"], COR["texto"], 1.5)
        if abs(V - self.V0()) > 1e-6:
            tela.texto(f"área = τ = {fmt(Wt, 0)} J", (X(V) + X(self.V0())) / 2, Y(P / 3), COR["ambar"], 12,
                       "center", "middle", mono=True, fundo=rgba(COR["fundo"], conforme_tema(0.6, 0.85)))

    def medidas(self):
        P, V, T, W, Q, dU = self.estado(self.s)
        return [
            ("#Estado atual", ""),
            ("Pressão P", fmt(P, 1, "kPa")),
            ("Volume V", fmt(V, 2, "L")),
            ("Temperatura T", fmt(T, 1, "K")),
            ("#Desde o estado inicial", ""),
            ("Trabalho do gás τ", fmt(W, 0, "J")),
            ("Calor recebido Q", fmt(Q, 0, "J")),
            ("Variação de energia interna ΔU", fmt(dU, 0, "J")),
            ("Conferência: Q − τ", fmt(Q - W, 0, "J")),
        ]


# =====================================================================
MATERIAIS_TERM = {
    "cobre": ("Cobre", 1.11e-4, 385),
    "aluminio": ("Alumínio", 9.7e-5, 205),
    "ferro": ("Ferro", 2.3e-5, 80),
    "inox": ("Aço inox", 4.2e-6, 16),
    "vidro": ("Vidro", 3.4e-7, 0.8),
    "madeira": ("Madeira", 1.5e-7, 0.15),
}


class Conducao(Simulacao):
    id = "conducao"
    titulo = "Condução de calor em uma barra"
    area = AREA
    resumo = ("Uma ponta da barra é aquecida e a outra fica em contato com um corpo frio. Veja o calor "
              "se espalhar e compare materiais bons e maus condutores.")
    grafico = {"series": [("T1 (°C)", COR["vermelho"]), ("T2 (°C)", COR["ambar"]), ("T3 (°C)", COR["teal"])],
               "janela": None}
    teoria = r"""
<p>O calor flui espontaneamente do corpo mais quente para o mais frio. Na <b>condução</b>, a energia
passa de partícula para partícula, sem transporte de matéria.</p>
<h3>Lei de Fourier</h3>
<p>Em regime permanente, o fluxo de calor (potência) através de uma barra de comprimento $L$ e seção $A$:</p>
$$\Phi = \frac{k\,A\,(T_q - T_f)}{L}$$
<p>$k$ é a <b>condutividade térmica</b>: cobre ≈ 385 W/(m·K), vidro ≈ 0,8 W/(m·K).</p>
<h3>Regime transitório</h3>
<p>Antes de estabilizar, a temperatura de cada ponto muda com o tempo. A rapidez depende da
<b>difusividade</b> $\alpha = k/(\rho c)$. O tempo característico é da ordem de $L^2/\alpha$.</p>
<p class="nota">Com as duas pontas em temperaturas fixas, o perfil final é uma reta. Com a ponta direita
isolada, a barra toda acaba na temperatura da fonte quente.</p>
"""
    desafios = (
        "Compare cobre e vidro: quanto tempo cada um leva para chegar perto do regime permanente? (Veja o relógio.)",
        "No regime permanente, o perfil de temperatura vira uma reta? Por quê?",
        "Isole a ponta direita. Qual é a temperatura final da barra inteira?",
        "Por que panelas têm cabo de madeira ou plástico?",
    )

    def parametros(self):
        return [
            Escolha("mat", "Material da barra", [(k, v[0]) for k, v in MATERIAIS_TERM.items()]),
            Slider("Tq", "Temperatura da fonte quente", 40, 200, 100, 5, "°C", reinicia=False),
            Slider("Tf", "Temperatura da fonte fria", 0, 40, 0, 1, "°C", reinicia=False),
            Escolha("dir", "Ponta direita", [("fria", "Em contato com a fonte fria"), ("isolada", "Isolada")],
                    reinicia=False),
            Caixa("perfil", "Mostrar perfil de temperatura", True),
        ]

    L = 0.5          # m
    N = 41
    A = 4e-4         # m² (2 cm × 2 cm)
    T_INI = 20.0

    def reiniciar(self):
        nome, alfa, k = MATERIAIS_TERM[self.p["mat"]]
        self.alfa, self.k = alfa, k
        self.dx = self.L / (self.N - 1)
        self.Ts = [self.T_INI] * self.N
        self.Ts[0] = self.p["Tq"]
        tau = self.L ** 2 / alfa
        self.escala_tempo = tau / 60.0
        if tau / 60 * 40 < 3 * 3600:
            self.unidade_tempo = ("min", 1 / 60)
        elif tau / 60 * 40 < 4 * 86400:
            self.unidade_tempo = ("h", 1 / 3600)
        else:
            self.unidade_tempo = ("dias", 1 / 86400)
        self.acum = 0.0
        self.termos = [int(self.N * f) for f in (0.25, 0.5, 0.75)]

    def passo(self, dt):
        h = 0.4 * self.dx ** 2 / self.alfa
        self.acum += dt
        if self.acum < h:
            return
        n = int(self.acum / h)
        self.acum -= n * h
        r = self.alfa * h / self.dx ** 2
        Tq, Tf = self.p["Tq"], self.p["Tf"]
        isolada = self.p["dir"] == "isolada"
        T = self.Ts
        N = self.N
        for _ in range(min(n, 2000)):
            T[0] = Tq
            Tn = T[:]
            for i in range(1, N - 1):
                Tn[i] = T[i] + r * (T[i + 1] - 2 * T[i] + T[i - 1])
            Tn[N - 1] = Tn[N - 2] if isolada else Tf
            T = Tn
        self.Ts = T

    def fluxo_meio(self):
        i = self.N // 2
        return self.k * self.A * (self.Ts[i - 1] - self.Ts[i + 1]) / (2 * self.dx)

    def desenhar(self, tela):
        fundo_padrao(tela)
        W, H = tela.W, tela.H
        x0, x1 = 110, W - 110
        yb = H * 0.30
        hb = 34
        Tq, Tf = self.p["Tq"], self.p["Tf"]
        tmin, tmax = min(Tf, self.T_INI, 0.0), max(Tq, 100.0)
        wseg = (x1 - x0) / self.N
        for i, T in enumerate(self.Ts):
            tela.retangulo(x0 + i * wseg, yb, wseg + 0.6, hb, cor_temperatura((T - tmin) / (tmax - tmin)))
        tela.retangulo(x0, yb, x1 - x0, hb, None, COR["texto"], 1.5)
        # fonte quente (no tema claro o tom de fundo é mais leve e o °C um pouco mais escuro, para ficar legível)
        tinta = conforme_tema(0.25, 0.12)
        txt_q = conforme_tema(COR["vermelho"], misturar(COR["vermelho"], COR["texto"], 0.2))
        tela.retangulo(x0 - 80, yb - 30, 76, hb + 60, rgba(COR["vermelho"], tinta), COR["vermelho"], 1.5, raio=4)
        tela.texto("quente", x0 - 42, yb + hb / 2 - 9, COR["texto"], 12, "center", "middle")
        tela.texto(f"{fmt(Tq, 0)} °C", x0 - 42, yb + hb / 2 + 9, txt_q, 12, "center", "middle", mono=True)
        # ponta direita
        if self.p["dir"] == "fria":
            txt_f = conforme_tema(COR["azul"], misturar(COR["azul"], COR["texto"], 0.2))
            tela.retangulo(x1 + 4, yb - 30, 76, hb + 60, rgba(COR["azul"], tinta), COR["azul"], 1.5, raio=4)
            tela.texto("fria", x1 + 42, yb + hb / 2 - 9, COR["texto"], 12, "center", "middle")
            tela.texto(f"{fmt(Tf, 0)} °C", x1 + 42, yb + hb / 2 + 9, txt_f, 12, "center", "middle", mono=True)
        else:
            for k in range(6):
                tela.linha(x1 + 4 + k * 8, yb - 6, x1 + 12 + k * 8, yb + hb + 6, COR["fraco"], 1.5)
            tela.texto("isolada", x1 + 28, yb + hb + 22, COR["fraco"], 11, "center", "middle", mono=True)
        # termômetros
        for n, i in enumerate(self.termos, 1):
            xt = x0 + (i + 0.5) * wseg
            tela.linha(xt, yb - 4, xt, yb - 30, COR["texto"], 2)
            tela.texto(f"T{n} = {fmt(self.Ts[i], 1)} °C", xt, yb - 36, COR["texto"], 12, "center", "bottom", mono=True)

        # perfil T(x)
        if self.p["perfil"]:
            gy0, gy1 = yb + hb + 60, H - 40
            if gy1 - gy0 > 60:
                tela.retangulo(x0, gy0, x1 - x0, gy1 - gy0, rgba(COR["superficie"], 0.7), COR["linha"], 1)
                Y = lambda T: gy1 - (T - tmin) / (tmax - tmin) * (gy1 - gy0)
                pt = passo_bonito(tmax - tmin, 4)
                v = math.ceil(tmin / pt) * pt
                while v <= tmax:
                    tela.linha(x0, Y(v), x1, Y(v), COR["linha"], 1)
                    tela.texto(f"{fmt(v, 0)} °C", x0 - 6, Y(v), COR["fraco"], 11, "right", "middle", mono=True)
                    v += pt
                if self.p["dir"] == "fria":
                    tela.linha(x0, Y(Tq), x1, Y(Tf), rgba(COR["ambar"], conforme_tema(0.6, 0.85)), 1.5, (6, 5))
                    tela.texto("regime permanente", x1 - 4, Y(Tf) - 6, COR["ambar"], 11, "right", "bottom", mono=True)
                pts = [(x0 + (i + 0.5) * wseg, Y(T)) for i, T in enumerate(self.Ts)]
                tela.polilinha(pts, COR["texto"], 2.5)
                tela.texto("posição ao longo da barra →", x1, gy1 + 14, COR["fraco"], 11, "right", "middle", mono=True)
        nome = MATERIAIS_TERM[self.p["mat"]][0]
        un, f = self.unidade_tempo
        tela.texto(f"{nome}: 1 s na tela = {fmt(self.escala_tempo * f, 1)} {un} de verdade", 16, 24,
                   COR["teal"], 13, mono=True, negrito=True)

    def medidas(self):
        nome, alfa, k = MATERIAIS_TERM[self.p["mat"]]
        Tq, Tf = self.p["Tq"], self.p["Tf"]
        r = [("Material", nome),
             ("Condutividade k", fmt(k, 2, "W/(m·K)")),
             ("Difusividade α", f"{alfa:.2e}".replace(".", ",") + " m²/s"),
             ("Tempo característico L²/α", self._tempo(self.L ** 2 / alfa)),
             ("#Termômetros", "")]
        for n, i in enumerate(self.termos, 1):
            r.append((f"T{n} (a {fmt(i * self.dx * 100, 1)} cm)", fmt(self.Ts[i], 1, "°C")))
        r += [("#Fluxo de calor (seção 4 cm²)", ""),
              ("No meio da barra agora", fmt(self.fluxo_meio(), 3, "W"))]
        if self.p["dir"] == "fria":
            r.append(("Regime permanente kA·ΔT/L", fmt(k * self.A * (Tq - Tf) / self.L, 3, "W")))
        return r

    @staticmethod
    def _tempo(s):
        if s < 3600:
            return fmt(s / 60, 1, "min")
        if s < 86400 * 2:
            return fmt(s / 3600, 1, "h")
        return fmt(s / 86400, 1, "dias")

    def amostra(self):
        return tuple(self.Ts[i] for i in self.termos)


SIMS = [GasIdeal, Transformacoes, Conducao]
