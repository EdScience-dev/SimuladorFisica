"""Eletromagnetismo: indução de Faraday-Lenz e gerador elétrico."""
import math

from nucleo.sim import Acao, Caixa, Escolha, Simulacao, Slider, fundo_padrao
from nucleo.tela import COR, conforme_tema, fmt, fmt_cient, misturar, rgba

from .eletricidade import desenhar_cargas, velocidade_px

AREA = "Eletromagnetismo"


# =====================================================================
class Inducao(Simulacao):
    id = "inducao"
    titulo = "Indução eletromagnética (Faraday-Lenz)"
    area = AREA
    resumo = ("Mova um ímã perto de uma bobina e veja surgir uma tensão induzida. Só há corrente "
              "quando o fluxo magnético varia.")
    grafico = {"series": [("Φ (mWb)", COR["teal"]), ("ε (V)", COR["ambar"], 2)], "janela": 8,
               "y_fixo": (0, 1), "y2_fixo": (-0.1, 0.1)}
    dica = "Arraste o ímã para dentro e para fora da bobina"
    teoria = r"""
<p>O <b>fluxo magnético</b> mede quanto campo atravessa uma espira de área $A$:</p>
$$\Phi = B\,A\cos\theta$$
<h3>Lei de Faraday</h3>
<p>Uma tensão (força eletromotriz) é induzida na bobina quando o fluxo <b>varia</b>. Com $N$ espiras:</p>
$$\varepsilon = -N\,\frac{\Delta\Phi}{\Delta t}$$
<p>Quanto mais rápido o ímã se move, maior a tensão. Ímã parado não induz nada, mesmo dentro da bobina.</p>
<h3>Lei de Lenz</h3>
<p>O sinal negativo indica que a corrente induzida cria um campo que se <b>opõe à variação</b> do
fluxo. Ao aproximar o polo norte, a face da bobina voltada para o ímã vira um polo norte e o repele;
ao afastá-lo, vira um polo sul e o atrai.</p>
<p class="nota">É assim que funcionam geradores, dínamos de bicicleta, transformadores e o
carregamento sem fio de celulares.</p>
"""
    desafios = (
        "Deixe o ímã parado dentro da bobina. Há tensão induzida? Por quê?",
        "Mova o ímã devagar e depois rápido. Como muda o pico de ε?",
        "Dobre o número de espiras. O que acontece com ε?",
        "Observe o polo que aparece na face da bobina ao aproximar e ao afastar o ímã. Isso concorda com a Lei de Lenz?",
        "No modo oscilante, compare os gráficos de Φ e ε. Onde ε é máximo: quando Φ é máximo ou quando Φ varia mais rápido?",
    )

    def parametros(self):
        return [
            Escolha("modo", "Movimento do ímã", [("mouse", "Arrastar com o mouse"),
                                                 ("oscila", "Oscilando sozinho"),
                                                 ("parado", "Parado")], reinicia=False),
            Slider("f", "Frequência da oscilação", 0.2, 3, 0.8, 0.1, "Hz", reinicia=False),
            Slider("N", "Número de espiras N", 1, 100, 20, 1, "", reinicia=False),
            Slider("B0", "Intensidade do ímã", 0.05, 0.5, 0.2, 0.01, "T", reinicia=False),
            Escolha("polo", "Polo voltado para a bobina", [("N", "Norte"), ("S", "Sul")], reinicia=False),
        ]

    RAIO = 0.06          # raio da bobina (m)
    A_EF = 0.10          # alcance efetivo do campo do ímã (m)
    R_BOBINA = 2.0       # resistência da bobina + galvanômetro (Ω)
    LARG = 1.6           # largura visível (m)
    IMA = 0.18           # comprimento do ímã (m)

    def reiniciar(self):
        self.xm = -0.45
        self.arrastando = False
        self.phi_ant = self.fluxo()
        self.eps = 0.0
        self.v_ima = 0.0
        self.xm_ant = self.xm
        self._avancou = False

    def fluxo(self):
        d = self.xm / self.A_EF
        sinal = 1 if self.p["polo"] == "N" else -1
        area = math.pi * self.RAIO ** 2
        return sinal * self.p["N"] * self.p["B0"] * area / (1 + d * d) ** 1.5

    def passo(self, dt):
        if dt <= 0:
            return
        if self.p["modo"] == "oscila" and not self.arrastando:
            self.xm = 0.45 * math.sin(2 * math.pi * self.p["f"] * (self.t + dt))
        phi = self.fluxo()
        bruto = -(phi - self.phi_ant) / dt
        v_bruta = (self.xm - self.xm_ant) / dt
        k = min(1.0, dt / 0.05)
        self.eps += (bruto - self.eps) * k
        self.v_ima += (v_bruta - self.v_ima) * k
        self.phi_ant = phi
        self.xm_ant = self.xm
        self._avancou = True

    def ao_mudar(self, nome):
        if nome in ("N", "B0", "polo"):
            self.phi_ant = self.fluxo()   # mudar o ímã "na mão" não conta como indução

    def escala_eps(self):
        return max(self.p["N"] * self.p["B0"] * math.pi * self.RAIO ** 2 * 8.6 * 2.0, 1e-6)

    def desenhar(self, tela):
        # quadro sem passo de tempo (pausado ou velocidade 0): o ímã arrastado agora não induz nada;
        # sem isso, ao continuar, todo o deslocamento cairia num único passo e ε daria um salto falso
        if not self._avancou:
            self.phi_ant = self.fluxo()
            self.xm_ant = self.xm
        self._avancou = False
        fundo_padrao(tela)
        W, H = tela.W, tela.H
        esc = W / self.LARG
        cx = W * 0.5
        ey = H * 0.36
        self._geo = (esc, cx, ey)
        c = tela.ctx
        ry = self.RAIO * esc * 1.6
        rx = ry * 0.32
        n_vis = max(1, min(int(self.p["N"]), 12))
        passo = min(9.0, 90.0 / n_vis)
        xs = [cx + (k - (n_vis - 1) / 2) * passo for k in range(n_vis)]

        # metade de trás das espiras
        c.beginPath()
        for x in xs:
            c.moveTo(x, ey - ry)
            c.ellipse(x, ey, rx, ry, 0, -math.pi / 2, math.pi / 2, True)
        c.strokeStyle = misturar(COR["ambar"], COR["fundo"], conforme_tema(0.55, 0.42))   # no claro, 0,55 some
        c.lineWidth = 2.5
        c.stroke()

        # ímã
        X = cx + self.xm * esc
        comp = self.IMA * esc
        alt = ry * 0.9
        norte_direita = self.p["polo"] == "N"
        cor_dir, cor_esq = (COR["vermelho"], COR["azul"]) if norte_direita else (COR["azul"], COR["vermelho"])
        tela.retangulo(X - comp / 2, ey - alt / 2, comp / 2, alt, cor_esq)
        tela.retangulo(X, ey - alt / 2, comp / 2, alt, cor_dir)
        tela.retangulo(X - comp / 2, ey - alt / 2, comp, alt, None, COR["texto"] if self.arrastando else COR["linha"], 2)
        tela.texto("N" if norte_direita else "S", X + comp / 4, ey, COR["fundo"], 18, "center", "middle", negrito=True)
        tela.texto("S" if norte_direita else "N", X - comp / 4, ey, COR["fundo"], 18, "center", "middle", negrito=True)

        # metade da frente das espiras, com o sentido da corrente
        c.beginPath()
        for x in xs:
            c.moveTo(x, ey + ry)
            c.ellipse(x, ey, rx, ry, 0, math.pi / 2, 3 * math.pi / 2 - 2 * math.pi, True)
        c.strokeStyle = COR["ambar"]
        c.lineWidth = 2.5
        c.stroke()
        intens = min(1.0, abs(self.eps) / self.escala_eps())
        if intens > 0.03:
            # opacidade mínima maior no claro: cor translúcida sobre o branco fica apagada demais
            a0, a1 = conforme_tema((0.4, 0.6), (0.55, 0.45))
            sobe = self.eps < 0   # dΦ/dt > 0 → corrente sobe na frente da bobina
            for x in (xs[0], xs[-1]):
                xa = x + rx
                y1, y2 = (ey + 22, ey - 22) if sobe else (ey - 22, ey + 22)
                tela.seta(xa + 10, y1, xa + 10, y2, rgba(COR["verde"], a0 + a1 * intens), 2.5, 9)
            esq, dir_ = ("N", "S") if self.eps < 0 else ("S", "N")
            for txt, xx in ((esq, xs[0] - rx - 22), (dir_, xs[-1] + rx + 22)):
                cor = COR["vermelho"] if txt == "N" else COR["azul"]
                tela.texto(txt, xx, ey - ry - 12, rgba(cor, a0 + a1 * intens), 18, "center", "middle", negrito=True)

        # fios até o galvanômetro
        gx, gy = cx, H * 0.80
        r_g = min(70.0, H * 0.14)
        tela.polilinha([(xs[0], ey + ry), (xs[0] - 30, ey + ry + 20), (gx - r_g - 30, gy), (gx - r_g, gy)],
                       COR["fraco"], 2)
        tela.polilinha([(xs[-1], ey + ry), (xs[-1] + 30, ey + ry + 20), (gx + r_g + 30, gy), (gx + r_g, gy)],
                       COR["fraco"], 2)
        # galvanômetro
        # no claro o mostrador (branco) quase some no fundo: a borda precisa ser mais escura
        tela.circulo(gx, gy, r_g, COR["superficie"], conforme_tema(COR["linha"], "#AEB7C3"), 2)
        for k in range(-5, 6):
            a = math.radians(-90 + k * 12)
            r1 = r_g * (0.72 if k % 5 else 0.62)
            tela.linha(gx + r1 * math.cos(a), gy + r1 * math.sin(a), gx + r_g * 0.85 * math.cos(a),
                       gy + r_g * 0.85 * math.sin(a), COR["fraco"], 1.5)
        frac = max(-1.0, min(1.0, self.eps / self.escala_eps()))
        a = math.radians(-90 + 60 * frac)
        tela.linha(gx, gy, gx + r_g * 0.8 * math.cos(a), gy + r_g * 0.8 * math.sin(a), COR["vermelho"], 2.5)
        tela.circulo(gx, gy, 4, COR["texto"])
        tela.texto("galvanômetro", gx, gy + r_g * 0.45, COR["fraco"], 11, "center", "middle", mono=True)
        tela.texto("0", gx, gy - r_g * 0.95, COR["fraco"], 11, "center", "bottom", mono=True)

        tela.texto(f"Φ = {fmt(self.fluxo() * 1e3, 2)} mWb", 16, 24, COR["teal"], 14, mono=True, negrito=True)
        tela.texto(f"ε = {fmt(self.eps, 3)} V", 16, 46, COR["ambar"], 14, mono=True, negrito=True)

    def ponteiro(self, tipo, x, y):
        if not hasattr(self, "_geo"):
            return
        esc, cx, ey = self._geo
        X = cx + self.xm * esc
        dentro = abs(x - X) < self.IMA * esc / 2 + 10 and abs(y - ey) < 50
        if tipo == "baixo" and dentro:
            self.arrastando = True
            self.cursor = "grabbing"
            self._dx = x - X
            if self.p["modo"] != "mouse":
                self.definir("modo", "mouse")
        elif tipo == "move":
            if self.arrastando:
                self.xm = max(-0.75, min(0.75, (x - self._dx - cx) / esc))
            else:
                self.cursor = "grab" if dentro else "default"
        elif tipo == "cima" and self.arrastando:
            self.arrastando = False
            self.cursor = "grab"

    def medidas(self):
        i = self.eps / self.R_BOBINA
        if abs(self.eps) < 1e-3:
            sentido = "sem corrente"
        else:
            sentido = "anti-horário" if self.eps < 0 else "horário"
            sentido += " (visto do lado esquerdo)"
        return [
            ("Posição do ímã", fmt(self.xm * 100, 1, "cm")),
            ("Velocidade do ímã", fmt(self.v_ima, 2, "m/s")),
            ("Fluxo total N·Φ", fmt(self.fluxo() * 1e3, 2, "mWb")),
            ("Tensão induzida ε", fmt(self.eps, 3, "V")),
            ("Corrente (R = 2 Ω)", fmt(i * 1e3, 1, "mA")),
            ("Sentido da corrente", sentido),
        ]

    def amostra(self):
        return (self.fluxo() * 1e3, self.eps)


# =====================================================================
class Gerador(Simulacao):
    id = "gerador"
    titulo = "Gerador elétrico (CA e CC)"
    area = AREA
    resumo = ("Uma bobina gira entre os polos de um ímã. O fluxo magnético varia o tempo todo e surge "
              "uma tensão alternada. Com um comutador, a corrente passa a ter sempre o mesmo sentido.")
    grafico = {"series": [("N·Φ (mWb)", COR["teal"]), ("U na lâmpada (V)", COR["ambar"], 2)], "janela": 4}
    teoria = r"""
<p>Um <b>gerador</b> transforma energia mecânica em energia elétrica. Uma bobina de $N$ espiras e área
$A$ gira com velocidade angular $\omega = 2\pi f$ dentro de um campo magnético uniforme $B$. O ângulo
entre o campo e a normal da espira é $\theta = \omega t$, então o fluxo varia o tempo todo:</p>
$$N\Phi = N\,B\,A\cos(\omega t)$$
<h3>Tensão induzida</h3>
<p>Pela lei de Faraday, $\varepsilon = -N\,\Delta\Phi/\Delta t$. Para a rotação uniforme:</p>
$$\varepsilon = N\,B\,A\,\omega\,\mathrm{sen}(\omega t) \qquad \varepsilon_{\text{máx}} = N\,B\,A\,\omega$$
<p>A tensão é <b>máxima</b> quando o plano da espira está paralelo ao campo (fluxo nulo, mas variando
mais rápido) e <b>zero</b> quando a espira está de frente para os polos (fluxo máximo).</p>
<h3>Corrente alternada (anéis coletores)</h3>
<p>Cada ponta da bobina fica ligada a um anel, e escovas fixas encostam nos anéis. A tensão troca de
sinal a cada meia volta. O valor <b>eficaz</b> (o que produz o mesmo aquecimento que uma tensão
contínua) é $\varepsilon_{ef} = \varepsilon_{\text{máx}}/\sqrt{2}$.</p>
<h3>Corrente contínua (comutador)</h3>
<p>O comutador é um anel partido em duas metades. A cada meia volta, ele troca qual ponta da bobina
toca cada escova, bem no instante em que $\varepsilon$ muda de sinal. A corrente na lâmpada passa a
ter sempre o mesmo sentido: é contínua, mas <b>pulsante</b>. Assim funcionam os dínamos antigos.</p>
<p class="nota">Usinas hidrelétricas, eólicas e termelétricas usam o mesmo princípio; muda só o que
faz a bobina (ou o ímã) girar. No Brasil, a rede elétrica é de 60 Hz. Aqui a resistência da bobina
foi desprezada e a lâmpada vale 10 Ω.</p>
"""
    desafios = (
        "Pause quando a espira estiver de frente para os polos (Φ máximo). Quanto vale ε nesse instante?",
        "Agora pause com a espira paralela ao campo (Φ = 0). E ε? Explique pela lei de Faraday.",
        "Dobre a frequência. O que acontece com εmáx e com o número de picos no gráfico?",
        "Calcule εmáx = N·B·A·ω com os valores atuais e confira nas medidas.",
        "Troque para comutador. O que muda no gráfico da tensão? E no movimento das cargas no fio?",
        "Um gerador de dois polos ligado à rede de 60 Hz dá quantas voltas por minuto?",
    )

    A_ESP = 0.20      # altura da espira (lados ativos), m
    B_ESP = 0.12      # largura da espira, m
    R_LAMP = 10.0     # resistência da lâmpada, Ω
    R_ANEL = 0.02     # raio dos anéis, m

    def parametros(self):
        return [
            Escolha("saida", "Ligação com o circuito externo", [
                ("ca", "Anéis coletores (corrente alternada)"),
                ("cc", "Comutador (corrente contínua pulsante)")], reinicia=False),
            Slider("f", "Frequência de rotação", 0.1, 3, 0.5, 0.1, "Hz", reinicia=False),
            Slider("N", "Número de espiras N", 1, 100, 50, 1, "", reinicia=False),
            Slider("B", "Campo magnético B", 0.05, 1, 0.3, 0.01, "T", reinicia=False),
            Caixa("vista", "Vista de cima (ângulo θ)", True),
        ]

    def reiniciar(self):
        self.theta = 0.0
        self.fase = 0.0

    def area_esp(self):
        return self.A_ESP * self.B_ESP

    def omega(self):
        return 2 * math.pi * self.p["f"]

    def eps_max(self):
        return self.p["N"] * self.p["B"] * self.area_esp() * self.omega()

    def fluxo(self):
        return self.p["N"] * self.p["B"] * self.area_esp() * math.cos(self.theta)

    def eps(self):
        return self.eps_max() * math.sin(self.theta)

    def tensao(self):
        """Tensão na lâmpada: ε com anéis; |ε| com comutador."""
        e = self.eps()
        return e if self.p["saida"] == "ca" else abs(e)

    def passo(self, dt):
        self.theta = (self.theta + self.omega() * dt) % (2 * math.pi)
        self.fase += velocidade_px(self.tensao()) * dt

    def desenhar(self, tela):
        fundo_padrao(tela)
        W, H = tela.W, tela.H
        ca = self.p["saida"] == "ca"
        Xl = W * 0.81                                  # coluna da lâmpada
        dxc = min(70.0, W * 0.12)
        Xc1, Xc2 = Xl - dxc, Xl + dxc
        estreito = W < 600
        esc = max(40.0, min((Xc1 - 28) / 0.37, (H - 80) / 0.36))   # 30 px embaixo para as leituras
        cx, cy = 14 + 0.185 * esc, 34 + 0.15 * esc

        def P(x, y, z):                                # projeção oblíqua: z (para o observador) desce à esquerda
            return cx + (x - 0.3 * z) * esc, cy - (y - 0.25 * z) * esc

        # ----- polos do ímã -----
        def caixa(x0, x1, cor, letra):
            y0, y1, z0, z1 = -0.11, 0.11, -0.07, 0.07
            lado = [P(x1, y0, z1), P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1)]
            topo = [P(x0, y1, z1), P(x1, y1, z1), P(x1, y1, z0), P(x0, y1, z0)]
            frente = [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)]
            # face lateral na sombra: no claro, misturar com o fundo a clarearia (e a caixa perderia o volume)
            sombra, f_sombra = conforme_tema((COR["fundo"], 0.45), (COR["texto"], 0.35))
            tela.polilinha(lado, COR["linha"], 1, True, misturar(cor, sombra, f_sombra))
            tela.polilinha(topo, COR["linha"], 1, True, misturar(cor, "#FFFFFF", 0.25))
            tela.polilinha(frente, COR["linha"], 1, True, cor)
            fx, fy = P((x0 + x1) / 2, 0, z1)
            tela.texto(letra, fx, fy, COR["fundo"], int(max(14, 0.05 * esc)), "center", "middle", negrito=True)

        caixa(-0.16, -0.09, COR["vermelho"], "N")
        caixa(0.09, 0.16, COR["azul"], "S")
        cor_campo = rgba(COR["teal"], conforme_tema(0.45, 0.65))   # no branco, 0,45 deixa as linhas de B fracas
        for y in (-0.07, -0.035, 0.0, 0.035, 0.07):
            (x1, y1), (x2, y2) = P(-0.07, y, 0), P(0.068, y, 0)
            tela.seta(x1, y1, x2, y2, cor_campo, 1.4, 7)
        bx, by = P(-0.07, 0.07, 0)
        tela.texto("B", bx - 4, by, COR["teal"], 14, "right", "middle", negrito=True, fundo=rgba(COR["fundo"], 0.85))

        # ----- eixo e seta de rotação -----
        (ex1, ey1), (ex2, ey2) = P(0, 0.13, 0), P(0, -0.18, 0)
        tela.linha(ex1, ey1, ex2, ey2, "#5A6270", 5)
        rot = [P(0.045 * math.cos(a), 0.135, 0.045 * math.sin(a)) for a in [-0.3 + 0.1 * k for k in range(26)]]
        tela.polilinha(rot[:-1], COR["texto"], 1.6)
        tela.seta(rot[-3][0], rot[-3][1], rot[-1][0], rot[-1][1], COR["texto"], 1.6, 8)
        tela.texto("ω", rot[0][0] + 8, rot[0][1], COR["texto"], 14, "left", "middle", negrito=True)

        # ----- espira (normal n = (cos θ, 0, sen θ)) -----
        th = self.theta
        hb, ha, d = self.B_ESP / 2, self.A_ESP / 2, 0.01
        wx, wz = -math.sin(th), math.cos(th)

        def Q(s, y):
            return P(s * wx, y, s * wz)

        quadro = [Q(-hb, -ha), Q(-hb, ha), Q(hb, ha), Q(hb, -ha)]
        tela.polilinha(quadro, None, 1, True, rgba(COR["teal"], 0.06 + 0.22 * abs(math.cos(th))))
        r = self.R_ANEL
        y_aneis = (-0.135, -0.165) if ca else (-0.15, -0.15)
        cor_fio = COR["ambar"]
        for s, ya in ((d, y_aneis[0]), (-d, y_aneis[1])):
            (lx1, ly1), (lx2, ly2) = Q(s, -ha), Q(s, ya)
            tela.linha(lx1, ly1, lx2, ly2, cor_fio, 2)
        tela.polilinha([Q(-d, -ha), Q(-hb, -ha), Q(-hb, ha), Q(hb, ha), Q(hb, -ha), Q(d, -ha)], cor_fio, 3.5)
        perto = hb if wz >= 0 else -hb                 # lado mais próximo do observador, mais forte
        (px1, py1), (px2, py2) = Q(perto, ha), Q(perto, -ha)
        # destaque = mais contraste com o fundo: mais claro no escuro, mais escuro no claro
        realce, f_realce = conforme_tema(("#FFFFFF", 0.3), ("#000000", 0.2))
        tela.linha(px1, py1, px2, py2, misturar(cor_fio, realce, f_realce), 4.5)

        em = self.eps_max()
        e = self.eps()
        k = abs(e) / em if em > 0 else 0.0
        if k > 0.08:
            a0, a1 = conforme_tema((0.35, 0.65), (0.5, 0.5))   # mais opaca no claro
            for s in (hb, -hb):
                desce = (e > 0) == (s > 0)             # ε > 0: corrente desce no lado +w e sobe no −w
                fora = 12 if Q(s, 0)[0] >= cx else -12
                (sx1, sy1), (sx2, sy2) = Q(s, 0.04 if desce else -0.04), Q(s, -0.04 if desce else 0.04)
                tela.seta(sx1 + fora, sy1, sx2 + fora, sy2, rgba(COR["verde"], a0 + a1 * k), 2.5, 9)

        # ----- anéis / comutador e escovas -----
        def anel(y, a0, a1, cor, larg=5):
            n = max(4, int((a1 - a0) / 0.2))
            pts = [P(r * math.cos(a0 + (a1 - a0) * j / n), y, r * math.sin(a0 + (a1 - a0) * j / n))
                   for j in range(n + 1)]
            tela.polilinha(pts, cor, larg)

        # cobre um pouco mais escuro no claro, para o anel (e a metade clara do comutador) não sumir no branco
        cobre, cobre2 = conforme_tema(("#C7834A", "#E0A36E"), ("#B87338", "#D6955A"))
        if ca:
            for y in y_aneis:
                anel(y, 0, 2 * math.pi, cobre)
        else:
            g = 0.22
            anel(y_aneis[0], th - math.pi + g, th - g, cobre)
            anel(y_aneis[0], th + g, th + math.pi - g, cobre2)
        Xdir = P(r, 0, 0)[0] + 3
        Xesq = P(-r, 0, 0)[0] - 3
        Y1, Y2 = P(0, y_aneis[0], 0)[1], P(0, y_aneis[1], 0)[1]
        escova = "#5A6270"
        tela.retangulo(Xdir, Y1 - 4, 14, 8, escova)
        if ca:
            tela.retangulo(Xdir, Y2 - 4, 14, 8, escova)
        else:
            tela.retangulo(Xesq - 14, Y1 - 4, 14, 8, escova)

        # ----- circuito externo e lâmpada -----
        R = min(24.0, dxc * 0.5)
        # a lâmpada fica acima do nível das escovas; a vista de cima encolhe se faltar altura
        s_ins = max(48.0, min(96.0, 2 * dxc + 16, Y1 - 50 - 2.45 * R))
        Yl = (8 + s_ins + 16 + 10 + R) if self.p["vista"] else max(30 + R, min(H * 0.16, Y1 - 30 - 1.45 * R))
        Yterm = Yl + R * 1.45
        XtL, XtR = Xl - R * 0.5, Xl + R * 0.5
        if ca:
            caminho = [(Xdir + 14, Y1), (Xc1, Y1), (Xc1, Yterm), (XtL, Yterm), (XtR, Yterm), (Xc2, Yterm),
                       (Xc2, Y2), (Xdir + 14, Y2)]
        else:
            # com o comutador, a corrente sai sempre pela escova da esquerda
            Ybot = cy + 0.20 * esc
            Xrota = Xesq - 14 - 0.02 * esc
            caminho = [(Xesq - 14, Y1), (Xrota, Y1), (Xrota, Ybot), (Xc2, Ybot), (Xc2, Yterm), (XtR, Yterm),
                       (XtL, Yterm), (Xc1, Yterm), (Xc1, Y1), (Xdir + 14, Y1)]
        tela.polilinha(caminho, COR["fraco"], 2)
        U = self.tensao()
        desenhar_cargas(tela, caminho, self.fase, COR["ambar"], 24)

        brilho = min(1.0, abs(U) / 4.0)
        # no claro: vidro apagado claro (cinza-escuro pesaria no branco), luz mais saturada e halo mais
        # opaco (o amarelo pálido some no fundo branco), filamento aceso alaranjado para aparecer no vidro
        halo, ganho, vidro0, vidro1, fil1 = conforme_tema(("#FFD27A", 1.0, "#3A3F48", "#FFE7A8", "#FFF4D6"),
                                                          ("#FFB52E", 1.5, "#E3E7ED", "#FFDA6B", "#D96A00"))
        if brilho > 0.02:
            for fator, alfa in ((2.6, 0.10), (1.9, 0.18), (1.35, 0.30)):
                tela.circulo(Xl, Yl, R * (1 + (fator - 1) * brilho), rgba(halo, alfa * ganho * brilho))
        tela.circulo(Xl, Yl, R, rgba(misturar(vidro0, vidro1, brilho), 0.92), COR["fraco"], 1.5)
        tela.polilinha([(Xl - R * 0.4, Yl + R * 0.8), (Xl - R * 0.3, Yl), (Xl - R * 0.15, Yl - R * 0.3), (Xl, Yl),
                        (Xl + R * 0.15, Yl - R * 0.3), (Xl + R * 0.3, Yl), (Xl + R * 0.4, Yl + R * 0.8)],
                       misturar(COR["fraco"], fil1, brilho), 1.5)
        tela.retangulo(Xl - R * 0.5, Yl + R * 0.8, R, Yterm - Yl - R * 0.8 + 3, "#6B7280", COR["linha"], 1)

        if self.p["vista"]:
            self._vista_de_cima(tela, Xl - s_ins / 2, 8, s_ins, th)

        if estreito:
            modo = "CA: anéis coletores" if ca else "CC: comutador"
        else:
            modo = "anéis coletores → corrente alternada" if ca else "comutador → corrente contínua pulsante"
        tela.texto(modo, 16, 22, COR["fraco"], 12, mono=True)
        # faixa de leituras embaixo: bobina à esquerda, lâmpada à direita
        yb = H - 13
        esq = f"ε = {fmt(e, 2)} V" if estreito else f"ε = {fmt(e, 2)} V    N·Φ = {fmt(self.fluxo() * 1e3, 1)} mWb"
        tela.texto(esq, 16, yb, COR["ambar"], 13, mono=True, negrito=True)
        i_ma = fmt(U / self.R_LAMP * 1e3, 0)
        dir_ = f"U = {fmt(U, 2)} V" if estreito else f"lâmpada 10 Ω:  U = {fmt(U, 2)} V   i = {i_ma} mA"
        tela.texto(dir_, W - 14, yb, COR["texto"], 13, "right", mono=True)

    def _vista_de_cima(self, tela, x0, y0, s, th):
        tela.retangulo(x0, y0, s, s + 16, rgba(COR["superficie"], 0.94), COR["linha"], 1, raio=3)
        ix, iy, r = x0 + s / 2, y0 + 8 + s / 2, (s - 16) * 0.36
        tela.retangulo(x0 + 3, iy - r, 5, 2 * r, COR["vermelho"])
        tela.retangulo(x0 + s - 8, iy - r, 5, 2 * r, COR["azul"])
        for dy in (-0.7, 0.0, 0.7):
            tela.seta(x0 + 11, iy + dy * r, x0 + s - 11, iy + dy * r, rgba(COR["teal"], conforme_tema(0.4, 0.6)),
                      1.1, 5)
        # vista de cima: x para a direita, z (para o observador) para baixo
        tela.linha(ix + r * math.sin(th), iy - r * math.cos(th), ix - r * math.sin(th), iy + r * math.cos(th),
                   COR["ambar"], 3.5)
        nx, ny = math.cos(th), math.sin(th)
        tela.seta(ix, iy, ix + r * 1.05 * nx, iy + r * 1.05 * ny, COR["texto"], 1.8, 7)
        # rótulo ao lado da seta (perpendicular), para não encostar no texto do ângulo
        tela.texto("n", ix + r * 0.6 * nx - 9 * ny, iy + r * 0.6 * ny + 9 * nx, COR["texto"], 11, "center",
                   "middle", mono=True, negrito=True)
        tela.texto("vista de cima", ix, y0 + 9, COR["fraco"], 10, "center", "middle", mono=True)
        tela.texto(f"θ = {fmt(math.degrees(th), 0, '°')}", ix, y0 + s + 7, COR["texto"], 11, "center", "middle", mono=True)

    def medidas(self):
        em = self.eps_max()
        U = self.tensao()
        ca = self.p["saida"] == "ca"
        r = [("Ângulo θ = ω·t", fmt(math.degrees(self.theta), 0, "°")),
             ("Velocidade angular ω = 2πf", fmt(self.omega(), 2, "rad/s")),
             ("Área da espira A", fmt(self.area_esp() * 1e4, 0, "cm²")),
             ("Fluxo total N·B·A·cos θ", fmt(self.fluxo() * 1e3, 1, "mWb")),
             ("Tensão induzida ε", fmt(self.eps(), 3, "V")),
             ("#Valores característicos", ""),
             ("ε máxima = N·B·A·ω", fmt(em, 3, "V"))]
        if ca:
            r.append(("ε eficaz = εmáx/√2", fmt(em / math.sqrt(2), 3, "V")))
        else:
            r.append(("U média = 2·εmáx/π", fmt(2 * em / math.pi, 3, "V")))
        r += [("Período T = 1/f", fmt(1 / self.p["f"], 2, "s")),
              ("#Na lâmpada (R = 10 Ω)", ""),
              ("Tensão U", fmt(U, 3, "V")),
              ("Corrente i", fmt(U / self.R_LAMP * 1e3, 1, "mA")),
              ("Potência P = U²/R", fmt(U * U / self.R_LAMP * 1e3, 1, "mW")),
              ("Sentido da corrente", "troca a cada meia volta" if ca else "sempre o mesmo")]
        return r

    def amostra(self):
        return (self.fluxo() * 1e3, self.tensao())


SIMS = [Inducao, Gerador]
