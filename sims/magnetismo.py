"""Magnetismo: ímãs e bússolas, campo de correntes (Oersted), força em fios e em cargas."""
import math
import random

from nucleo.sim import Acao, Caixa, Escolha, Simulacao, Slider, fundo_padrao
from nucleo.tela import COR, conforme_tema, fmt, fmt_cient, misturar, rgba

from .eletricidade import desenhar_cargas, velocidade_px

AREA = "Magnetismo"
MU0 = 4e-7 * math.pi
K_FIO = 2e-7         # μ0 / 2π
B_TERRA = 23e-6      # campo da Terra no Brasil (ordem de grandeza), em T
E_CARGA = 1.602e-19
U_MASSA = 1.661e-27


# ---------------------------------------------------------------- utilidades de desenho
def desenhar_bussolas(tela, lista, L=10.0, w=2.6):
    """Agulhas de bússola: lista de (X, Y, ux, uy), com (ux, uy) unitário na tela. Ponta vermelha = norte."""
    c = tela.ctx
    # metade sul: cinza claro no fundo escuro; no claro, um cinza médio (o claro sumiria no branco)
    for cor, sinal in ((COR["vermelho"], 1), (conforme_tema("#C9CED6", "#858F9F"), -1)):
        c.beginPath()
        for X, Y, ux, uy in lista:
            c.moveTo(X + sinal * ux * L, Y + sinal * uy * L)
            c.lineTo(X - uy * w, Y + ux * w)
            c.lineTo(X + uy * w, Y - ux * w)
            c.closePath()
        c.fillStyle = cor
        c.fill()


def bussola_de_teste(tela, X, Y, bx, by, texto):
    """Bússola maior que acompanha o ponteiro do mouse, com o valor do campo."""
    b = math.hypot(bx, by)
    tela.circulo(X, Y, 19, rgba(COR["fundo"], 0.85), COR["texto"], 1.5)
    if b > 0:
        desenhar_bussolas(tela, [(X, Y, bx / b, -by / b)], 15, 4.5)
    tela.circulo(X, Y, 2.5, COR["texto"])
    direita = X < tela.W - 200
    tela.texto(texto, X + (26 if direita else -26), Y - 14, COR["texto"], 12, "left" if direita else "right",
               "bottom", mono=True, fundo=rgba(COR["fundo"], 0.85))


def simbolos_b(tela, x0, y0, x1, y1, sinal, cor, passo=40, r=6):
    """Grade de ⊙ (sinal > 0, campo saindo da tela) ou ⊗ (sinal < 0, entrando)."""
    if sinal == 0:
        return
    centros = []
    y = y0 + passo / 2
    while y < y1:
        x = x0 + passo / 2
        while x < x1:
            centros.append((x, y))
            x += passo
        y += passo
    c = tela.ctx
    c.beginPath()
    for x, y in centros:
        c.moveTo(x + r, y)
        c.arc(x, y, r, 0, 2 * math.pi)
        if sinal < 0:
            d = r * 0.65
            c.moveTo(x - d, y - d)
            c.lineTo(x + d, y + d)
            c.moveTo(x - d, y + d)
            c.lineTo(x + d, y - d)
    c.strokeStyle = cor
    c.lineWidth = 1.3
    c.stroke()
    if sinal > 0:
        c.beginPath()
        for x, y in centros:
            c.moveTo(x + r * 0.3, y)
            c.arc(x, y, r * 0.3, 0, 2 * math.pi)
        c.fillStyle = cor
        c.fill()


def simbolo_fio(tela, X, Y, sinal, r=10, destaque=False):
    """Fio perpendicular à tela: ⊙ corrente saindo, ⊗ corrente entrando."""
    tela.circulo(X, Y, r + 4, rgba(COR["ambar"], 0.2))
    tela.circulo(X, Y, r, COR["sup2"], COR["texto"] if destaque else COR["ambar"], 2)
    if sinal > 0:
        tela.circulo(X, Y, r * 0.3, COR["ambar"])
    else:
        d = r * 0.6
        tela.linha(X - d, Y - d, X + d, Y + d, COR["ambar"], 2)
        tela.linha(X - d, Y + d, X + d, Y - d, COR["ambar"], 2)


# =====================================================================
class Imas(Simulacao):
    id = "imas"
    titulo = "Ímãs, linhas de campo e bússolas"
    area = AREA
    resumo = ("Todo ímã tem polo norte e polo sul. Arraste ímãs, veja as linhas de campo, a limalha de "
              "ferro e as bússolas, e descubra por que a bússola aponta para o norte.")
    dica = "Arraste os ímãs · passe o mouse para usar a bússola de teste"
    teoria = r"""
<p>Um ímã cria ao seu redor um <b>campo magnético</b> $\vec B$, medido em tesla (T). As linhas de
campo saem do <b>polo norte</b> e chegam ao <b>polo sul</b>. Por dentro do ímã elas continuam do sul
para o norte: as linhas magnéticas são sempre <b>fechadas</b>.</p>
<h3>Interação entre polos</h3>
<p>Polos de mesmo nome se <b>repelem</b>; polos de nomes diferentes se <b>atraem</b>. A força cai
rapidamente com a distância.</p>
<h3>Bússola</h3>
<p>A agulha é um pequeno ímã que se alinha ao campo: o seu polo norte (vermelho) aponta no
sentido de $\vec B$, tangente às linhas de campo. A limalha de ferro faz o mesmo: cada grão vira um
pequeno ímã e se alinha.</p>
<h3>Inseparabilidade dos polos</h3>
<p>Partindo um ímã ao meio, não se obtém um polo isolado: cada pedaço vira um ímã completo, com norte
e sul.</p>
<p class="nota">A Terra se comporta como um grande ímã. O norte da bússola aponta para o norte
geográfico porque ali existe um polo <b>sul magnético</b>. Os polos magnéticos e geográficos não
coincidem (cerca de 11° de diferença).</p>
"""
    desafios = (
        "Ligue a limalha de ferro. Onde ela fica mais concentrada e alinhada? O que isso indica sobre o campo?",
        "Passe a bússola de teste em volta de um ímã. Perto do polo norte do ímã, para onde aponta o norte da agulha?",
        "Ponha dois ímãs frente a frente e inverta um deles. Quando há atração e quando há repulsão?",
        "Aproxime os ímãs à metade da distância. A força apenas dobra ou aumenta muito mais?",
        "No ímã em U, como ficam as linhas entre os polos? Por que esse formato é usado em motores e alto-falantes?",
        "No modo Terra, o norte da bússola aponta para qual polo magnético?",
    )

    def parametros(self):
        return [
            Escolha("config", "Configuração", [
                ("um", "Um ímã em barra"),
                ("atracao", "Dois ímãs: polos diferentes frente a frente"),
                ("repulsao", "Dois ímãs: polos iguais frente a frente"),
                ("u", "Ímã em U (ferradura)"),
                ("terra", "A Terra como um grande ímã")]),
            Slider("intens", "Intensidade dos ímãs", 0.2, 2.0, 1.0, 0.1, "×", reinicia=False),
            Caixa("linhas", "Linhas de campo", True),
            Caixa("limalha", "Limalha de ferro", False),
            Caixa("bussolas", "Bússolas espalhadas", False),
            Caixa("forcas", "Força entre os ímãs", True),
            Acao("inverter", "Inverter o último ímã tocado (troca N e S)"),
            Acao("girar", "Girar 90° o último ímã tocado"),
        ]

    VISTA = 0.4      # metros na menor dimensão do palco
    KP = 5e-6        # "carga" de cada polo (T·m²): B ≈ 50 mT a 1 cm do polo
    R_TERRA = 0.11

    def reiniciar(self):
        c = self.p["config"]
        if c == "um":
            self.imas = [["barra", 0.0, 0.0, 0.0]]
        elif c == "atracao":
            self.imas = [["barra", -0.09, 0.0, 0.0], ["barra", 0.09, 0.0, 0.0]]
        elif c == "repulsao":
            self.imas = [["barra", -0.09, 0.0, 0.0], ["barra", 0.09, 0.0, math.pi]]
        elif c == "u":
            self.imas = [["u", 0.0, -0.03, math.pi / 2]]
        else:
            self.imas = [["terra", 0.0, 0.0, -math.pi / 2 + math.radians(11)]]
        self.ultimo = 0
        self.arrastando = None
        self.mouse = None
        self._chave = None
        self._camada = None

    def acao(self, nome):
        if not self.imas:
            return
        k = min(self.ultimo, len(self.imas) - 1)
        if nome == "inverter":
            self.imas[k][3] += math.pi
        elif nome == "girar":
            self.imas[k][3] += math.pi / 2

    # ----- física (modelo de polos: cada polo cria B = KP / r², radial) -----
    def polos(self, m):
        tipo, x, y, a = m
        ux, uy = math.cos(a), math.sin(a)
        q = self.KP * self.p["intens"]
        if tipo == "barra":
            d = 0.045
            return [(x + ux * d, y + uy * d, q), (x - ux * d, y - uy * d, -q)]
        if tipo == "u":
            vx, vy = -uy, ux
            tx, ty = x + ux * 0.045, y + uy * 0.045
            return [(tx + vx * 0.03, ty + vy * 0.03, q), (tx - vx * 0.03, ty - vy * 0.03, -q)]
        d = 0.03
        return [(x + ux * d, y + uy * d, 2 * q), (x - ux * d, y - uy * d, -2 * q)]

    def todos_polos(self, ignorar=None):
        return [p for k, m in enumerate(self.imas) if k != ignorar for p in self.polos(m)]

    @staticmethod
    def campo_de(polos, x, y):
        bx = by = 0.0
        for px, py, q in polos:
            dx, dy = x - px, y - py
            r2 = dx * dx + dy * dy
            if r2 < 4e-6:
                r2 = 4e-6
            f = q / (r2 * math.sqrt(r2))
            bx += f * dx
            by += f * dy
        return bx, by

    def dentro(self, x, y, folga=0.0, imas=None):
        for tipo, mx, my, a in (self.imas if imas is None else imas):
            dx, dy = x - mx, y - my
            if tipo == "terra":
                if dx * dx + dy * dy < (self.R_TERRA + folga) ** 2:
                    return True
                continue
            lx = dx * math.cos(a) + dy * math.sin(a)
            ly = -dx * math.sin(a) + dy * math.cos(a)
            if tipo == "barra" and abs(lx) < 0.06 + folga and abs(ly) < 0.016 + folga:
                return True
            if tipo == "u":
                braco = -0.025 - folga < lx < 0.065 + folga and 0.017 - folga < abs(ly) < 0.043 + folga
                base = -0.045 - folga < lx < -0.02 + folga and abs(ly) < 0.043 + folga
                if braco or base:
                    return True
        return False

    def forca(self, k):
        """Força (N) sobre o ímã k devida aos outros. Polo q (T·m²) ↔ q·4π/μ0 (A·m)."""
        outros = self.todos_polos(ignorar=k)
        fx = fy = 0.0
        for px, py, q in self.polos(self.imas[k]):
            bx, by = self.campo_de(outros, px, py)
            fx += q * 4 * math.pi / MU0 * bx
            fy += q * 4 * math.pi / MU0 * by
        return fx, fy

    # ----- camada estática (linhas, limalha, bússolas) -----
    def _linhas(self, xm, ym):
        """Linhas que saem dos polos norte; e, traçadas de trás para frente, as que chegam aos polos
        sul vindas de fora da tela (sem elas, o lado do sul ficaria vazio)."""
        polos = self.todos_polos()
        rapido = self.arrastando is not None          # enquanto arrasta, traçado mais grosseiro
        ds = 0.008 if rapido else 0.004
        raio_fim = 0.007 if rapido else 0.005
        passos = 230 if rapido else 450
        linhas = []
        for sentido in (1, -1):
            alvos = [p for p in polos if p[2] * sentido < 0]
            for px, py, q in polos:
                if q * sentido <= 0:
                    continue
                n = 18 if abs(q) > self.KP * self.p["intens"] * 1.5 else 14
                for k in range(n):
                    ang = 2 * math.pi * (k + 0.5) / n
                    x, y = px + 0.006 * math.cos(ang), py + 0.006 * math.sin(ang)
                    pts = [(px, py), (x, y)]
                    chegou = False
                    for _ in range(passos):
                        bx, by = self.campo_de(polos, x, y)
                        b = math.hypot(bx, by) * sentido
                        if b == 0:
                            break
                        mx_, my_ = x + bx / b * ds / 2, y + by / b * ds / 2
                        bx, by = self.campo_de(polos, mx_, my_)
                        b = math.hypot(bx, by) * sentido
                        if b == 0:
                            break
                        x += bx / b * ds
                        y += by / b * ds
                        pts.append((x, y))
                        if abs(x) > xm + 0.05 or abs(y) > ym + 0.05:
                            break
                        fim = next((s for s in alvos if (x - s[0]) ** 2 + (y - s[1]) ** 2 < raio_fim ** 2), None)
                        if fim:
                            pts.append((fim[0], fim[1]))
                            chegou = True
                            break
                    if sentido > 0:
                        linhas.append(pts)
                    elif not chegou:                   # as que ligam N a S já foram traçadas
                        linhas.append(pts[::-1])
        return linhas

    def _montar_camada(self, tela, esc, ox, oy, xm, ym):
        cam = tela.nova_camada()
        cam.limpar()
        cam.grade(40)
        polos = self.todos_polos()
        W, H = tela.W, tela.H
        if self.p["limalha"]:
            rnd = random.Random(11)
            grupos = [[], [], []]
            for _ in range(int(W * H / 330)):
                X, Y = rnd.uniform(0, W), rnd.uniform(0, H)
                x, y = (X - ox) / esc, (oy - Y) / esc
                if self.dentro(x, y, 0.004):
                    continue
                bx, by = self.campo_de(polos, x, y)
                b = math.hypot(bx, by)
                if b == 0:
                    continue
                nivel = math.log10(max(b, 1e-6) / 1e-5) / 3.5
                g = 0 if nivel < 0.35 else (1 if nivel < 0.7 else 2)
                grupos[g].append((X, Y, bx / b * 4, -by / b * 4))
            c = cam.ctx
            grao = conforme_tema("#B9C0CB", "#2E3540")      # limalha: grãos claros no escuro, escuros no claro
            for g, alfa in zip(grupos, (0.3, 0.55, 0.85)):
                c.beginPath()
                for X, Y, dx, dy in g:
                    c.moveTo(X - dx, Y - dy)
                    c.lineTo(X + dx, Y + dy)
                c.strokeStyle = rgba(grao, alfa)
                c.lineWidth = 1.4
                c.stroke()
        if self.p["linhas"]:
            cor_linha = rgba(COR["teal"], conforme_tema(0.6, 0.75))   # no branco, um pouco mais opaca
            for pts in self._linhas(xm, ym):
                px = [(ox + x * esc, oy - y * esc) for x, y in pts]
                cam.polilinha(px, cor_linha, 1.3)
                if len(px) > 12:
                    m = len(px) // 2
                    cam.seta(px[m - 1][0], px[m - 1][1], px[m + 1][0], px[m + 1][1], rgba(COR["teal"], 0.9), 1.3, 8)
        if self.p["bussolas"]:
            lista = []
            passo = 34
            Y = passo / 2
            while Y < H:
                X = passo / 2
                while X < W:
                    x, y = (X - ox) / esc, (oy - Y) / esc
                    if not self.dentro(x, y, 0.008):
                        bx, by = self.campo_de(polos, x, y)
                        b = math.hypot(bx, by)
                        if b > 0:
                            lista.append((X, Y, bx / b, -by / b))
                    X += passo
                Y += passo
            desenhar_bussolas(cam, lista)
        return cam

    # ----- desenho -----
    def _desenhar_ima(self, tela, m, esc, ox, oy, destaque):
        tipo, x, y, a = m
        X, Y = ox + x * esc, oy - y * esc
        borda = COR["texto"] if destaque else COR["linha"]
        if tipo == "barra":
            L, w = 0.12 * esc, 0.032 * esc
            tela.salvar()
            tela.transladar(X, Y)
            tela.rotacionar(-a)
            tela.retangulo(-L / 2, -w / 2, L / 2, w, COR["azul"])
            tela.retangulo(0, -w / 2, L / 2, w, COR["vermelho"])
            tela.retangulo(-L / 2, -w / 2, L, w, None, borda, 2)
            tela.restaurar()
            ux, uy = math.cos(a), math.sin(a)         # letras sempre em pé, mesmo com o ímã girado
            for letra, s in (("N", 1), ("S", -1)):
                tela.texto(letra, X + s * ux * L / 4, Y - s * uy * L / 4 + 1, COR["fundo"], int(w * 0.6),
                           "center", "middle", negrito=True)
        elif tipo == "u":
            tela.salvar()
            tela.transladar(X, Y)
            tela.rotacionar(-a)
            e = 0.026 * esc
            c = tela.ctx
            c.beginPath()
            c.moveTo(0.065 * esc, -0.03 * esc)
            c.lineTo(-0.032 * esc, -0.03 * esc)
            c.lineTo(-0.032 * esc, 0.03 * esc)
            c.lineTo(0.065 * esc, 0.03 * esc)
            c.strokeStyle = "#7C8595"
            c.lineWidth = e
            c.lineJoin = "miter"
            c.stroke()
            # pontas coloridas (local: +y da tela = −v do mundo, por isso o norte fica em y negativo)
            tela.retangulo(0.035 * esc, -0.03 * esc - e / 2, 0.03 * esc, e, COR["vermelho"])
            tela.retangulo(0.035 * esc, 0.03 * esc - e / 2, 0.03 * esc, e, COR["azul"])
            if destaque:
                tela.circulo(0.0, 0.0, 0.055 * esc, None, rgba(COR["texto"], 0.5), 1)
            tela.restaurar()
            ux, uy = math.cos(a), math.sin(a)
            vx, vy = -uy, ux                            # norte em +v, sul em −v (ver polos())
            for letra, s in (("N", 1), ("S", -1)):
                px, py = ux * 0.05 + s * vx * 0.03, uy * 0.05 + s * vy * 0.03
                tela.texto(letra, X + px * esc, Y - py * esc + 1, COR["fundo"], int(e * 0.6), "center", "middle",
                           negrito=True)
        else:
            R = self.R_TERRA * esc
            # oceano: azul-petróleo escuro no tema escuro; azul-claro translúcido no claro
            tela.circulo(X, Y, R, conforme_tema(rgba("#2D6A8E", 0.55), rgba("#5B9BD5", 0.22)), COR["azul"], 2)
            tela.linha(X - R, Y, X + R, Y, rgba(COR["texto"], 0.3), 1, (5, 5))
            tela.linha(X, Y - R - 24, X, Y + R + 24, rgba(COR["texto"], 0.6), 1.5)
            tela.texto("Norte geográfico", X, Y - R - 28, COR["texto"], 12, "center", "bottom", negrito=True)
            tela.texto("Sul geográfico", X, Y + R + 28, COR["texto"], 12, "center", "top", negrito=True)
            ux, uy = math.cos(a), math.sin(a)
            d = 0.045 * esc
            tela.linha(X - ux * d, Y + uy * d, X + ux * d, Y - uy * d, rgba(COR["texto"], 0.5), 6)
            selo = conforme_tema(None, rgba(COR["fundo"], 0.75))   # no claro, fundo claro sob o rótulo (contraste)
            tela.texto("N mag.", X + ux * d * 1.6, Y - uy * d * 1.6, COR["vermelho"], 11, "center", "middle",
                       mono=True, negrito=True, fundo=selo)
            tela.texto("S mag.", X - ux * d * 1.6, Y + uy * d * 1.6, COR["azul"], 11, "center", "middle",
                       mono=True, negrito=True, fundo=selo)

    def desenhar(self, tela):
        W, H = tela.W, tela.H
        esc = min(W, H) / self.VISTA
        ox, oy = W / 2, H / 2
        xm, ym = W / 2 / esc, H / 2 / esc
        self._geo = (esc, ox, oy)
        chave = (tuple(tuple(m) for m in self.imas), W, H, self.p["intens"], self.p["linhas"],
                 self.p["limalha"], self.p["bussolas"])
        if chave != self._chave:
            self._camada = self._montar_camada(tela, esc, ox, oy, xm, ym)
            self._chave = chave
        if self._camada is not None and self._camada.canvas is not None:
            tela.desenhar_camada(self._camada)
        else:
            fundo_padrao(tela)

        for k, m in enumerate(self.imas):
            self._desenhar_ima(tela, m, esc, ox, oy, k == self.ultimo and len(self.imas) > 1)

        if self.p["forcas"] and len(self.imas) > 1:
            for k, m in enumerate(self.imas):
                fx, fy = self.forca(k)
                f = math.hypot(fx, fy)
                if f > 1e-4:
                    L = min(110.0, 28 + 1200 * f)
                    # a seta sai da borda do ímã, na direção da força, para não ficar escondida no corpo
                    ux, uy = fx / f, fy / f
                    t = 0.0
                    while t < 0.2 and self.dentro(m[1] + ux * t, m[2] + uy * t, 0.003, [m]):
                        t += 0.003
                    X, Y = ox + (m[1] + ux * t) * esc, oy - (m[2] + uy * t) * esc
                    # se outro ímã está no caminho, a seta para antes da metade da distância até ele:
                    # não entra no outro ímã (o contorno cobriria as letras S/N) e, na atração, as duas
                    # setas ficam cada uma na sua metade do espaço, sem se sobrepor
                    outros = [o for o in self.imas if o is not m]
                    s, s_max = 0.0, 2 * L + 8
                    while s < s_max and not self.dentro(m[1] + ux * (t + s / esc), m[2] + uy * (t + s / esc),
                                                        0.0, outros):
                        s += 2.0
                    if s < s_max:
                        L = max(12.0, s / 2 - 4)
                    X2, Y2 = X + ux * L, Y - uy * L
                    tela.linha(X, Y, X2, Y2, COR["fundo"], 8)
                    tela.seta(X, Y, X2, Y2, COR["verde"], 3, 11, rotulo="F")

        if self.mouse and self.arrastando is None:
            mx, my = self.mouse
            x, y = (mx - ox) / esc, (oy - my) / esc
            if not self.dentro(x, y):
                bx, by = self.campo_de(self.todos_polos(), x, y)
                bussola_de_teste(tela, mx, my, bx, by, f"B = {fmt_cient(math.hypot(bx, by) * 1e3, 3)} mT")
        tela.linha(W - 20 - 0.05 * esc, 22, W - 20, 22, COR["fraco"], 2)
        tela.texto("5 cm", W - 20 - 0.025 * esc, 16, COR["fraco"], 11, "center", "bottom", mono=True)

    def ponteiro(self, tipo, x, y):
        if not hasattr(self, "_geo"):
            return
        esc, ox, oy = self._geo
        wx, wy = (x - ox) / esc, (oy - y) / esc
        if tipo == "baixo":
            for k in range(len(self.imas) - 1, -1, -1):
                m = self.imas[k]
                antes = self.imas
                self.imas = [m]
                acertou = self.dentro(wx, wy, 0.008)
                self.imas = antes
                if acertou:
                    self.arrastando = (k, wx - m[1], wy - m[2])
                    self.ultimo = k
                    self.cursor = "grabbing"
                    return
        elif tipo == "move":
            self.mouse = (x, y)
            if self.arrastando is not None:
                k, dx, dy = self.arrastando
                self.imas[k][1], self.imas[k][2] = wx - dx, wy - dy
            else:
                self.cursor = "grab" if self.dentro(wx, wy, 0.008) else "crosshair"
        elif tipo == "cima" and self.arrastando is not None:
            self.arrastando = None
            self.cursor = "grab"

    def medidas(self):
        r = [("Ímãs no palco", str(len(self.imas)))]
        if len(self.imas) > 1:
            fx, fy = self.forca(0)
            dx, dy = self.imas[1][1] - self.imas[0][1], self.imas[1][2] - self.imas[0][2]
            tipo = "atração" if fx * dx + fy * dy > 0 else "repulsão"
            r += [("#Entre os ímãs", ""),
                  ("Força em cada ímã", fmt_cient(math.hypot(fx, fy), 3, "N")),
                  ("Tipo de interação", tipo),
                  ("Distância entre os centros", fmt(math.hypot(dx, dy) * 100, 1, "cm"))]
        if self.mouse and hasattr(self, "_geo"):
            esc, ox, oy = self._geo
            x, y = (self.mouse[0] - ox) / esc, (oy - self.mouse[1]) / esc
            bx, by = self.campo_de(self.todos_polos(), x, y)
            b = math.hypot(bx, by)
            r += [("#Na bússola de teste", ""),
                  ("Campo B", fmt_cient(b * 1e3, 3, "mT")),
                  ("Direção de B", fmt(math.degrees(math.atan2(by, bx)), 0, "°"))]
            if self.p["config"] != "terra":
                r.append(("Comparado ao campo da Terra", fmt_cient(b / B_TERRA, 2, "×")))
        return r


# =====================================================================
class CampoCorrentes(Simulacao):
    id = "campo_corrente"
    titulo = "Campo magnético de correntes (Oersted)"
    area = AREA
    resumo = ("Em 1820, Oersted viu uma bússola desviar perto de um fio com corrente. Veja o campo de "
              "um fio, de dois fios, de uma espira e de um solenoide.")
    dica = "Arraste os fios · clique para adicionar · solte fora do palco para remover"
    teoria = r"""
<p>Toda corrente elétrica cria um campo magnético ao seu redor. Esta foi a descoberta de
<b>Oersted</b> (1820) que uniu a eletricidade e o magnetismo.</p>
<h3>Fio retilíneo longo</h3>
<p>As linhas de campo são circunferências centradas no fio. A intensidade a uma distância $d$:</p>
$$B = \frac{\mu_0\, i}{2\pi\, d} \qquad \mu_0 = 4\pi\times10^{-7}\ \mathrm{T\,m/A}$$
<p>O sentido é dado pela <b>regra da mão direita</b>: o polegar aponta no sentido da corrente e os
dedos se curvam no sentido das linhas de campo. Aqui, ⊙ é corrente saindo da tela (campo
anti-horário) e ⊗ é corrente entrando (campo horário).</p>
<h3>Espira circular (no centro)</h3>
$$B = \frac{\mu_0\, i}{2R}$$
<h3>Solenoide</h3>
<p>Muitas espiras enfileiradas criam um campo quase <b>uniforme</b> no interior, como o de um ímã em
barra, com polo norte em uma ponta e sul na outra:</p>
$$B = \mu_0\, n\, i \qquad n = \frac{N}{\ell}\ \text{(espiras por metro)}$$
<p class="nota">Nas vistas em corte da espira e do solenoide, cada fio é tratado como um fio
retilíneo longo, então os valores são aproximados. As linhas foram desenhadas com espaçamento
proporcional ao campo: onde elas se apertam, B é maior. Ligue o campo da Terra para refazer o experimento de Oersted: longe do fio
as bússolas apontam para o norte; perto dele, seguem o campo do fio.</p>
"""
    desafios = (
        "Com um fio, meça B a 1 cm, 2 cm e 4 cm. Como B varia com a distância? Confira com μ0·i/(2π·d).",
        "Ligue o campo da Terra. A que distância do fio o campo da corrente fica igual ao da Terra?",
        "Dois fios com correntes no mesmo sentido: o que acontece com o campo no ponto entre eles? E com correntes opostas?",
        "No solenoide, compare o campo dentro e fora. Qual ponta é o polo norte? Inverta a corrente e veja.",
        "Monte o seu: adicione vários fios lado a lado com a mesma corrente. O que você construiu?",
    )

    def parametros(self):
        return [
            Escolha("config", "Configuração", [
                ("fio", "Um fio retilíneo"), ("mesmo", "Dois fios, correntes no mesmo sentido"),
                ("opostos", "Dois fios, correntes opostas"), ("espira", "Espira circular (vista em corte)"),
                ("solenoide", "Solenoide (vista em corte)"), ("vazio", "Vazio (monte o seu)")]),
            Slider("i", "Corrente em cada fio", 0.5, 20, 5, 0.5, "A", reinicia=False),
            Escolha("clique", "Clique no palco para…", [("sai", "adicionar fio ⊙ (corrente saindo)"),
                                                        ("entra", "adicionar fio ⊗ (corrente entrando)")],
                    reinicia=False),
            Caixa("linhas", "Linhas de campo", True),
            Caixa("bussolas", "Bússolas espalhadas", True),
            Caixa("terra", "Somar o campo da Terra (23 µT para cima = norte)", False),
            Acao("inverter", "Inverter o sentido de todas as correntes"),
        ]

    VISTA = 0.3

    def reiniciar(self):
        c = self.p["config"]
        if c == "fio":
            self.fios = [[0.0, 0.0, 1]]
        elif c == "mesmo":
            self.fios = [[-0.04, 0.0, 1], [0.04, 0.0, 1]]
        elif c == "opostos":
            self.fios = [[-0.04, 0.0, 1], [0.04, 0.0, -1]]
        elif c == "espira":
            self.fios = [[0.0, 0.05, 1], [0.0, -0.05, -1]]
        elif c == "solenoide":
            self.fios = [[-0.08 + 0.02 * k, 0.035, 1] for k in range(9)] + \
                        [[-0.08 + 0.02 * k, -0.035, -1] for k in range(9)]
        else:
            self.fios = []
        self.arrastando = None
        self.mouse = None
        self._chave = None
        self._camada = None

    def acao(self, nome):
        if nome == "inverter":
            for f in self.fios:
                f[2] = -f[2]

    def campo(self, x, y):
        k = K_FIO * self.p["i"]
        bx = by = 0.0
        for fx, fy, s in self.fios:
            dx, dy = x - fx, y - fy
            r2 = dx * dx + dy * dy
            if r2 < 4e-6:
                r2 = 4e-6
            bx -= s * k * dy / r2
            by += s * k * dx / r2
        if self.p["terra"]:
            by += B_TERRA
        return bx, by

    def _contornos(self, cam, esc, ox, oy):
        """Linhas de campo = curvas de nível do potencial vetor A_z = −(μ0/2π)·Σ i·ln r (− B_Terra·x)."""
        W, H = cam.W, cam.H
        g = 11.0 if self.arrastando is not None else 7.0     # grade mais grossa enquanto arrasta
        nx, ny = int(W / g) + 2, int(H / g) + 2
        xs = [(i * g - ox) / esc for i in range(nx)]
        k = K_FIO * self.p["i"]
        A = []
        for j in range(ny):
            y = (oy - j * g) / esc
            linha = [-B_TERRA * x for x in xs] if self.p["terra"] else [0.0] * nx
            for fx, fy, s in self.fios:
                cte, dy2 = -s * k * 0.5, (y - fy) ** 2
                for i, x in enumerate(xs):
                    linha[i] += cte * math.log(max((x - fx) ** 2 + dy2, 1e-8))
            A.append(linha)
        # mesmo espaçamento ΔA em toda a tela: linhas mais juntas = campo mais forte.
        # Com muitos fios (solenoide) o campo soma, então espaça mais para não virar um borrão.
        delta = k * 0.45 * max(1.0, len(self.fios) / 8)
        if self.p["terra"]:
            delta = max(delta, B_TERRA * 0.012)
        c = cam.ctx
        c.beginPath()
        for j in range(ny - 1):
            la, lb = A[j], A[j + 1]
            for i in range(nx - 1):
                a, b, cc, d = la[i], la[i + 1], lb[i + 1], lb[i]
                lo, hi = min(a, b, cc, d), max(a, b, cc, d)
                k0, k1 = math.ceil(lo / delta), math.floor(hi / delta)
                if k1 < k0 or k1 - k0 > 3:
                    continue
                x0, y0 = i * g, j * g
                for k in range(k0, k1 + 1):
                    L = k * delta
                    pts = []
                    if (a - L) * (b - L) < 0:
                        pts.append((x0 + (L - a) / (b - a) * g, y0))
                    if (b - L) * (cc - L) < 0:
                        pts.append((x0 + g, y0 + (L - b) / (cc - b) * g))
                    if (d - L) * (cc - L) < 0:
                        pts.append((x0 + (L - d) / (cc - d) * g, y0 + g))
                    if (a - L) * (d - L) < 0:
                        pts.append((x0, y0 + (L - a) / (d - a) * g))
                    for p1, p2 in zip(pts[::2], pts[1::2]):
                        c.moveTo(p1[0], p1[1])
                        c.lineTo(p2[0], p2[1])
        c.strokeStyle = rgba(COR["teal"], conforme_tema(0.6, 0.75))
        c.lineWidth = 1.3
        c.stroke()

    def _montar_camada(self, tela, esc, ox, oy):
        cam = tela.nova_camada()
        cam.limpar()
        cam.grade(40)
        if self.p["linhas"] and (self.fios or self.p["terra"]):
            self._contornos(cam, esc, ox, oy)
        if self.p["bussolas"] and (self.fios or self.p["terra"]):
            lista = []
            passo = 42
            Y = passo / 2
            while Y < tela.H:
                X = passo / 2
                while X < tela.W:
                    x, y = (X - ox) / esc, (oy - Y) / esc
                    if all((x - f[0]) ** 2 + (y - f[1]) ** 2 > (16 / esc) ** 2 for f in self.fios):
                        bx, by = self.campo(x, y)
                        b = math.hypot(bx, by)
                        if b > 0:
                            lista.append((X, Y, bx / b, -by / b))
                    X += passo
                Y += passo
            desenhar_bussolas(cam, lista)
        return cam

    def desenhar(self, tela):
        W, H = tela.W, tela.H
        esc = min(W, H) / self.VISTA
        ox, oy = W / 2, H / 2
        self._geo = (esc, ox, oy)
        chave = (tuple(tuple(f) for f in self.fios), W, H, self.p["i"], self.p["linhas"], self.p["bussolas"],
                 self.p["terra"])
        if chave != self._chave:
            self._camada = self._montar_camada(tela, esc, ox, oy)
            self._chave = chave
        if self._camada is not None and self._camada.canvas is not None:
            tela.desenhar_camada(self._camada)
        else:
            fundo_padrao(tela)

        cfg = self.p["config"]
        if cfg == "espira" and len(self.fios) == 2:
            (x1, y1, _), (x2, y2, _) = self.fios[:2]
            mx, my = ox + (x1 + x2) / 2 * esc, oy - (y1 + y2) / 2 * esc
            ry = math.hypot(x2 - x1, y2 - y1) * esc / 2
            c = tela.ctx
            c.beginPath()
            c.ellipse(mx, my, ry * 0.28, ry, math.atan2(-(y2 - y1), x2 - x1) - math.pi / 2, 0, 2 * math.pi)
            c.strokeStyle = rgba(COR["ambar"], conforme_tema(0.45, 0.6))
            c.lineWidth = 2
            c.stroke()
        if cfg == "solenoide" and self.fios:
            xs = [f[0] for f in self.fios]
            x0, x1 = ox + (min(xs) - 0.012) * esc, ox + (max(xs) + 0.012) * esc
            tela.retangulo(x0, oy - 0.05 * esc, x1 - x0, 0.1 * esc, None,
                           rgba(COR["ambar"], conforme_tema(0.35, 0.5)), 1.5)
            bx, _ = self.campo(0.0, 0.0)
            if abs(bx) > 0:
                norte_dir = bx > 0
                for txt, xx, al in (("N" if norte_dir else "S", x1 + 14, "left"),
                                    ("S" if norte_dir else "N", x0 - 14, "right")):
                    tela.texto(txt, xx, oy, COR["vermelho"] if txt == "N" else COR["azul"], 22, al, "middle",
                               negrito=True)

        for f in self.fios:
            simbolo_fio(tela, ox + f[0] * esc, oy - f[1] * esc, f[2], 9, f is self.arrastando)

        if self.mouse and self.arrastando is None:
            mx, my = self.mouse
            bx, by = self.campo((mx - ox) / esc, (oy - my) / esc)
            bussola_de_teste(tela, mx, my, bx, by, f"B = {fmt_cient(math.hypot(bx, by) * 1e6, 3)} µT")
        tela.retangulo(W - 28 - 0.05 * esc, 4, 0.05 * esc + 16, 24, rgba(COR["fundo"], 0.85))
        tela.linha(W - 20 - 0.05 * esc, 22, W - 20, 22, COR["fraco"], 2)
        tela.texto("5 cm", W - 20 - 0.025 * esc, 16, COR["fraco"], 11, "center", "bottom", mono=True)
        tela.texto(f"i = {fmt(self.p['i'], 1)} A", 14, 24, COR["ambar"], 14, mono=True, negrito=True,
                   fundo=rgba(COR["fundo"], 0.85))

    def ponteiro(self, tipo, x, y):
        if not hasattr(self, "_geo"):
            return
        esc, ox, oy = self._geo
        wx, wy = (x - ox) / esc, (oy - y) / esc
        if tipo == "baixo":
            perto = min(self.fios, key=lambda f: (f[0] - wx) ** 2 + (f[1] - wy) ** 2, default=None)
            if perto is not None and math.hypot(perto[0] - wx, perto[1] - wy) * esc < 15:
                self.arrastando = perto
                self.cursor = "grabbing"
                return
            self.fios.append([wx, wy, 1 if self.p["clique"] == "sai" else -1])
        elif tipo == "move":
            self.mouse = (x, y)
            if self.arrastando is not None:
                self.arrastando[0], self.arrastando[1] = wx, wy
            else:
                perto = any(math.hypot(f[0] - wx, f[1] - wy) * esc < 15 for f in self.fios)
                self.cursor = "grab" if perto else "crosshair"
        elif tipo == "cima" and self.arrastando is not None:
            if x < 0 or y < 0 or x > 2 * ox or y > 2 * oy:
                self.fios = [f for f in self.fios if f is not self.arrastando]
            self.arrastando = None
            self.cursor = "grab"

    def medidas(self):
        i = self.p["i"]
        r = [("Corrente em cada fio", fmt(i, 1, "A")),
             ("Fios no palco", str(len(self.fios)))]
        if self.p["config"] == "solenoide" and len(self.fios) == 18:
            bx, by = self.campo(0.0, 0.0)
            r += [("#Solenoide", ""),
                  ("Espiras por metro n", "50"),
                  ("B ideal μ0·n·i (muito longo)", fmt(MU0 * 50 * i * 1e6, 0, "µT")),
                  ("B simulado no centro", fmt(math.hypot(bx, by) * 1e6, 0, "µT"))]
        if self.mouse and hasattr(self, "_geo"):
            esc, ox, oy = self._geo
            x, y = (self.mouse[0] - ox) / esc, (oy - self.mouse[1]) / esc
            bx, by = self.campo(x, y)
            b = math.hypot(bx, by)
            r += [("#Na bússola de teste", ""),
                  ("Campo B", fmt_cient(b * 1e6, 3, "µT")),
                  ("Direção de B", fmt(math.degrees(math.atan2(by, bx)), 0, "°")),
                  ("Comparado ao campo da Terra", fmt_cient(b / B_TERRA, 2, "×"))]
            if self.fios:
                d = min(math.hypot(x - f[0], y - f[1]) for f in self.fios)
                r += [("Distância ao fio mais próximo", fmt(d * 100, 2, "cm")),
                      ("Um fio isolado: μ0·i/(2π·d)", fmt_cient(K_FIO * i / max(d, 1e-6) * 1e6, 3, "µT"))]
        return r


# =====================================================================
class ForcaFio(Simulacao):
    id = "forca_fio"
    titulo = "Força magnética sobre um fio (trilhos)"
    area = AREA
    resumo = ("Uma barra metálica fecha o circuito sobre dois trilhos, dentro de um campo magnético. "
              "A corrente na barra sofre a força F = B·i·L e a barra começa a andar.")
    grafico = {"series": [("v (m/s)", COR["teal"]), ("x (m)", COR["ambar"])], "janela": None}
    teoria = r"""
<p>Um fio com corrente dentro de um campo magnético sofre uma força. Para um trecho reto de
comprimento $L$, perpendicular ao campo:</p>
$$F = B\,i\,L$$
<p>Em geral, $F = B\,i\,L\,\mathrm{sen}\,\theta$, onde $\theta$ é o ângulo entre o fio e o campo.</p>
<h3>Direção e sentido</h3>
<p>A força é perpendicular ao fio e ao campo. Use a <b>regra da mão direita espalmada</b> ("regra
do tapa"): polegar no sentido da corrente, os outros dedos no sentido de $\vec B$; a força sai da
palma da mão.</p>
<p>É a mesma força de Lorentz que age em cada carga em movimento dentro do fio, somada sobre todas
elas.</p>
<p class="nota">Este é o princípio do <b>motor elétrico</b>, do alto-falante e do canhão de trilhos
(railgun). ⊗ = campo entrando na tela; ⊙ = campo saindo.</p>
"""
    desafios = (
        "Inverta a bateria. O que acontece com a força? E se você inverter o campo B?",
        "E se inverter a bateria e o campo ao mesmo tempo?",
        "Dobre a corrente. A aceleração dobra? (Cuidado com o atrito.)",
        "Com atrito, existe uma corrente mínima para a barra começar a andar? Calcule e teste: B·i·L = μ·m·g.",
        "Confira o sentido da força com a regra da mão direita espalmada.",
    )

    def parametros(self):
        return [
            Slider("B", "Campo B (negativo = entrando ⊗)", -1, 1, -0.3, 0.01, "T", reinicia=False),
            Slider("i", "Corrente", 0, 20, 2, 0.5, "A", reinicia=False),
            Slider("L", "Distância entre os trilhos L", 0.05, 0.3, 0.15, 0.01, "m"),
            Slider("m", "Massa da barra", 0.01, 0.5, 0.1, 0.01, "kg"),
            Slider("mu", "Atrito barra-trilho μ", 0, 0.5, 0.05, 0.01, "", reinicia=False),
            Caixa("regra", "Mostrar a regra da mão (i, B, F)", True),
            Acao("inverter", "Inverter a bateria (sentido da corrente)"),
        ]

    XMAX = 1.5
    X0 = 0.15
    G = 9.8

    def reiniciar(self):
        self.x = self.X0
        self.v = 0.0
        self.fase = 0.0
        if not hasattr(self, "sentido"):
            self.sentido = 1

    def acao(self, nome):
        if nome == "inverter":
            self.sentido = -self.sentido

    def forca_mag(self):
        """Força na direção x. Corrente na barra: para baixo (−y) se sentido = +1."""
        return -self.sentido * self.p["i"] * self.p["L"] * self.p["B"]

    def atrito_max(self):
        return self.p["mu"] * self.p["m"] * self.G

    def aceleracao(self):
        F, fat, m = self.forca_mag(), self.atrito_max(), self.p["m"]
        if self.v == 0:
            if abs(F) <= fat:
                return 0.0
            return (F - math.copysign(fat, F)) / m
        return (F - math.copysign(fat, self.v)) / m

    def passo(self, dt):
        self.fase += self.sentido * velocidade_px(self.p["i"]) * dt
        a = self.aceleracao()
        v_novo = self.v + a * dt
        if self.v != 0 and v_novo * self.v < 0:
            v_novo = 0.0          # o atrito para a barra; não a empurra para trás
        self.v = v_novo
        self.x += self.v * dt
        if self.x <= 0.02:
            self.x, self.v = 0.02, 0.0
        if self.x >= self.XMAX:
            self.x = self.XMAX
            self.terminou = True

    def desenhar(self, tela):
        fundo_padrao(tela)
        W, H = tela.W, tela.H
        L = self.p["L"]
        esc = min((W - 50) / (self.XMAX + 0.25), (H - 120) / 0.42)
        ox, oy = 30 + 0.15 * esc, H / 2 + 24
        X = lambda x: ox + x * esc
        Y = lambda y: oy - y * esc
        B = self.p["B"]
        simbolos_b(tela, X(0), Y(L / 2 + 0.07), X(self.XMAX), Y(-L / 2 - 0.07),
                   1 if B > 0 else (-1 if B < 0 else 0),
                   rgba(COR["teal"], conforme_tema(0.2 + 0.5 * abs(B), 0.3 + 0.6 * abs(B))), 38)
        yt, yb = Y(L / 2), Y(-L / 2)
        # trilhos
        for yy in (yt, yb):
            tela.linha(X(0), yy, X(self.XMAX + 0.05), yy, "#8A94A6", 5)
        # bateria e fios
        xb = X(-0.09)
        tela.linha(xb, yt, X(0), yt, COR["fraco"], 2)
        tela.linha(xb, yb, X(0), yb, COR["fraco"], 2)
        ym = (yt + yb) / 2
        tela.linha(xb, yt, xb, ym - 8, COR["fraco"], 2)
        tela.linha(xb, ym + 8, xb, yb, COR["fraco"], 2)
        s = self.sentido
        tela.linha(xb - 16, ym - 8 * s, xb + 16, ym - 8 * s, COR["texto"], 3)
        tela.linha(xb - 9, ym + 8 * s, xb + 9, ym + 8 * s, COR["texto"], 5)
        tela.texto("+", xb - 22, ym - 14 * s, COR["vermelho"], 14, "right", "middle", negrito=True)
        tela.texto("−", xb - 22, ym + 14 * s, COR["azul"], 14, "right", "middle", negrito=True)
        # barra
        xr = X(self.x)
        tela.retangulo(xr - 6, yt - 10, 12, yb - yt + 20, "#C7834A", conforme_tema("#F0B27A", "#A8642E"), 1.5,
                       raio=3)                                  # barra de cobre (borda escura no tema claro)
        caminho = [(xb, yt), (xr, yt), (xr, yb), (xb, yb)]
        desenhar_cargas(tela, caminho, self.fase, COR["ambar"], 22)
        # seta da corrente na barra (do lado oposto ao da força)
        F = self.forca_mag()
        lado_i = -1 if F > 0 else 1
        y1, y2 = (yt + 12, yb - 12) if s > 0 else (yb - 12, yt + 12)
        if self.p["i"] > 0:
            tela.seta(xr + lado_i * 18, y1, xr + lado_i * 18, y2, COR["ambar"], 2, 9)
            tela.texto("i", xr + lado_i * 27, ym, COR["ambar"], 14, "left" if lado_i > 0 else "right", "middle",
                       negrito=True)
        # força
        if abs(F) > 1e-6:
            Lf = 25 + min(120.0, 300 * abs(F))
            Lf = max(14.0, min(Lf, (W - 8 - xr) if F > 0 else (xr - 8)))     # não sai do palco
            tela.seta(xr, ym, xr + math.copysign(Lf, F), ym, COR["verde"], 4, 12)
            xt = min(max(xr + math.copysign(Lf / 2 + 8, F), 60.0), W - 60.0)
            tela.texto(f"F = {fmt(abs(F), 3)} N", xt, yt - 14, COR["verde"], 13,
                       "center", "bottom", mono=True, negrito=True, fundo=rgba(COR["fundo"], 0.7))
        # régua de x
        for xm in (0.0, 0.5, 1.0, 1.5):
            tela.linha(X(xm), yb + 14, X(xm), yb + 20, COR["fraco"], 1)
            tela.texto(fmt(xm, 1), X(xm), yb + 24, COR["fraco"], 10, "center", "top", mono=True)
        estreito = W < 600
        sentido_b = ("⊗" if B < 0 else ("⊙" if B > 0 else ""))
        if not estreito and B != 0:
            sentido_b += " entrando na tela" if B < 0 else " saindo da tela"
        tela.texto(f"B = {fmt(abs(B), 2)} T {sentido_b}", 14, 24, COR["teal"], 13, mono=True, negrito=True)
        if self.p["regra"]:
            if estreito:
                self._regra(tela, W - 112, 8, 104, 92, F, 0.8)
            else:
                self._regra(tela, W - 150, 12, 136, 112, F)

    def _regra(self, tela, x, y, w, h, F, k=1.0):
        tela.retangulo(x, y, w, h, rgba(COR["superficie"], 0.92), COR["linha"], 1, raio=3)
        cx, cy = x + w / 2, y + h / 2 + 6
        s = self.sentido
        tela.seta(cx, cy, cx, cy + 34 * k * s, COR["ambar"], 2.5, 8, rotulo="i")
        B = self.p["B"]
        if B != 0:
            simbolo = 1 if B > 0 else -1
            tela.circulo(cx, cy, 8, COR["fundo"], COR["teal"], 2)
            if simbolo > 0:
                tela.circulo(cx, cy, 2.5, COR["teal"])
            else:
                tela.linha(cx - 5, cy - 5, cx + 5, cy + 5, COR["teal"], 2)
                tela.linha(cx - 5, cy + 5, cx + 5, cy - 5, COR["teal"], 2)
            tela.texto("B", cx - 14, cy - 10, COR["teal"], 13, "right", "middle", negrito=True)
        if abs(F) > 1e-9:
            tela.seta(cx, cy, cx + math.copysign(40 * k, F), cy, COR["verde"], 2.5, 8, rotulo="F")
        tela.texto("mão direita" if k < 1 else "regra da mão direita", cx, y + 12, COR["fraco"], 10, "center",
                   "middle", mono=True)

    def medidas(self):
        F = self.forca_mag()
        fat = self.atrito_max()
        if self.v == 0:
            fat_atual = min(abs(F), fat)
        else:
            fat_atual = fat
        return [
            ("Força magnética F = B·i·L", fmt(abs(F), 4, "N")),
            ("Sentido da força", "→ direita" if F > 0 else ("← esquerda" if F < 0 else "—")),
            ("Atrito máximo μ·m·g", fmt(fat, 4, "N")),
            ("Atrito atual", fmt(fat_atual, 4, "N")),
            ("Corrente mínima para andar", fmt(fat / max(abs(self.p["B"]) * self.p["L"], 1e-9), 2, "A")
             if self.p["B"] != 0 else "—"),
            ("#Movimento", ""),
            ("Aceleração", fmt(self.aceleracao(), 3, "m/s²")),
            ("Velocidade", fmt(self.v, 3, "m/s")),
            ("Posição x", fmt(self.x, 3, "m")),
        ]

    def amostra(self):
        return (self.v, self.x)


# =====================================================================
class FiosParalelos(Simulacao):
    id = "fios_paralelos"
    titulo = "Força entre fios paralelos"
    area = AREA
    resumo = ("Dois fios com corrente se atraem ou se repelem: cada um está dentro do campo magnético "
              "do outro. Foi com esse efeito que o ampère foi definido.")
    teoria = r"""
<p>O fio 1 cria um campo magnético no lugar onde está o fio 2:</p>
$$B_1 = \frac{\mu_0\, i_1}{2\pi\, d}$$
<p>O fio 2, com corrente $i_2$, sofre a força $F = B_1\, i_2\, L$. Então, por metro de fio:</p>
$$\frac{F}{L} = \frac{\mu_0\, i_1\, i_2}{2\pi\, d}$$
<h3>Atração ou repulsão</h3>
<p>Correntes no <b>mesmo sentido</b> se <b>atraem</b>; correntes em <b>sentidos opostos</b> se
<b>repelem</b> (o contrário das cargas elétricas!).</p>
<h3>Ação e reação</h3>
<p>A força do fio 1 no fio 2 tem o mesmo módulo e sentido oposto à do fio 2 no fio 1, mesmo que as
correntes sejam diferentes (3ª lei de Newton).</p>
<p class="nota">Até 2019, o ampère era definido assim: a corrente que, em dois fios paralelos
separados por 1 m, produz uma força de $2\times10^{-7}$ N por metro. A curvatura dos fios no desenho
é exagerada para ficar visível.</p>
"""
    desafios = (
        "Com as correntes no mesmo sentido, os fios se atraem ou se repelem? E com sentidos opostos?",
        "Dobre só i1. A força no fio 2 dobra? E a força no fio 1?",
        "Reduza a distância pela metade. O que acontece com a força?",
        "Calcule a força por metro entre dois fios a 1 m com 1 A cada. Compare com a antiga definição do ampère.",
        "Observe os símbolos do campo do fio 1: de que lado do fio 1 o campo entra na tela?",
    )

    def parametros(self):
        return [
            Slider("i1", "Corrente no fio 1 (+ para cima)", -20, 20, 10, 0.5, "A", reinicia=False),
            Slider("i2", "Corrente no fio 2 (+ para cima)", -20, 20, 10, 0.5, "A", reinicia=False),
            Slider("d", "Distância entre os fios", 1, 20, 5, 0.5, "cm", reinicia=False),
            Caixa("campo", "Mostrar o campo do fio 1", True),
        ]

    def reiniciar(self):
        self.curva = 0.0
        self.f1 = 0.0
        self.f2 = 0.0

    def forca_por_metro(self):
        return K_FIO * self.p["i1"] * self.p["i2"] / (self.p["d"] / 100)

    def passo(self, dt):
        fpm = self.forca_por_metro()            # > 0: atração
        gap_px = getattr(self, "_gap", 200.0)
        limite = min(38.0, gap_px / 2 - 8) if fpm > 0 else 38.0
        alvo = -math.copysign(1, fpm) * max(0.0, limite) * math.tanh(abs(fpm) / 3e-4) if fpm else 0.0
        self.curva += (alvo - self.curva) * min(1.0, dt * 3)
        self.f1 -= velocidade_px(self.p["i1"]) * dt
        self.f2 -= velocidade_px(self.p["i2"]) * dt

    def desenhar(self, tela):
        fundo_padrao(tela)
        W, H = tela.W, tela.H
        d = self.p["d"] / 100
        esc = W * 0.42 / 0.2
        cx = W / 2
        x1, x2 = cx - d / 2 * esc, cx + d / 2 * esc
        self._gap = x2 - x1
        topo, base = 60, H - 40
        meio, meia = (topo + base) / 2, (base - topo) / 2
        i1, i2 = self.p["i1"], self.p["i2"]

        if self.p["campo"] and i1 != 0:
            s1 = 1 if i1 > 0 else -1
            for xc in (x1 - 70, x1 - 32, (x1 + x2) / 2, x2 + 30, x2 + 70):
                if abs(xc - x1) < 14 or abs(xc - x2) < 14 or xc < 10 or xc > W - 10:
                    continue
                dist = abs(xc - x1) / esc
                sinal = -s1 if xc > x1 else s1          # corrente para cima: ⊗ à direita, ⊙ à esquerda
                intens = min(1.0, (abs(i1) * K_FIO / max(dist, 1e-3)) / 1e-4)
                simbolos_b(tela, xc - 20, topo + 10, xc + 20, base - 10, sinal,
                           rgba(COR["teal"], conforme_tema(0.2, 0.3) + 0.6 * intens), 40, 3 + 4 * intens)

        borda_borne = conforme_tema(COR["linha"], "#8A94A6")   # no claro, a borda da linha sumiria no branco

        def fio(x0, desloc, fase, i, nome, lado):
            pts = []
            for k in range(25):
                y = topo + (base - topo) * k / 24
                pts.append((x0 + desloc * (1 - ((y - meio) / meia) ** 2), y))
            tela.polilinha(pts, "#C7834A", 4)
            for yy in (topo, base):
                tela.retangulo(x0 - 12, yy - (8 if yy == topo else 0), 24, 8, COR["sup2"], borda_borne, 1)
            if i != 0:
                desenhar_cargas(tela, pts, fase, COR["ambar"], 26)
            seta = "↑" if i > 0 else ("↓" if i < 0 else "")
            tela.texto(f"{nome} = {fmt(abs(i), 1)} A {seta}", x0 + lado * 16, topo - 4,
                       COR["ambar"], 13, "left" if lado > 0 else "right", "bottom", mono=True, negrito=True)
            return pts[12]

        m1 = fio(x1, -self.curva, self.f1, i1, "i1", -1)
        m2 = fio(x2, self.curva, self.f2, i2, "i2", 1)

        fpm = self.forca_por_metro()
        if abs(fpm) > 1e-9:
            L = 22 + min(60.0, 60 * math.tanh(abs(fpm) / 3e-4))
            s = 1 if fpm > 0 else -1                 # atração: forças apontam uma para a outra
            # setas do lado de fora de cada fio, para não se cruzarem no meio
            for (mx, my), lado in ((m1, -1), (m2, 1)):
                xi, xo = mx + lado * 9, mx + lado * (9 + L)
                a, b = (xo, xi) if s > 0 else (xi, xo)
                tela.linha(a, my, b, my, COR["fundo"], 11)
                tela.seta(a, my, b, my, COR["verde"], 3.5, 11)
                tela.texto("F", (xi + xo) / 2, my - 10, COR["verde"], 14, "center", "bottom", negrito=True,
                           fundo=rgba(COR["fundo"], 0.8))
            tela.texto("ATRAÇÃO" if fpm > 0 else "REPULSÃO", 14, 24, COR["verde"], 14, mono=True, negrito=True)
        tela.texto(f"d = {fmt(self.p['d'], 1)} cm", cx, base + 22, COR["fraco"], 12, "center", "middle", mono=True)
        tela.texto("(curvatura exagerada)", W - 14, 24, COR["fraco"], 11, "right", mono=True)

    def medidas(self):
        i1, i2, d = self.p["i1"], self.p["i2"], self.p["d"] / 100
        fpm = self.forca_por_metro()
        tipo = "atração" if fpm > 0 else ("repulsão" if fpm < 0 else "nenhuma")
        return [
            ("Campo do fio 1 no fio 2", fmt(K_FIO * abs(i1) / d * 1e6, 2, "µT")),
            ("Campo do fio 2 no fio 1", fmt(K_FIO * abs(i2) / d * 1e6, 2, "µT")),
            ("#Força", ""),
            ("Por metro de fio F/L", fmt_cient(abs(fpm), 3, "N/m")),
            ("Em 1 m de fio", fmt(abs(fpm) * 1e3, 3, "mN")),
            ("Tipo", tipo),
            ("Força no fio 1 = força no fio 2?", "sim (ação e reação)"),
        ]


# =====================================================================
class ForcaMagnetica(Simulacao):
    id = "lorentz"
    titulo = "Carga em campo magnético"
    area = AREA
    resumo = ("Uma partícula carregada entra em um campo magnético uniforme e passa a fazer um "
              "movimento circular. Veja como o raio depende da massa, da carga, da velocidade e de B.")
    grafico = {"series": [("vx (10⁵ m/s)", COR["teal"]), ("vy (10⁵ m/s)", COR["ambar"])], "janela": 2e-5}
    escala_tempo = 2e-6
    unidade_tempo = ("µs", 1e6)
    teoria = r"""
<p>Uma carga $q$ que se move com velocidade $v$ perpendicular a um campo magnético $B$ sofre a
<b>força magnética</b> (força de Lorentz):</p>
$$F = |q|\,v\,B$$
<p>A força é sempre perpendicular à velocidade (regra da mão direita). Por isso ela muda a
<b>direção</b> do movimento, mas não o módulo da velocidade: o movimento é circular e uniforme.</p>
<h3>Raio e período</h3>
<p>A força magnética faz o papel de resultante centrípeta, $|q|vB = mv^2/R$:</p>
$$R = \frac{m\,v}{|q|\,B} \qquad T = \frac{2\pi m}{|q|\,B}$$
<p>O período não depende da velocidade!</p>
<h3>Seletor de velocidades</h3>
<p>Com um campo elétrico $E$ perpendicular a $B$, a força elétrica $qE$ pode cancelar a magnética.
Só passam em linha reta as partículas com:</p>
$$v = \frac{E}{B}$$
<p class="nota">⊙ = campo saindo da tela; ⊗ = campo entrando na tela. O espectrômetro de massa usa
a região com campo só na metade direita: partículas mais pesadas fazem semicírculos maiores.</p>
"""
    desafios = (
        "Dobre a velocidade do próton. O raio dobra? E o período, muda?",
        "No modo espectrômetro, lance próton, dêuteron e partícula alfa com a mesma velocidade. Qual vai mais longe?",
        "Troque o próton pelo antipróton. Para que lado ele curva? E o nêutron?",
        "Com B = 20 mT e v = 2 × 10⁵ m/s, que campo E faz o próton passar reto? Teste.",
        "Inverta o sentido de B (valor negativo). O que muda na trajetória?",
    )

    PARTICULAS = {
        "proton": ("Próton", 1, 1.0073),
        "deuteron": ("Dêuteron", 1, 2.0136),
        "alfa": ("Partícula alfa", 2, 4.0015),
        "antiproton": ("Antipróton", -1, 1.0073),
        "neutron": ("Nêutron", 0, 1.0087),
    }

    def parametros(self):
        return [
            Escolha("part", "Partícula", [
                ("proton", "Próton (+e, 1 u)"), ("deuteron", "Dêuteron (+e, 2 u)"),
                ("alfa", "Partícula alfa (+2e, 4 u)"), ("antiproton", "Antipróton (−e, 1 u)"),
                ("neutron", "Nêutron (sem carga)")]),
            Slider("v", "Velocidade (× 10⁵ m/s)", 0.5, 5, 2, 0.1, ""),
            Slider("B", "Campo magnético B", -50, 50, 20, 1, "mT"),
            Slider("E", "Campo elétrico E (para cima)", 0, 10000, 0, 100, "V/m"),
            Escolha("regiao", "Região com campo", [("toda", "Toda a tela"),
                                                   ("metade", "Só a metade direita (espectrômetro)")]),
            Caixa("vetores", "Mostrar velocidade e força", True),
            Acao("limpar", "Apagar marcas do detector"),
        ]

    ALTURA = 0.5  # altura do palco em metros

    def _carga_massa(self):
        nome, z, m_u = self.PARTICULAS[self.p["part"]]
        return nome, z * E_CARGA, m_u * U_MASSA

    def reiniciar(self):
        if not hasattr(self, "marcas"):
            self.marcas = []
        self.largura = getattr(self, "largura", 0.8)
        _, q, m = self._carga_massa()
        B = self.p["B"] * 1e-3
        self.vx = self.p["v"] * 1e5
        sinal = 1 if q * B > 0 else -1          # +1: curva para baixo no início
        if self.p["regiao"] == "toda" and self.p["E"] == 0 and q != 0 and B != 0:
            # começa no topo (ou no pé) de um círculo centrado no palco
            R = m * self.vx / (abs(q) * abs(B))
            self.x = self.largura / 2
            self.y = self.ALTURA / 2 + sinal * min(R, self.ALTURA * 0.45)
            if R > self.ALTURA * 0.45:          # raio grande: entra pela esquerda
                self.x, self.y = 0.02, self.ALTURA / 2
        elif self.p["regiao"] == "metade":
            self.x = 0.02
            self.y = self.ALTURA * (0.78 if sinal > 0 else 0.22)
        else:
            self.x, self.y = 0.02, self.ALTURA / 2
        self.vy = 0.0
        self.rastro = [(self.x, self.y)]
        self.entrou = False

    def acao(self, nome):
        if nome == "limpar":
            self.marcas = []

    def _borda(self):
        return self.largura * 0.4

    def _no_campo(self, x):
        return self.p["regiao"] == "toda" or x >= self._borda()

    def passo(self, dt):
        _, q, m = self._carga_massa()
        qm = q / m
        B = self.p["B"] * 1e-3
        E = self.p["E"]
        n = min(2000, max(1, int(math.ceil(dt / 5e-9))))
        h = dt / n
        for _ in range(n):
            if self._no_campo(self.x):
                self.entrou = True
                vx = self.vx
                vy = self.vy + qm * E * h / 2
                t = qm * B * h / 2
                s = 2 * t / (1 + t * t)
                vpx, vpy = vx + vy * t, vy - vx * t
                vx, vy = vx + vpy * s, vy - vpx * s
                vy += qm * E * h / 2
                self.vx, self.vy = vx, vy
            xa = self.x
            self.x += self.vx * h
            self.y += self.vy * h
            if self.p["regiao"] == "metade" and self.entrou and xa >= self._borda() > self.x:
                nome = self.PARTICULAS[self.p["part"]][0]
                self.marcas.append((self.y, f"{nome}, v={fmt(self.p['v'], 1)}"))
                self.marcas = self.marcas[-8:]
                self.entrou = False
        if math.hypot(self.x - self.rastro[-1][0], self.y - self.rastro[-1][1]) > 0.003:
            self.rastro.append((self.x, self.y))
            if len(self.rastro) > 900:     # num círculo fechado, o rastro antigo só se repete
                del self.rastro[:150]
        if not (-0.05 < self.x < self.largura + 0.05 and -0.05 < self.y < self.ALTURA + 0.05):
            self.terminou = True

    def desenhar(self, tela):
        W, H = tela.W, tela.H
        esc = H / self.ALTURA
        self.largura = W / esc
        fundo_padrao(tela, 44)
        B = self.p["B"]
        x0 = 0 if self.p["regiao"] == "toda" else self._borda() * esc
        tela.retangulo(x0, 0, W - x0, H, rgba(COR["teal"], 0.04 + 0.06 * abs(B) / 50))
        if x0 > 0:
            tela.linha(x0, 0, x0, H, COR["teal"], 1.5, (6, 5))
        # símbolos do campo B
        alfa = conforme_tema(0.15 + 0.6 * abs(B) / 50, 0.25 + 0.65 * abs(B) / 50)   # no branco, mais opaco
        cor = rgba(COR["teal"], alfa)
        passo = 44
        if abs(B) > 0.5:
            c = tela.ctx
            centros = [(x0 + passo / 2 + i * passo, passo / 2 + j * passo)
                       for j in range(int(H // passo) + 1) for i in range(int((W - x0) // passo) + 1)]
            c.beginPath()                      # um só traçado para todos os símbolos
            for x, y in centros:
                c.moveTo(x + 6, y)
                c.arc(x, y, 6, 0, 2 * math.pi)
                if B < 0:                      # ⊗ entrando na tela
                    c.moveTo(x - 4, y - 4)
                    c.lineTo(x + 4, y + 4)
                    c.moveTo(x - 4, y + 4)
                    c.lineTo(x + 4, y - 4)
            c.strokeStyle = cor
            c.lineWidth = 1.3
            c.stroke()
            if B > 0:                          # ⊙ saindo da tela
                c.beginPath()
                for x, y in centros:
                    c.moveTo(x + 1.8, y)
                    c.arc(x, y, 1.8, 0, 2 * math.pi)
                c.fillStyle = cor
                c.fill()
        E = self.p["E"]
        if E > 0:
            corE = rgba(COR["ambar"], conforme_tema(0.2 + 0.5 * E / 10000, 0.35 + 0.55 * E / 10000))
            x = x0 + passo
            while x < W:
                tela.seta(x, H - 20, x, 20, corE, 1.2, 8)
                x += passo * 2

        # marcas do detector
        for k, (ym, rot) in enumerate(self.marcas):
            Y = H - ym * esc
            tela.linha(x0 - 10, Y, x0 + 10, Y, COR["roxo"], 3)
            tela.texto(rot, x0 - 14, Y, COR["roxo"], 11, "right", "middle", mono=True)

        # trajetória e partícula
        tela.polilinha([(x * esc, H - y * esc) for x, y in self.rastro], rgba(COR["ambar"], 0.7), 1.8)
        nome, q, m = self._carga_massa()
        X, Y = self.x * esc, H - self.y * esc
        corp = COR["vermelho"] if q > 0 else (COR["azul"] if q < 0 else COR["fraco"])
        tela.circulo(X, Y, 7, corp, COR["texto"], 1.5)
        if self.p["vetores"]:
            v = math.hypot(self.vx, self.vy)
            if v > 0:
                tela.seta(X, Y, X + self.vx / v * 55, Y - self.vy / v * 55, COR["texto"], 2, rotulo="v")
            Fx, Fy = 0.0, 0.0
            if self._no_campo(self.x):
                Bt = B * 1e-3
                Fx = q * (self.vy * Bt)
                Fy = q * (E - self.vx * Bt)
            F = math.hypot(Fx, Fy)
            if F > 0:
                ref = E_CARGA * 5e5 * 0.05
                L = 20 + 60 * min(1.0, F / ref)
                tela.seta(X, Y, X + Fx / F * L, Y - Fy / F * L, COR["vermelho"], 2.2, rotulo="F")

        txt = f"B = {abs(B):.0f} mT " + ("(saindo da tela ⊙)" if B > 0 else "(entrando na tela ⊗)" if B < 0 else "")
        tela.texto(txt, 14, 22, COR["teal"], 13, mono=True, negrito=True, fundo=rgba(COR["fundo"], 0.8))
        tela.linha(W - 20 - 0.1 * esc, H - 18, W - 20, H - 18, COR["fraco"], 2)
        tela.texto("10 cm", W - 20 - 0.05 * esc, H - 24, COR["fraco"], 11, "center", "bottom", mono=True)

    def medidas(self):
        nome, q, m = self._carga_massa()
        v = self.p["v"] * 1e5
        B = abs(self.p["B"]) * 1e-3
        r = [("Partícula", nome),
             ("Carga q", fmt_cient(q, 3, "C")),
             ("Massa m", fmt_cient(m, 3, "kg")),
             ("Velocidade", fmt_cient(math.hypot(self.vx, self.vy), 3, "m/s"))]
        if q != 0 and B > 0:
            R = m * v / (abs(q) * B)
            T = 2 * math.pi * m / (abs(q) * B)
            r += [("#Previsto", ""),
                  ("Força magnética |q|vB", fmt_cient(abs(q) * v * B, 3, "N")),
                  ("Raio R = mv/|q|B", fmt(R * 100, 2, "cm")),
                  ("Período T = 2πm/|q|B", fmt(T * 1e6, 3, "µs"))]
        else:
            r += [("#Previsto", ""), ("Força magnética", "zero (sem carga ou sem B)")]
        if self.p["E"] > 0 and B > 0:
            r += [("Força elétrica qE", fmt_cient(abs(q) * self.p["E"], 3, "N")),
                  ("Velocidade que passa reto E/B", fmt_cient(self.p["E"] / B, 3, "m/s"))]
        return r

    def amostra(self):
        return (self.vx / 1e5, self.vy / 1e5)


SIMS = [Imas, CampoCorrentes, ForcaFio, FiosParalelos, ForcaMagnetica]
