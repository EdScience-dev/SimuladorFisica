"""Camada de desenho: uma casca fina em Python sobre o <canvas> 2D do navegador.

As simulações nunca falam com o JavaScript diretamente: elas recebem uma `Tela`
e chamam métodos como `circulo`, `seta`, `texto`. Isso deixa a física testável
no Python comum (com `CtxNulo`), sem navegador.
"""
import math

ESCURO = {
    "fundo": "#12151A",
    "superficie": "#1A1F26",
    "sup2": "#202631",
    "linha": "#2B323D",
    "grade": "#1C2129",
    "texto": "#E7E9EC",
    "fraco": "#8A94A6",
    "ambar": "#E8A33D",
    "teal": "#5FC9C0",
    "vermelho": "#D9695F",
    "azul": "#6FA8F5",
    "verde": "#8BC97A",
    "roxo": "#B48EF0",
    "rosa": "#E58FB6",
    "branco": "#FFFFFF",
}

# Tema claro: mesmos nomes; os tons de destaque são mais escuros para ter contraste (≥ 4,5:1) no branco.
CLARO = {
    "fundo": "#F9FAFB",
    "superficie": "#FFFFFF",
    "sup2": "#EEF1F5",
    "linha": "#D3D9E1",
    "grade": "#E8ECF0",
    "texto": "#1C2129",
    "fraco": "#5E6978",
    "ambar": "#A65E08",
    "teal": "#0F7A71",
    "vermelho": "#C2412F",
    "azul": "#2B63C6",
    "verde": "#357D26",
    "roxo": "#7A4BC4",
    "rosa": "#B8457A",
    "branco": "#FFFFFF",
}

TEMAS = {"claro": CLARO, "escuro": ESCURO}

# COR é o dicionário que todas as simulações importam. Ao trocar de tema, o conteúdo dele é
# substituído no lugar (mesmo objeto), então toda consulta COR["..."] feita durante o desenho
# já sai na paleta nova.
COR = dict(CLARO)
_TEMA = {"nome": "claro"}

# cores de destaque que podem ter sido guardadas fora do desenho (ex.: séries do gráfico)
_DESTAQUES = ("texto", "fraco", "ambar", "teal", "vermelho", "azul", "verde", "roxo", "rosa")
_INVERSO = {pal[k]: k for pal in (CLARO, ESCURO) for k in _DESTAQUES}


def definir_tema(nome):
    """Troca a paleta ('claro' ou 'escuro'). Depois disso, chame sim.tema_mudou()."""
    if nome not in TEMAS:
        nome = "claro"
    COR.clear()
    COR.update(TEMAS[nome])
    _TEMA["nome"] = nome


def tema():
    return _TEMA["nome"]


def tema_claro():
    return _TEMA["nome"] == "claro"


def conforme_tema(escuro, claro):
    """Escolhe um valor (cor fixa, tabela de cores…) de acordo com o tema atual."""
    return claro if _TEMA["nome"] == "claro" else escuro


def cor_atual(cor):
    """Converte uma cor de destaque de qualquer paleta para a paleta atual (outras cores passam direto)."""
    k = _INVERSO.get(cor)
    return COR[k] if k else cor

FONTE_SANS = "'IBM Plex Sans', 'Segoe UI', sans-serif"
FONTE_MONO = "'IBM Plex Mono', Consolas, monospace"

_SOBRESCRITO = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def _valido(x):
    return x is not None and not (isinstance(x, float) and (math.isnan(x) or math.isinf(x)))


def fmt(x, casas=2, unidade=""):
    """Número no formato brasileiro (vírgula decimal)."""
    if not _valido(x):
        s = "—"
    else:
        if abs(x) < 0.5 * 10 ** (-casas):
            x = 0.0
        s = f"{x:.{casas}f}".replace(".", ",")
    if unidade == "°":   # grau de ângulo vai junto do número (45°); sem valor, só o traço
        return s + unidade if s != "—" else s
    return f"{s} {unidade}" if unidade else s


def fmt_cient(x, sig=3, unidade=""):
    """Notação científica legível: 1,23 × 10⁻⁵."""
    if not _valido(x):
        return fmt(x, 0, unidade)
    if x == 0:
        s = "0"
    else:
        exp = int(math.floor(math.log10(abs(x))))
        if -3 <= exp <= 4:
            casas = max(0, sig - 1 - exp)
            s = f"{x:.{casas}f}".replace(".", ",")
        else:
            mant = x / 10 ** exp
            if abs(round(mant, sig - 1)) >= 10:
                mant /= 10
                exp += 1
            s = f"{mant:.{sig - 1}f}".replace(".", ",") + " × 10" + str(exp).translate(_SOBRESCRITO)
    return f"{s} {unidade}" if unidade else s


def misturar(c1, c2, f):
    """Interpola duas cores '#RRGGBB' (f=0 → c1, f=1 → c2)."""
    f = min(1.0, max(0.0, f))
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(round(x + (y - x) * f)):02x}" for x, y in zip(a, b))


def rgba(cor, alfa):
    r, g, b = (int(cor[i:i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r},{g},{b},{alfa:.3f})"


_PADRAO = object()   # "use a cor padrão do tema atual" (None já significa "sem cor")


class _Qualquer:
    width = 10.0

    def __call__(self, *a, **k):
        return _Qualquer()

    def __getattr__(self, nome):
        return _Qualquer()


class CtxNulo:
    """Contexto 2D falso: aceita qualquer chamada. Usado nos testes fora do navegador."""

    def __getattr__(self, nome):
        return _Qualquer()

    def __setattr__(self, nome, valor):
        object.__setattr__(self, nome, valor)


class Mapa:
    """Converte coordenadas do mundo (metros, y para cima) em pixels (y para baixo)."""

    def __init__(self, escala, ox, oy):
        self.escala = escala
        self.ox = ox
        self.oy = oy

    def x(self, m):
        return self.ox + m * self.escala

    def y(self, m):
        return self.oy - m * self.escala

    def xy(self, mx, my):
        return self.ox + mx * self.escala, self.oy - my * self.escala

    def inv(self, px, py):
        return (px - self.ox) / self.escala, (self.oy - py) / self.escala


class Tela:
    def __init__(self, ctx, largura, altura, dpr=1.0):
        self.ctx = ctx
        self.W = largura
        self.H = altura
        self.dpr = dpr
        self.canvas = None

    # ---------- básicos ----------
    def limpar(self, cor=_PADRAO):
        cor = COR["fundo"] if cor is _PADRAO else cor
        c = self.ctx
        c.fillStyle = cor
        c.fillRect(0, 0, self.W, self.H)

    def grade(self, passo=40, cor=_PADRAO, ox=0.0, oy=0.0):
        cor = COR["grade"] if cor is _PADRAO else cor
        c = self.ctx
        c.beginPath()
        x = ox % passo
        while x < self.W:
            c.moveTo(x, 0)
            c.lineTo(x, self.H)
            x += passo
        y = oy % passo
        while y < self.H:
            c.moveTo(0, y)
            c.lineTo(self.W, y)
            y += passo
        c.strokeStyle = cor
        c.lineWidth = 1
        c.stroke()

    def linha(self, x1, y1, x2, y2, cor=_PADRAO, larg=1.5, tracejado=None, desloc=0.0):
        cor = COR["texto"] if cor is _PADRAO else cor
        c = self.ctx
        c.beginPath()
        if tracejado:
            tam = math.hypot(x2 - x1, y2 - y1)
            if tam < 1e-9:
                return
            ux, uy = (x2 - x1) / tam, (y2 - y1) / tam
            on, off = tracejado
            per = on + off
            s = -(desloc % per)
            while s < tam:
                a, b = max(s, 0.0), min(s + on, tam)
                if b > a:
                    c.moveTo(x1 + ux * a, y1 + uy * a)
                    c.lineTo(x1 + ux * b, y1 + uy * b)
                s += per
        else:
            c.moveTo(x1, y1)
            c.lineTo(x2, y2)
        c.strokeStyle = cor
        c.lineWidth = larg
        c.stroke()

    def polilinha(self, pts, cor=_PADRAO, larg=1.5, fechar=False, preencher=None):
        cor = COR["texto"] if cor is _PADRAO else cor
        if len(pts) < 2:
            return
        c = self.ctx
        c.beginPath()
        c.moveTo(pts[0][0], pts[0][1])
        for x, y in pts[1:]:
            c.lineTo(x, y)
        if fechar:
            c.closePath()
        if preencher:
            c.fillStyle = preencher
            c.fill()
        if cor:
            c.strokeStyle = cor
            c.lineWidth = larg
            c.lineJoin = "round"
            c.stroke()

    def circulo(self, x, y, r, preencher=None, borda=None, larg=1.5):
        c = self.ctx
        c.beginPath()
        c.arc(x, y, max(r, 0.1), 0, 2 * math.pi)
        if preencher:
            c.fillStyle = preencher
            c.fill()
        if borda:
            c.strokeStyle = borda
            c.lineWidth = larg
            c.stroke()

    def arco(self, x, y, r, a0, a1, cor=_PADRAO, larg=1.5, anti_horario=False):
        cor = COR["texto"] if cor is _PADRAO else cor
        """Ângulos em radianos, medidos no sentido da tela (y para baixo)."""
        c = self.ctx
        c.beginPath()
        c.arc(x, y, max(r, 0.1), a0, a1, anti_horario)
        c.strokeStyle = cor
        c.lineWidth = larg
        c.stroke()

    def retangulo(self, x, y, w, h, preencher=None, borda=None, larg=1.5, raio=0):
        c = self.ctx
        c.beginPath()
        if raio > 0:
            r = min(raio, abs(w) / 2, abs(h) / 2)
            c.moveTo(x + r, y)
            c.arcTo(x + w, y, x + w, y + h, r)
            c.arcTo(x + w, y + h, x, y + h, r)
            c.arcTo(x, y + h, x, y, r)
            c.arcTo(x, y, x + w, y, r)
            c.closePath()
        else:
            c.rect(x, y, w, h)
        if preencher:
            c.fillStyle = preencher
            c.fill()
        if borda:
            c.strokeStyle = borda
            c.lineWidth = larg
            c.stroke()

    def texto(self, txt, x, y, cor=_PADRAO, tam=13, alinhar="left", base="alphabetic",
              mono=False, negrito=False, fundo=None):
        cor = COR["texto"] if cor is _PADRAO else cor
        c = self.ctx
        c.font = f"{'600' if negrito else '400'} {tam}px {FONTE_MONO if mono else FONTE_SANS}"
        c.textAlign = alinhar
        c.textBaseline = base
        if fundo:
            w = c.measureText(txt).width
            x0 = x - (w / 2 if alinhar == "center" else (w if alinhar == "right" else 0))
            y0 = y - (tam / 2 if base == "middle" else (0 if base == "top" else tam * 0.85))
            c.fillStyle = fundo
            c.fillRect(x0 - 4, y0 - 3, w + 8, tam + 6)
        c.fillStyle = cor
        c.fillText(txt, x, y)

    def seta(self, x1, y1, x2, y2, cor=_PADRAO, larg=2.0, cabeca=9.0, rotulo=None, tam_rotulo=12):
        cor = COR["texto"] if cor is _PADRAO else cor
        tam = math.hypot(x2 - x1, y2 - y1)
        if tam < 0.5:
            return
        ux, uy = (x2 - x1) / tam, (y2 - y1) / tam
        cab = min(cabeca, tam * 0.6)
        bx, by = x2 - ux * cab, y2 - uy * cab
        self.linha(x1, y1, bx, by, cor, larg)
        c = self.ctx
        c.beginPath()
        c.moveTo(x2, y2)
        c.lineTo(bx - uy * cab * 0.5, by + ux * cab * 0.5)
        c.lineTo(bx + uy * cab * 0.5, by - ux * cab * 0.5)
        c.closePath()
        c.fillStyle = cor
        c.fill()
        if rotulo:
            self.texto(rotulo, x2 + ux * 8 - uy * 10, y2 + uy * 8 + ux * 10, cor, tam_rotulo,
                       "center", "middle", negrito=True)

    def mola(self, x1, y1, x2, y2, espiras=12, largura=10, cor=_PADRAO, larg=2):
        cor = COR["fraco"] if cor is _PADRAO else cor
        tam = math.hypot(x2 - x1, y2 - y1)
        if tam < 1:
            return
        ux, uy = (x2 - x1) / tam, (y2 - y1) / tam
        nx, ny = -uy, ux
        ponta = min(12.0, tam * 0.15)
        pts = [(x1, y1), (x1 + ux * ponta, y1 + uy * ponta)]
        util = tam - 2 * ponta
        n = espiras * 2
        for i in range(1, n):
            s = ponta + util * i / n
            lado = largura if i % 2 else -largura
            pts.append((x1 + ux * s + nx * lado, y1 + uy * s + ny * lado))
        pts += [(x2 - ux * ponta, y2 - uy * ponta), (x2, y2)]
        self.polilinha(pts, cor, larg)

    # ---------- estado / transformações ----------
    def salvar(self):
        self.ctx.save()

    def restaurar(self):
        self.ctx.restore()

    def transladar(self, x, y):
        self.ctx.translate(x, y)

    def rotacionar(self, ang):
        self.ctx.rotate(ang)

    def transparencia(self, alfa):
        self.ctx.globalAlpha = alfa

    def recortar(self, x, y, w, h):
        c = self.ctx
        c.beginPath()
        c.rect(x, y, w, h)
        c.clip()

    # ---------- camadas e pixels (só no navegador) ----------
    def nova_camada(self, w=None, h=None):
        """Canvas fora da tela, para desenhar uma vez e reaproveitar a cada quadro."""
        w = self.W if w is None else w
        h = self.H if h is None else h
        try:
            import js
            js.document   # fora do navegador, "js" pode ser só a pasta js/ do projeto
        except (ImportError, AttributeError):
            return Tela(CtxNulo(), w, h, self.dpr)
        cv = js.document.createElement("canvas")
        cv.width = max(1, int(w * self.dpr))
        cv.height = max(1, int(h * self.dpr))
        ctx = cv.getContext("2d")
        ctx.setTransform(self.dpr, 0, 0, self.dpr, 0, 0)
        t = Tela(ctx, w, h, self.dpr)
        t.canvas = cv
        return t

    def desenhar_camada(self, camada, x=0, y=0):
        if camada.canvas is not None:
            self.ctx.drawImage(camada.canvas, x, y, camada.W, camada.H)

    def pixels(self, buf, w, h, x, y, dw, dh, suavizar=True):
        """Desenha um bytearray RGBA (w×h) ampliado para (dw×dh) na posição (x, y)."""
        try:
            import js
            from pyodide.ffi import create_proxy
        except ImportError:
            return
        chave = (w, h)
        if getattr(self, "_px_chave", None) != chave:
            cv = js.document.createElement("canvas")
            cv.width = w
            cv.height = h
            self._px_cv = cv
            self._px_ctx = cv.getContext("2d")
            self._px_chave = chave
        prox = create_proxy(buf)
        pbuf = prox.getBuffer("u8clamped")
        try:
            img = js.ImageData.new(pbuf.data, w, h)
            self._px_ctx.putImageData(img, 0, 0)
        finally:
            pbuf.release()
            prox.destroy()
        c = self.ctx
        c.imageSmoothingEnabled = suavizar
        c.drawImage(self._px_cv, x, y, dw, dh)
        c.imageSmoothingEnabled = True
