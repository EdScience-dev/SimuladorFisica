"""Gráfico de séries temporais desenhado na Tela (eixo x = tempo da simulação)."""
import math

from .tela import COR, FONTE_SANS, cor_atual, fmt


def passo_bonito(intervalo, alvo=5):
    """Escolhe um passo de marcação 1, 2 ou 5 × 10^n."""
    if intervalo <= 0 or not math.isfinite(intervalo):
        return 1.0
    bruto = intervalo / alvo
    mag = 10 ** math.floor(math.log10(bruto))
    for m in (1, 2, 5, 10):
        if bruto <= m * mag:
            return m * mag
    return 10 * mag


def casas_para(passo):
    return max(0, -int(math.floor(math.log10(passo) + 1e-9)))


class Grafico:
    MAX_PONTOS = 3000

    def __init__(self):
        self.cfg = None
        self.limpar()

    def configurar(self, cfg):
        self.cfg = cfg
        self.limpar()

    def limpar(self):
        n = len(self.cfg["series"]) if self.cfg else 0
        self.ts = []
        self.ys = [[] for _ in range(n)]
        self.dt_min = 0.0

    def adicionar(self, t, valores, janela):
        if not self.cfg or valores is None:
            return
        if self.ts and t - self.ts[-1] < self.dt_min:
            return
        self.ts.append(t)
        for lista, v in zip(self.ys, valores):
            lista.append(v)
        if janela:
            self.dt_min = janela / 600.0
            # descarta o que já saiu da janela (em blocos, para não fatiar toda hora)
            if len(self.ts) > 50 and self.ts[49] < t - janela:
                corte = 0
                while corte < len(self.ts) and self.ts[corte] < t - janela:
                    corte += 1
                self.ts = self.ts[corte:]
                self.ys = [lista[corte:] for lista in self.ys]
        if len(self.ts) > self.MAX_PONTOS:
            # dizima: mantém um ponto a cada dois e dobra o intervalo mínimo
            self.ts = self.ts[::2]
            self.ys = [lista[::2] for lista in self.ys]
            self.dt_min = max(self.dt_min * 2, (self.ts[-1] - self.ts[0]) / self.MAX_PONTOS)

    @staticmethod
    def _faixa(listas, ts, t0, fixo=None):
        ymin, ymax = math.inf, -math.inf
        for lista in listas:
            for t, v in zip(ts, lista):
                if v is None or t < t0:
                    continue
                if v < ymin:
                    ymin = v
                if v > ymax:
                    ymax = v
        if fixo:
            ymin = min(ymin, fixo[0])
            ymax = max(ymax, fixo[1])
        if not math.isfinite(ymin):
            ymin, ymax = -1.0, 1.0
        if ymax - ymin < 1e-12:
            m = max(abs(ymax), 1e-3) * 0.1
            ymin, ymax = ymin - m, ymax + m
        p = passo_bonito(ymax - ymin, 4)
        return math.floor(ymin / p - 1e-9) * p, math.ceil(ymax / p + 1e-9) * p, p

    def desenhar(self, tela, t_atual, janela, unidade_tempo=("s", 1.0)):
        tela.limpar(COR["superficie"])
        if not self.cfg:
            return
        # as cores das séries foram definidas na classe da simulação, com a paleta da época:
        # cor_atual() traduz para o tema que está valendo agora
        series = [(s[0], cor_atual(s[1]), s[2] if len(s) > 2 else 1) for s in self.cfg["series"]]
        tem2 = any(e == 2 for _, _, e in series)
        W, H = tela.W, tela.H
        esq, dir_, topo, base = 58, (58 if tem2 else 14), 30, 30
        legenda = self._legenda(tela, series, esq, W)
        topo += 16 * (legenda[-1][1] if legenda else 0)  # legenda em mais de uma linha (tela estreita)
        larg, alt = W - esq - dir_, H - topo - base
        if larg < 20 or alt < 20:
            return
        nome_t, fator_t = unidade_tempo

        # faixa de tempo
        if janela:
            t1 = max(t_atual, janela)
            t0 = t1 - janela
        else:
            t0, t1 = 0.0, max(t_atual, 1e-12)
            if self.ts:
                t1 = max(t1, self.ts[-1])
            if t1 <= 0:
                t1 = 1.0

        # faixas verticais (eixo 1 à esquerda, eixo 2 à direita)
        faixas = {}
        for eixo in (1, 2):
            listas = [lst for (_, _, e), lst in zip(series, self.ys) if e == eixo]
            if listas:
                fixo = self.cfg.get("y_fixo" if eixo == 1 else "y2_fixo")
                faixas[eixo] = self._faixa(listas, self.ts, t0, fixo)

        def X(t):
            return esq + (t - t0) / (t1 - t0) * larg

        def Y(v, eixo=1):
            a, b, _ = faixas[eixo]
            return topo + (b - v) / (b - a) * alt

        c = tela.ctx
        # grade e marcações
        if 1 in faixas:
            ymin, ymax, py = faixas[1]
            cy = casas_para(py)
            v = ymin
            while v <= ymax + py * 0.5:
                y = Y(v)
                tela.linha(esq, y, esq + larg, y, COR["linha"], 1)
                tela.texto(fmt(v, cy), esq - 6, y, COR["fraco"], 11, "right", "middle", mono=True)
                v += py
            if ymin < 0 < ymax:
                tela.linha(esq, Y(0), esq + larg, Y(0), COR["fraco"], 1)
        if 2 in faixas:
            ymin2, ymax2, py2 = faixas[2]
            cor2 = next(cor for _, cor, e in series if e == 2)
            cy2 = casas_para(py2)
            v = ymin2
            while v <= ymax2 + py2 * 0.5:
                y = Y(v, 2)
                tela.linha(esq + larg, y, esq + larg + 4, y, cor2, 1)
                tela.texto(fmt(v, cy2), esq + larg + 7, y, cor2, 11, "left", "middle", mono=True)
                v += py2
            tela.linha(esq + larg, topo, esq + larg, topo + alt, cor2, 1)
        px = passo_bonito((t1 - t0) * fator_t, 6) / fator_t
        cx = casas_para(px * fator_t)
        t = math.ceil(t0 / px - 1e-9) * px
        while t <= t1 + 1e-12 * max(1.0, abs(t1)):
            x = X(t)
            tela.linha(x, topo, x, topo + alt, COR["linha"], 1)
            tela.texto(fmt(t * fator_t, cx), x, topo + alt + 6, COR["fraco"], 11, "center", "top", mono=True)
            t += px
        tela.texto(f"t ({nome_t})", esq + larg, topo + alt + 19, COR["fraco"], 11, "right", "top", mono=True)

        # curvas (com recorte na área do gráfico)
        tela.salvar()
        tela.recortar(esq, topo - 2, larg, alt + 4)
        n = len(self.ts)
        salto = max(1, n // 700)
        for (nome, cor, eixo), lista in zip(series, self.ys):
            c.beginPath()
            aberto = False
            for i in range(0, n, salto):
                tv = self.ts[i]
                val = lista[i]
                if val is None or tv < t0 - (t1 - t0) * 0.01:
                    aberto = False
                    continue
                x, y = X(tv), Y(val, eixo)
                if aberto:
                    c.lineTo(x, y)
                else:
                    c.moveTo(x, y)
                    aberto = True
            if n and salto > 1 and lista[-1] is not None:
                c.lineTo(X(self.ts[-1]), Y(lista[-1], eixo))
            c.strokeStyle = cor
            c.lineWidth = 2
            c.lineJoin = "round"
            c.stroke()
        tela.restaurar()

        # legenda
        for x, lin, rot, cor in legenda:
            y = 14 + 16 * lin
            tela.linha(x, y, x + 16, y, cor, 3)
            tela.texto(rot, x + 22, y, COR["texto"], 12, "left", "middle")

    @staticmethod
    def _legenda(tela, series, esq, W):
        """Posições da legenda: [(x, linha, rótulo, cor)]. Tudo numa linha quando cabe; se um rótulo
        passaria da borda direita, ele vai para a linha de baixo (e, se nem assim couber, o
        "(eixo à direita)" é abreviado)."""
        c = tela.ctx
        c.font = f"400 12px {FONTE_SANS}"
        itens = []
        x, lin = esq, 0
        for nome, cor, eixo in series:
            rot = nome + ("  (eixo à direita)" if eixo == 2 else "")
            if x > esq and x + 22 + c.measureText(rot).width > W - 4:
                x, lin = esq, lin + 1
            if eixo == 2 and x + 22 + c.measureText(rot).width > W - 4:
                rot = nome + "  (eixo dir.)"
            itens.append((x, lin, rot, cor))
            x += 22 + len(rot) * 6.6 + 22
        return itens
