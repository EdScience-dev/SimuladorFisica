"""Ondas e Óptica: onda em uma corda, interferência de duas fontes, refração e lentes."""
import math

from nucleo.sim import Acao, Caixa, Escolha, Simulacao, Slider, fundo_padrao
from nucleo.tela import COR, conforme_tema, fmt, misturar, rgba, tema

AREA = "Ondas e Óptica"


# =====================================================================
class Corda(Simulacao):
    id = "corda"
    titulo = "Ondas em uma corda"
    area = AREA
    resumo = ("Um oscilador agita a ponta de uma corda. Veja a onda se propagar, refletir na outra "
              "ponta e formar ondas estacionárias nas frequências certas.")
    grafico = {"series": [("y do ponto vermelho (cm)", COR["vermelho"])], "janela": 6}
    teoria = r"""
<p>Uma onda transporta <b>energia</b>, não matéria: cada pedaço da corda só sobe e desce (observe o
ponto vermelho), enquanto o formato da onda viaja pela corda.</p>
<h3>Equação fundamental da ondulatória</h3>
$$v = \lambda\,f \qquad T = \frac{1}{f}$$
<p>A velocidade depende só da corda (tensão e densidade), não do oscilador. Mudar a frequência muda
o comprimento de onda.</p>
<h3>Reflexão</h3>
<p>Na ponta <b>fixa</b>, o pulso volta invertido. Na ponta <b>livre</b>, volta do mesmo lado.</p>
<h3>Ondas estacionárias</h3>
<p>A onda que vai e a que volta se somam. Em certas frequências, formam-se <b>nós</b> (pontos parados) e
<b>ventres</b>. Para uma corda de comprimento $L$ presa nas duas pontas:</p>
$$f_n = \frac{n\,v}{2L} \qquad n = 1, 2, 3, \dots$$
<p class="nota">A escala vertical se ajusta sozinha quando a amplitude cresce muito (ressonância).
Use a régua à esquerda como referência.</p>
"""
    desafios = (
        "Gere um pulso com a ponta fixa e depois com a ponta livre. Em qual delas o pulso volta invertido?",
        "Mantenha v e dobre a frequência. O que acontece com λ?",
        "Com ponta fixa, ajuste f para a 1ª, 2ª e 3ª frequências de ressonância (veja as medidas). Conte os nós.",
        "Escolha 'sem reflexão'. Por que não se formam ondas estacionárias?",
        "Observe o ponto vermelho. Ele anda para a direita junto com a onda?",
    )

    def parametros(self):
        return [
            Escolha("fonte", "Fonte", [("continua", "Onda contínua (oscilador)"), ("pulso", "Pulso único")]),
            Slider("f", "Frequência do oscilador", 0.2, 3, 1.0, 0.05, "Hz", reinicia=False),
            Slider("A", "Amplitude do oscilador", 1, 20, 6, 0.5, "cm", reinicia=False),
            Slider("v", "Velocidade da onda na corda", 1, 5, 2, 0.1, "m/s", reinicia=False),
            Escolha("ponta", "Ponta direita da corda", [("fixa", "Fixa"), ("livre", "Livre (anel na haste)"),
                                                       ("aberta", "Sem reflexão (corda infinita)")],
                    reinicia=False),
            Slider("gama", "Amortecimento", 0, 0.5, 0.05, 0.01, "1/s", reinicia=False),
            Caixa("regua", "Mostrar o comprimento de onda λ", True),
            Acao("pulso", "Gerar pulso"),
        ]

    L = 8.0
    N = 241
    VMAX = 5.0

    def reiniciar(self):
        self.dx = self.L / (self.N - 1)
        self.dt_int = 0.9 * self.dx / self.VMAX
        self.y = [0.0] * self.N
        self.yo = [0.0] * self.N
        self.acum = 0.0
        self.fase = 0.0
        self.tl = 0.0
        self.t_pulso = 0.0 if self.p["fonte"] == "pulso" else None
        self.esc_y = None
        self.i_ponto = int(self.N * 0.6)

    def acao(self, nome):
        if nome == "pulso":
            self.t_pulso = self.tl

    def _fonte(self):
        A = self.p["A"] / 100
        if self.p["fonte"] == "continua":
            return A * math.sin(self.fase)
        if self.t_pulso is None:
            return 0.0
        w = 1 / (2 * self.p["f"])
        s = self.tl - self.t_pulso
        if 0 <= s <= w:
            return A * math.sin(math.pi * s / w) ** 2
        return 0.0

    def passo(self, dt):
        self.acum += dt
        h = self.dt_int
        r = self.p["v"] * h / self.dx
        r2 = r * r
        amort = 1 - self.p["gama"] * h
        N = self.N
        ponta = self.p["ponta"]
        while self.acum >= h:
            self.acum -= h
            self.tl += h
            if self.p["fonte"] == "continua":
                self.fase += 2 * math.pi * self.p["f"] * h
            y, yo = self.y, self.yo
            yn = [0.0] * N
            for i in range(1, N - 1):
                yi = y[i]
                yn[i] = yi + (yi - yo[i]) * amort + r2 * (y[i + 1] - 2 * yi + y[i - 1])
            yn[0] = self._fonte()
            if ponta == "fixa":
                yn[N - 1] = 0.0
            elif ponta == "livre":
                yn[N - 1] = yn[N - 2]
            else:
                yn[N - 1] = y[N - 2] + (r - 1) / (r + 1) * (yn[N - 2] - y[N - 1])
            self.yo, self.y = y, yn

    def desenhar(self, tela):
        fundo_padrao(tela)
        W, H = tela.W, tela.H
        x0, x1 = 70, W - 50
        yc = H * 0.5
        ex = (x1 - x0) / self.L
        base = (H * 0.3) / 0.2
        pico = max(max(abs(v) for v in self.y), self.p["A"] / 100, 1e-6)
        alvo = min(base, H * 0.4 / pico)
        self.esc_y = alvo if self.esc_y is None else self.esc_y + (alvo - self.esc_y) * 0.08
        ey = min(self.esc_y, alvo)

        # no tema claro, "linha"/"sup2" quase somem no fundo branco: haste e parede ficam mais escuras
        haste = conforme_tema(COR["linha"], "#B3BCC8")
        tela.linha(x0, yc, x1, yc, haste, 1, (4, 4))
        # oscilador
        y0 = yc - self.y[0] * ey
        tela.retangulo(x0 - 50, y0 - 14, 36, 28, COR["sup2"], COR["teal"], 1.5, raio=3)
        tela.linha(x0 - 14, y0, x0, y0, COR["teal"], 2)
        tela.linha(x0 - 32, y0 + 14, x0 - 32, H - 20, haste, 3)
        # ponta direita
        ponta = self.p["ponta"]
        yN = yc - self.y[-1] * ey
        if ponta == "fixa":
            borda = conforme_tema(COR["linha"], "#8E98A6")
            tela.retangulo(x1, yc - 80, 14, 160, conforme_tema(COR["sup2"], "#DDE2E9"), borda, 1)
            for k in range(8):
                tela.linha(x1 + 14, yc - 80 + k * 20, x1 + 24, yc - 70 + k * 20, borda, 1)
        elif ponta == "livre":
            tela.linha(x1 + 6, yc - 120, x1 + 6, yc + 120, COR["fraco"], 3)
            tela.circulo(x1 + 6, yN, 7, None, COR["ambar"], 2)
        else:
            tela.texto("→ continua…", x1 + 4, yc - 16, COR["fraco"], 11, "left", "bottom", mono=True)

        # corda
        pts = [(x0 + i * self.dx * ex, yc - v * ey) for i, v in enumerate(self.y)]
        tela.polilinha(pts, COR["texto"], 2.2)
        px, py = pts[self.i_ponto]
        tela.linha(px, yc - 6, px, yc + 6, rgba(COR["vermelho"], 0.6), 1)
        tela.circulo(px, py, 6, COR["vermelho"])

        # régua de λ
        if self.p["regua"] and self.p["fonte"] == "continua":
            lam = self.p["v"] / self.p["f"]
            if lam < self.L:
                ya = H * 0.13
                xa, xb = x0, x0 + lam * ex
                tela.linha(xa, ya, xb, ya, COR["ambar"], 2)
                tela.linha(xa, ya - 6, xa, ya + 6, COR["ambar"], 2)
                tela.linha(xb, ya - 6, xb, ya + 6, COR["ambar"], 2)
                tela.texto(f"λ = {fmt(lam, 2)} m", (xa + xb) / 2, ya - 8, COR["ambar"], 13, "center", "bottom",
                           mono=True, negrito=True)
        # régua vertical
        ref = 0.1 if ey * 0.1 < H * 0.35 else 0.05
        tela.linha(20, yc, 20, yc - ref * ey, COR["fraco"], 2)
        tela.texto(f"{fmt(ref * 100, 0)} cm", 26, yc - ref * ey / 2, COR["fraco"], 11, "left", "middle", mono=True)
        # régua horizontal
        tela.linha(x0, H - 18, x0 + ex, H - 18, COR["fraco"], 2)
        tela.texto("1 m", x0 + ex / 2, H - 24, COR["fraco"], 11, "center", "bottom", mono=True)

    def medidas(self):
        v, f = self.p["v"], self.p["f"]
        r = [("Velocidade v", fmt(v, 2, "m/s")),
             ("Frequência f", fmt(f, 2, "Hz")),
             ("Período T = 1/f", fmt(1 / f, 2, "s")),
             ("Comprimento de onda λ = v/f", fmt(v / f, 2, "m")),
             ("Comprimento da corda L", fmt(self.L, 1, "m"))]
        if self.p["ponta"] == "livre":
            r.append(("#Ressonâncias (ponta livre)", ""))
            for n in (1, 2, 3):
                r.append((f"f{n} = {2 * n - 1}v/4L", fmt((2 * n - 1) * v / (4 * self.L), 3, "Hz")))
        else:
            r.append(("#Ressonâncias (duas pontas presas)", ""))
            for n in (1, 2, 3, 4):
                r.append((f"f{n} = {n}v/2L", fmt(n * v / (2 * self.L), 3, "Hz")))
        return r

    def amostra(self):
        return (self.y[self.i_ponto] * 100,)


# =====================================================================
class Interferencia(Simulacao):
    id = "interferencia"
    titulo = "Interferência de ondas (duas fontes)"
    area = AREA
    resumo = ("Duas fontes geram ondas circulares, como gotas em uma cuba de água. Onde as ondas se "
              "encontram, elas se reforçam ou se anulam.")
    dica = "Passe o mouse para medir a diferença de caminho"
    teoria = r"""
<p>Quando duas ondas se encontram, seus deslocamentos se somam (<b>princípio da superposição</b>).
O resultado depende da <b>diferença de caminho</b> $\Delta = |d_1 - d_2|$ entre o ponto e as fontes.</p>
<h3>Fontes em fase</h3>
$$\text{construtiva: } \Delta = m\,\lambda \qquad \text{destrutiva: } \Delta = \left(m + \tfrac{1}{2}\right)\lambda$$
<p>com $m = 0, 1, 2, \dots$ Os pontos de interferência destrutiva formam as <b>linhas nodais</b>
(hipérboles), onde a água fica parada.</p>
<h3>Fontes em oposição de fase</h3>
<p>As condições se invertem: $\Delta = m\lambda$ passa a ser destrutiva.</p>
<p class="nota">O mesmo fenômeno, com luz, é o experimento da fenda dupla de Young (1801), que
mostrou que a luz é uma onda. A faixa à direita mostra o padrão de franjas em um anteparo.</p>
"""
    desafios = (
        "Desligue a fonte 2 e depois ligue de novo. O que surge?",
        "Aproxime as fontes (d pequeno). As linhas nodais ficam mais ou menos numerosas?",
        "Passe o mouse sobre uma linha nodal. Quanto vale Δ em unidades de λ?",
        "Diminua λ mantendo d. O que acontece com o espaçamento das franjas no anteparo?",
        "Coloque as fontes em oposição de fase. O que acontece na linha central?",
    )

    def parametros(self):
        return [
            Slider("lam", "Comprimento de onda λ", 1, 6, 2.5, 0.1, "cm", reinicia=False),
            Slider("d", "Distância entre as fontes d", 0, 16, 6, 0.5, "cm", reinicia=False),
            Escolha("fase", "Fontes", [(0, "Em fase"), (180, "Em oposição de fase (180°)")], reinicia=False),
            Caixa("fonte2", "Fonte 2 ligada", True),
            Escolha("modo", "Mostrar", [("onda", "Ondas (instantâneo)"),
                                        ("intens", "Intensidade média (franjas)")], reinicia=False),
        ]

    LARG_CM = 40.0
    GW = 160
    F = 1.0  # frequência visual (Hz)

    # Cuba de ondas. Escuro: água escura com cristas claras. Claro: água clara com cristas escuras.
    # (vale, repouso, crista) para as ondas; (zero, meio, máximo, expoente) para a intensidade média.
    # No claro a curva é mais íngreme (expoente menor): as franjas fracas, longe das fontes, continuam
    # visíveis sobre o fundo creme.
    CUBA_ESCURO = ("#0E2236", "#123E5E", "#BFF3EE")
    CUBA_CLARO = ("#F4FAFD", "#BFDCEA", "#0B4568")
    INTENS_CLARO = ("#FBF7EF", "#D98522", "#6E3604", 0.5)

    def reiniciar(self):
        self._chave = None
        self.mouse = None
        if getattr(self, "_lut_tema", None) != tema():
            self._montar_luts()

    def tema_mudou(self):
        self._montar_luts()
        self._chave = None          # refaz também a imagem da intensidade (buf_int)

    def _montar_luts(self):
        """Tabelas de cor (uma vez por tema): onda instantânea (_lut) e intensidade média (_lut2)."""
        vale, repouso, crista = conforme_tema(self.CUBA_ESCURO, self.CUBA_CLARO)
        lut = []
        for k in range(257):
            v = (k - 128) / 128.0           # -1..1
            if v < 0:
                cor = misturar(vale, repouso, 1 + v)
            else:
                cor = misturar(repouso, crista, v ** 0.8)
            lut.append(bytes((int(cor[1:3], 16), int(cor[3:5], 16), int(cor[5:7], 16), 255)))
        self._lut = lut
        zero, meio, maximo, expo = conforme_tema(("#0B0E12", COR["ambar"], "#FFF4DD", 0.7), self.INTENS_CLARO)
        lut2 = []
        for k in range(257):
            f = min(1.0, k / 256)
            cor = misturar(zero, meio, f ** expo) if f < 0.75 else \
                misturar(meio, maximo, (f - 0.75) / 0.25)
            lut2.append(bytes((int(cor[1:3], 16), int(cor[3:5], 16), int(cor[5:7], 16), 255)))
        self._lut2 = lut2
        self._lut_tema = tema()

    def fontes(self, Hcm):
        d = self.p["d"]
        xs = 5.0
        return (xs, Hcm / 2 - d / 2), (xs, Hcm / 2 + d / 2)

    def _preparar(self, W, H):
        gw = self.GW
        gh = max(2, int(round(gw * H / W)))
        cm_px = self.LARG_CM / gw
        Hcm = gh * cm_px
        (x1, y1), (x2, y2) = self.fontes(Hcm)
        k = 2 * math.pi / self.p["lam"]
        fase = math.radians(self.p["fase"])
        liga2 = self.p["fonte2"]
        CR, CI, I = [], [], []
        for j in range(gh):
            y = (j + 0.5) * cm_px
            for i in range(gw):
                x = (i + 0.5) * cm_px
                r1 = math.hypot(x - x1, y - y1)
                a1 = 1 / math.sqrt(1 + r1 / 2)
                cr = a1 * math.cos(k * r1)
                ci = -a1 * math.sin(k * r1)
                if liga2:
                    r2 = math.hypot(x - x2, y - y2)
                    a2 = 1 / math.sqrt(1 + r2 / 2)
                    cr += a2 * math.cos(k * r2 + fase)
                    ci -= a2 * math.sin(k * r2 + fase)
                CR.append(cr)
                CI.append(ci)
                I.append(cr * cr + ci * ci)
        self.CR, self.CI, self.I = CR, CI, I
        self.gw, self.gh, self.cm_px, self.Hcm = gw, gh, cm_px, Hcm
        imax = max(max(I), 1e-9)
        lut2 = self._lut2
        self.buf_int = bytearray(b"".join(lut2[min(256, int(v / imax * 256))] for v in I))

    def desenhar(self, tela):
        W, H = tela.W, tela.H
        chave = (self.p["lam"], self.p["d"], self.p["fase"], self.p["fonte2"], W, H)
        if chave != self._chave:
            self._preparar(W, H)
            self._chave = chave
        tela.limpar(conforme_tema("#0E2236", self.CUBA_CLARO[1]))
        esc = W / self.LARG_CM          # px por cm
        if self.p["modo"] == "onda":
            w = 2 * math.pi * self.F * self.t
            c, s = math.cos(w), math.sin(w)
            lut = self._lut
            buf = bytearray(b"".join([lut[int((cr * c - ci * s) * 63.0 + 128.0)] for cr, ci in zip(self.CR, self.CI)]))
        else:
            buf = self.buf_int
        tela.pixels(buf, self.gw, self.gh, 0, 0, W, self.gh * self.cm_px * esc)

        # anteparo: intensidade na última coluna
        faixa = 46
        tela.retangulo(W - faixa, 0, faixa, H, rgba(COR["fundo"], 0.85))
        gw = self.gw
        imax = max(max(self.I), 1e-9)
        pts = []
        for j in range(self.gh):
            v = self.I[j * gw + gw - 1] / imax
            pts.append((W - faixa + 4 + v * (faixa - 8), (j + 0.5) * self.cm_px * esc))
        tela.polilinha(pts, COR["ambar"], 2)
        tela.texto("anteparo", W - faixa / 2, 12, COR["fraco"], 10, "center", "middle", mono=True)

        # fontes
        (x1, y1), (x2, y2) = self.fontes(self.Hcm)
        tela.circulo(x1 * esc, y1 * esc, 6, COR["ambar"], COR["texto"], 1.5)
        tela.texto("S1", x1 * esc - 10, y1 * esc, COR["texto"], 12, "right", "middle", negrito=True)
        if self.p["fonte2"]:
            tela.circulo(x2 * esc, y2 * esc, 6, COR["ambar"], COR["texto"], 1.5)
            tela.texto("S2", x2 * esc - 10, y2 * esc, COR["texto"], 12, "right", "middle", negrito=True)

        if self.mouse:
            mx, my = self.mouse
            tela.linha(x1 * esc, y1 * esc, mx, my, rgba(COR["texto"], 0.7), 1.2, (5, 4))
            if self.p["fonte2"]:
                tela.linha(x2 * esc, y2 * esc, mx, my, rgba(COR["texto"], 0.7), 1.2, (5, 4))
            tela.circulo(mx, my, 4, COR["vermelho"])
            info = self._info_ponto(mx / esc, my / esc)
            if info:
                tela.texto(f"Δ = {fmt(info[1], 2)} λ  →  {info[2]}", mx + 12, my - 12, COR["texto"], 12,
                           "left" if mx < W - 280 else "right", "bottom", mono=True, fundo=rgba(COR["fundo"], 0.85))
        tela.linha(14, 26, 14 + 5 * esc, 26, COR["texto"], 2)
        tela.texto("5 cm", 14 + 2.5 * esc, 20, COR["texto"], 11, "center", "bottom", mono=True)

    def _info_ponto(self, x, y):
        if not self.p["fonte2"]:
            return None
        (x1, y1), (x2, y2) = self.fontes(self.Hcm)
        delta = abs(math.hypot(x - x1, y - y1) - math.hypot(x - x2, y - y2))
        em_l = delta / self.p["lam"]
        frac = em_l % 1.0
        dist_int = min(frac, 1 - frac)
        if self.p["fase"] == 180:
            dist_int = abs(frac - 0.5)
            construtiva = abs(frac - 0.5) < 0.12
            destrutiva = dist_int > 0.38
        else:
            construtiva = dist_int < 0.12
            destrutiva = abs(frac - 0.5) < 0.12
        tipo = "construtiva" if construtiva else ("destrutiva" if destrutiva else "intermediária")
        return delta, em_l, tipo

    def ponteiro(self, tipo, x, y):
        self.mouse = (x, y)
        self.cursor = "crosshair"

    def medidas(self):
        lam, d = self.p["lam"], self.p["d"]
        r = [("Comprimento de onda λ", fmt(lam, 1, "cm")),
             ("Distância entre fontes d", fmt(d, 1, "cm")),
             ("d / λ", fmt(d / lam, 2)),
             ("Linhas de máximo (em fase) ≈ 2·⌊d/λ⌋ + 1", str(2 * int(d / lam) + 1) if self.p["fonte2"] else "—")]
        if self.mouse and self._chave:
            esc = self._chave[4] / self.LARG_CM
            info = self._info_ponto(self.mouse[0] / esc, self.mouse[1] / esc)
            if info:
                r += [("#No ponteiro do mouse", ""),
                      ("Diferença de caminho Δ", fmt(info[0], 2, "cm")),
                      ("Δ em comprimentos de onda", fmt(info[1], 2, "λ")),
                      ("Interferência", info[2])]
        return r


# =====================================================================
MATERIAIS = [(1.00, "ar"), (1.33, "água"), (1.36, "álcool"), (1.47, "glicerina"), (1.50, "vidro"),
             (1.65, "vidro denso"), (2.42, "diamante")]


def nome_material(n):
    m = min(MATERIAIS, key=lambda a: abs(a[0] - n))
    return m[1] if abs(m[0] - n) <= 0.02 else None


class Refracao(Simulacao):
    id = "refracao"
    titulo = "Refração e reflexão da luz"
    area = AREA
    resumo = ("Um laser atravessa a fronteira entre dois meios. Veja o raio desviar (Lei de Snell) "
              "e descubra quando acontece a reflexão total.")
    dica = "Arraste o laser para mudar o ângulo de incidência"
    teoria = r"""
<p>O <b>índice de refração</b> indica quanto a luz fica mais lenta em um meio:</p>
$$n = \frac{c}{v}$$
<h3>Lei de Snell-Descartes</h3>
<p>Ao mudar de meio, a luz muda de direção. Os ângulos são medidos a partir da <b>normal</b>
(linha tracejada perpendicular à superfície):</p>
$$n_1\,\mathrm{sen}\,\theta_1 = n_2\,\mathrm{sen}\,\theta_2$$
<p>Ao entrar em um meio mais refringente ($n_2 > n_1$), o raio se aproxima da normal; ao sair,
se afasta.</p>
<h3>Reflexão total</h3>
<p>Indo do meio mais refringente para o menos, existe um <b>ângulo limite</b>. Acima dele, toda a
luz é refletida:</p>
$$\mathrm{sen}\,\theta_L = \frac{n_2}{n_1}$$
<p class="nota">A espessura dos raios indica a fração da luz refletida e transmitida (equações de
Fresnel). É a reflexão total que guia a luz nas fibras ópticas.</p>
"""
    desafios = (
        "Do ar para a água, o raio se aproxima ou se afasta da normal?",
        "Com incidência de 0°, o raio desvia?",
        "Ponha a água em cima (n1 = 1,33) e o ar embaixo (n2 = 1,00). Aumente o ângulo até a luz não sair mais. Confira com o ângulo limite.",
        "Por que o diamante brilha tanto? Calcule o ângulo limite diamante → ar.",
        "Em incidência quase rasante (perto de 90°), o que acontece com a fração refletida?",
    )

    def parametros(self):
        return [
            Slider("n1", "Índice do meio 1 (em cima)", 1.0, 2.5, 1.0, 0.01, "", 2, reinicia=False),
            Slider("n2", "Índice do meio 2 (embaixo)", 1.0, 2.5, 1.33, 0.01, "", 2, reinicia=False),
            Slider("th1", "Ângulo de incidência θ1", 0, 89, 40, 1, "°", reinicia=False),
            Caixa("refl", "Mostrar raio refletido", True),
            Caixa("angulos", "Mostrar ângulos", True),
        ]

    def calcular(self):
        n1, n2 = self.p["n1"], self.p["n2"]
        t1 = math.radians(self.p["th1"])
        s2 = n1 * math.sin(t1) / n2
        if s2 >= 1:
            return t1, None, 1.0
        t2 = math.asin(s2)
        ci, ct = math.cos(t1), math.cos(t2)
        rs = (n1 * ci - n2 * ct) / (n1 * ci + n2 * ct)
        rp = (n2 * ci - n1 * ct) / (n2 * ci + n1 * ct)
        return t1, t2, (rs * rs + rp * rp) / 2

    def desenhar(self, tela):
        W, H = tela.W, tela.H
        n1, n2 = self.p["n1"], self.p["n2"]
        tela.limpar()
        # meio menos refringente → quase o fundo; mais refringente → azul (escuro no tema escuro, claro no claro).
        # No claro o azul máximo fica suave (luminância ~0,58) para os arcos θ e o rótulo "normal", que não têm
        # caixa de fundo, manterem ~3:1 mesmo no diamante.
        m0, m1 = conforme_tema(("#141A22", "#1F4A6B"), ("#F5F7FA", "#ADCDE8"))
        cor1 = misturar(m0, m1, (n1 - 1) / 1.5)
        cor2 = misturar(m0, m1, (n2 - 1) / 1.5)
        ox, oy = W / 2, H / 2
        tela.retangulo(0, 0, W, oy, cor1)
        tela.retangulo(0, oy, W, H - oy, cor2)
        tela.linha(0, oy, W, oy, COR["fraco"], 1.5)
        tela.linha(ox, 10, ox, H - 10, COR["fraco"], 1, (6, 5))
        tela.texto("normal", ox + 6, 14, COR["fraco"], 11, "left", "top", mono=True)
        for n, y, base in ((n1, 14, "top"), (n2, H - 14, "bottom")):
            nome = nome_material(n)
            txt = f"n = {fmt(n, 2)}" + (f" ({nome})" if nome else "")
            tela.texto(("Meio 1: " if base == "top" else "Meio 2: ") + txt, 14, y, COR["texto"], 13, "left", base,
                       mono=True)

        t1, t2, R = self.calcular()
        comp = min(W, H) * 0.46
        lx, ly = ox - comp * math.sin(t1), oy - comp * math.cos(t1)
        self._laser = (lx, ly, ox, oy)
        # feixe = faixa vermelha translúcida + traços que andam (claros no escuro, vermelho escuro no claro,
        # senão o raio fraco some no fundo branco)
        luz, nucleo = conforme_tema(("#FF5A4F", "#FFD2CC"), ("#E0352B", "#A3160D"))
        andar = -self.t * 90

        def raio(xa, ya, xb, yb, forca):
            if forca < 0.01:
                return
            tela.linha(xa, ya, xb, yb, rgba(luz, 0.25 + 0.35 * forca), 1 + 5 * forca)
            tela.linha(xa, ya, xb, yb, rgba(nucleo, 0.5 + 0.5 * forca), 1.2 + 1.5 * forca, (12, 16), andar)

        raio(lx, ly, ox, oy, 1.0)
        if self.p["refl"] or t2 is None:
            raio(ox, oy, ox + comp * math.sin(t1), oy - comp * math.cos(t1), R)
        if t2 is not None:
            raio(ox, oy, ox + comp * math.sin(t2), oy + comp * math.cos(t2), 1 - R)

        # laser
        tela.salvar()
        tela.transladar(lx, ly)
        tela.rotacionar(math.atan2(oy - ly, ox - lx))
        tela.retangulo(-34, -9, 40, 18, COR["sup2"], COR["texto"], 1.5, raio=3)
        tela.retangulo(2, -4, 6, 8, luz)
        tela.restaurar()

        if self.p["angulos"]:
            r = 60
            tela.arco(ox, oy, r, -math.pi / 2 - t1, -math.pi / 2, COR["ambar"], 2)
            tela.texto(f"θ1 = {fmt(math.degrees(t1), 1)}°", ox - 10, oy - r - 12, COR["ambar"], 13, "right",
                       "bottom", mono=True, negrito=True, fundo=rgba(COR["fundo"], 0.8))
            if self.p["refl"]:
                tela.arco(ox, oy, r - 14, -math.pi / 2, -math.pi / 2 + t1,
                          rgba(COR["ambar"], conforme_tema(0.6, 0.8)), 1.5)
            if t2 is not None:
                tela.arco(ox, oy, r, math.pi / 2 - t2, math.pi / 2, COR["teal"], 2)
                tela.texto(f"θ2 = {fmt(math.degrees(t2), 1)}°", ox - 10, oy + r + 12, COR["teal"], 13, "right",
                           "top", mono=True, negrito=True, fundo=rgba(COR["fundo"], 0.8))
        if t2 is None:
            tela.texto("REFLEXÃO TOTAL", ox + 20, oy + 40, COR["vermelho"], 16, "left", "top", negrito=True,
                       mono=True)

    def ponteiro(self, tipo, x, y):
        if not hasattr(self, "_laser"):
            return
        lx, ly, ox, oy = self._laser
        if tipo == "baixo":
            self._arr = math.hypot(x - lx, y - ly) < 40 or (y < oy and x < ox)
        elif tipo == "move":
            perto = math.hypot(x - lx, y - ly) < 40
            if getattr(self, "_arr", False) and y < oy:
                ang = math.degrees(math.atan2(abs(ox - x), oy - y))
                self.definir("th1", float(round(min(89, max(0, ang)))))
            self.cursor = "grabbing" if getattr(self, "_arr", False) else ("grab" if perto else "default")
        elif tipo == "cima":
            self._arr = False

    def medidas(self):
        n1, n2 = self.p["n1"], self.p["n2"]
        t1, t2, R = self.calcular()
        c = 3.0e8
        r = [("Ângulo de incidência θ1", fmt(math.degrees(t1), 1, "°")),
             ("Ângulo de reflexão", fmt(math.degrees(t1), 1, "°")),
             ("Ângulo de refração θ2", fmt(math.degrees(t2), 1, "°") if t2 is not None else "não há (reflexão total)"),
             ("Ângulo limite θL", fmt(math.degrees(math.asin(n2 / n1)), 1, "°") if n1 > n2 else "não existe (n1 ≤ n2)"),
             ("#Velocidade da luz", ""),
             ("No meio 1: c/n1", fmt(c / n1 / 1e8, 2, "× 10⁸ m/s")),
             ("No meio 2: c/n2", fmt(c / n2 / 1e8, 2, "× 10⁸ m/s")),
             ("#Energia da luz", ""),
             ("Refletida", fmt(R * 100, 1, "%")),
             ("Transmitida", fmt((1 - R) * 100, 1, "%"))]
        return r


# =====================================================================
class Lentes(Simulacao):
    id = "lentes"
    titulo = "Lentes esféricas e formação de imagens"
    area = AREA
    resumo = ("Mova um objeto diante de uma lente convergente ou divergente e veja a imagem se formar "
              "pelos raios principais. Confira com a equação de Gauss.")
    dica = "Arraste o objeto (a seta) ao longo do eixo"
    teoria = r"""
<p>Uma lente desvia os raios de luz. Três <b>raios principais</b> bastam para achar a imagem:</p>
<p>1) o raio <b>paralelo</b> ao eixo sai passando pelo foco $F'$;
2) o raio que passa pelo <b>centro óptico</b> não desvia;
3) o raio que passa pelo <b>foco</b> $F$ sai paralelo ao eixo.</p>
<h3>Equação de Gauss</h3>
$$\frac{1}{f} = \frac{1}{p} + \frac{1}{p'}$$
<h3>Aumento linear</h3>
$$A = \frac{i}{o} = -\frac{p'}{p}$$
<p>Convenção: $f > 0$ para lente convergente e $f < 0$ para divergente. Se $p' > 0$, a imagem é
<b>real</b> (do outro lado da lente, pode ser projetada); se $p' < 0$, é <b>virtual</b> (vista através
da lente). Se $A < 0$, a imagem é invertida.</p>
<p class="nota">Linhas tracejadas são prolongamentos de raios: a luz não passa por elas, mas o olho
"vê" a imagem virtual ali.</p>
"""
    desafios = (
        "Na lente convergente, coloque o objeto além de 2F, entre F e 2F e entre F e a lente. Classifique cada imagem.",
        "Onde está o objeto quando a imagem tem o mesmo tamanho dele?",
        "Coloque o objeto exatamente no foco. O que acontece com os raios?",
        "Na lente divergente, a imagem pode ser real? Teste várias posições.",
        "Qual posição do objeto faz a lente convergente funcionar como lupa?",
    )

    def parametros(self):
        return [
            Escolha("tipo", "Lente", [("conv", "Convergente"), ("div", "Divergente")], reinicia=False),
            Slider("f", "Distância focal |f|", 5, 30, 15, 0.5, "cm", reinicia=False),
            Slider("p", "Distância do objeto p", 3, 60, 35, 0.5, "cm", reinicia=False),
            Slider("o", "Altura do objeto", 2, 10, 6, 0.5, "cm", reinicia=False),
            Caixa("raios", "Mostrar os três raios principais", True),
        ]

    MEIA = 58.0  # meia-largura visível (cm)

    def imagem(self):
        fs = self.p["f"] if self.p["tipo"] == "conv" else -self.p["f"]
        p = self.p["p"]
        if abs(p - fs) < 0.05:
            return fs, None, None
        q = 1 / (1 / fs - 1 / p)
        return fs, q, -q / p

    def desenhar(self, tela):
        fundo_padrao(tela)
        W, H = tela.W, tela.H
        esc = W / (2 * self.MEIA)
        cx, cy = W / 2, H * 0.55
        self._geo = (esc, cx, cy)
        X = lambda x: cx + x * esc
        Y = lambda y: cy - y * esc
        fs, q, A = self.imagem()
        p, o = self.p["p"], self.p["o"]
        f = self.p["f"]

        tela.linha(0, cy, W, cy, COR["fraco"], 1.2)
        for xf, nome in ((-f, "F"), (f, "F'"), (-2 * f, "2F"), (2 * f, "2F'")):
            if abs(xf) < self.MEIA:
                tela.circulo(X(xf), cy, 3.5, COR["teal"] if "2" not in nome else COR["fraco"])
                tela.texto(nome, X(xf), cy + 8, COR["teal"] if "2" not in nome else COR["fraco"], 12,
                           "center", "top", mono=True)
        # lente
        hl = min(H * 0.42, 18 * esc)
        conv = self.p["tipo"] == "conv"
        c = tela.ctx
        c.beginPath()
        if conv:
            c.ellipse(cx, cy, 9, hl, 0, 0, 2 * math.pi)
        else:
            c.moveTo(cx - 10, cy - hl)
            c.lineTo(cx + 10, cy - hl)
            c.quadraticCurveTo(cx + 2, cy, cx + 10, cy + hl)
            c.lineTo(cx - 10, cy + hl)
            c.quadraticCurveTo(cx - 2, cy, cx - 10, cy - hl)
        c.fillStyle = rgba(COR["azul"], 0.18)
        c.fill()
        c.strokeStyle = rgba(COR["azul"], 0.7)
        c.lineWidth = 1.5
        c.stroke()
        tela.linha(cx, cy - hl, cx, cy + hl, COR["azul"], 1.5)
        for s in (-1, 1):
            yb = cy + s * hl
            d = -s * 10 if conv else s * 10
            tela.linha(cx, yb, cx - 8, yb + d, COR["azul"], 1.5)
            tela.linha(cx, yb, cx + 8, yb + d, COR["azul"], 1.5)

        # objeto
        tela.seta(X(-p), cy, X(-p), Y(o), COR["ambar"], 3, 12)
        tela.texto("objeto", X(-p), cy + 22, COR["ambar"], 12, "center", "top", mono=True)

        # raios
        if self.p["raios"]:
            borda = self.MEIA
            cores = (COR["vermelho"], COR["verde"], COR["roxo"])
            # cada raio: ponto na lente (0, yl) e direção de saída (dx, dy)
            raios = [(o, (fs, -o) if conv else (-fs, o)),
                     (0.0, (p, -o))]
            if abs(p - fs) > 0.05:
                yl = -o * fs / (p - fs)
                raios.append((yl, (1.0, 0.0)))
            for k, (yl, (dx, dy)) in enumerate(raios):
                cor = cores[k]
                tela.linha(X(-p), Y(o), X(0), Y(yl), cor, 1.8)
                norma = math.hypot(dx, dy)
                dx, dy = dx / norma, dy / norma
                t_fim = (borda - 0) / dx if dx > 1e-9 else 200
                xe, ye = 0 + dx * t_fim, yl + dy * t_fim
                tela.linha(X(0), Y(yl), X(xe), Y(ye), cor, 1.8)
                if q is not None and q < 0:   # prolongamento até a imagem virtual
                    tvirt = q / dx if abs(dx) > 1e-9 else 0
                    tela.linha(X(0), Y(yl), X(dx * tvirt), Y(yl + dy * tvirt), rgba(cor, conforme_tema(0.6, 0.8)),
                               1.3, (6, 5))
        # imagem
        if q is not None:
            hi = A * o
            real = q > 0
            if abs(q) < self.MEIA * 1.5:
                cor = COR["teal"] if real else rgba(COR["teal"], 0.75)
                if real:
                    tela.seta(X(q), cy, X(q), Y(hi), cor, 3, 12)
                else:
                    tela.linha(X(q), cy, X(q), Y(hi), cor, 2.5, (6, 4))
                    tela.seta(X(q), Y(hi * 0.6), X(q), Y(hi), cor, 2.5, 12)
                tela.texto("imagem " + ("real" if real else "virtual"), X(q), cy + (22 if hi > 0 else -22),
                           COR["teal"], 12, "center", "top" if hi > 0 else "bottom", mono=True)
            else:
                tela.texto("imagem muito distante (fora da tela)", W - 14, 24, COR["teal"], 13, "right", mono=True)
        else:
            tela.texto("Objeto no foco: os raios saem paralelos e a imagem vai para o infinito",
                       14, 24, COR["teal"], 13, mono=True)
        tela.linha(W - 14 - 10 * esc, H - 16, W - 14, H - 16, COR["fraco"], 2)
        tela.texto("10 cm", W - 14 - 5 * esc, H - 22, COR["fraco"], 11, "center", "bottom", mono=True)

    def ponteiro(self, tipo, x, y):
        if not hasattr(self, "_geo"):
            return
        esc, cx, cy = self._geo
        xo = cx - self.p["p"] * esc
        perto = abs(x - xo) < 20 and cy - (self.p["o"] * esc + 15) < y < cy + 15
        if tipo == "baixo" and perto:
            self._arr = True
        elif tipo == "move":
            if getattr(self, "_arr", False):
                p = (cx - x) / esc
                self.definir("p", float(round(min(60, max(3, p)) * 2) / 2))
            self.cursor = "grabbing" if getattr(self, "_arr", False) else ("grab" if perto else "default")
        elif tipo == "cima":
            self._arr = False

    def medidas(self):
        fs, q, A = self.imagem()
        r = [("Distância focal f", fmt(fs, 1, "cm")),
             ("Vergência V = 1/f", fmt(100 / fs, 2, "di")),
             ("Distância do objeto p", fmt(self.p["p"], 1, "cm"))]
        if q is None:
            r += [("Distância da imagem p'", "infinita"), ("Natureza", "imagem imprópria (no infinito)")]
            return r
        nat = ["real" if q > 0 else "virtual", "invertida" if A < 0 else "direita",
               "maior" if abs(A) > 1.005 else ("menor" if abs(A) < 0.995 else "do mesmo tamanho")]
        r += [("Distância da imagem p'", fmt(q, 1, "cm")),
              ("Aumento A = −p'/p", fmt(A, 2)),
              ("Altura da imagem", fmt(A * self.p["o"], 1, "cm")),
              ("Natureza", ", ".join(nat))]
        return r


SIMS = [Corda, Interferencia, Refracao, Lentes]
