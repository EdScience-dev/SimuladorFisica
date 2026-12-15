"""Teste de paridade: a versão JavaScript faz exatamente o mesmo que a versão Python?

Roda os mesmos cenários nas duas versões e compara, passo a passo:
  - cada chamada ao canvas (método, argumentos, propriedades como fillStyle e font);
  - as medidas mostradas na tabela (texto exato);
  - os valores enviados ao gráfico, o tempo, o fim da simulação e o cursor do mouse.

Os números são comparados com tolerância pequena (as duas linguagens podem diferir no último
dígito de sin, exp…); textos e cores têm de ser idênticos.

O lado Python roda aqui mesmo, com um canvas falso que grava as chamadas. O lado JS roda no
Edge sem janela (testes/paridade.html), com um canvas falso equivalente (testes/paridade.js).

Uso (na pasta SimuladorFisica, com o servidor rodando: py servidor.py --sem-navegador):
    py testes/paridade.py                         todas as simulações já traduzidas para JS
    py testes/paridade.py pendulo lancamento      só estas
    opções: --porta=8765 (servidor)  --porta-cdp=9333 (Edge)  --detalhes (mostra mais diferenças)
            --salvar=PASTA (grava os registros das duas versões em JSON, para inspecionar)
            --cobertura (lista as linhas do Python que nenhum cenário executou)
            --extra=ARQUIVO.py (cenários a mais, no formato de testes/cenarios_extra.py)
            --so=NOME (roda só os cenários cujo nome contém NOME)

Cenários a mais para uma simulação (ex.: arrastar exatamente o bloco) ficam em
testes/cenarios_extra.py. Ações possíveis num cenário: ["rodar", quadros, foto_a_cada],
["definir", nome, valor], ["acao", nome], ["ponteiro", "baixo"|"move"|"cima", x, y],
["tema", "claro"|"escuro"], ["vel", fator], ["reiniciar"].
"""
import json
import math
import os
import subprocess
import sys
import tempfile
import time
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "testes"))

from nucleo.grafico import Grafico  # noqa: E402
from nucleo.tela import Tela, definir_tema  # noqa: E402
from sims import AREAS  # noqa: E402

import teste_navegador as tn  # noqa: E402  (cliente CDP mínimo, só biblioteca padrão)

TOL_REL = 1e-6
TOL_ABS = 1e-6


# ======================================================================= seno e cosseno exatos
# O sin/cos do CPython no Windows (UCRT) às vezes erra o último bit; o do navegador (V8) e o do
# Pyodide (onde a versão Python roda de verdade) arredondam certo nesses casos. Na maioria das
# simulações 1 bit some na tolerância, mas no gás ideal (caótico) ele cresce a cada colisão.
# Por isso, nos módulos abaixo, o lado Python do teste usa sin/cos arredondados corretamente.
MODULOS_SIN_COS_EXATOS = ("sims.termodinamica",)


def _sin_cos_exato(x, cosseno):
    from decimal import Decimal, localcontext
    if not math.isfinite(x):
        return math.cos(x) if cosseno else math.sin(x)
    with localcontext() as ctx:
        ctx.prec = 60
        d = Decimal(x)                     # valor exato do float
        dois_pi = Decimal("6.283185307179586476925286766559005768394338798750211641949889185")
        d = d - dois_pi * (d / dois_pi).to_integral_value()
        termo = Decimal(1) if cosseno else d
        soma, n, d2 = termo, (0 if cosseno else 1), d * d
        while True:
            termo = -termo * d2 / ((n + 1) * (n + 2))
            n += 2
            if abs(termo) < Decimal("1e-58"):
                break
            soma += termo
        return float(soma)                 # Decimal → float arredonda corretamente


class _MathExata:
    def __getattr__(self, nome):
        return getattr(math, nome)

    @staticmethod
    def sin(x):
        return _sin_cos_exato(x, False)

    @staticmethod
    def cos(x):
        return _sin_cos_exato(x, True)


for _nome in MODULOS_SIN_COS_EXATOS:
    sys.modules[_nome].math = _MathExata()


# ======================================================================= canvas que grava
def _num(v):
    """Número para o registro. NaN e infinito viram texto (o JSON do JS não tem esses valores)."""
    v = float(v)
    if math.isnan(v):
        return "NaN"
    if math.isinf(v):
        return "Infinity" if v > 0 else "-Infinity"
    return v


def _valor(v):
    """Normaliza um argumento para o registro (igual ao lado JS)."""
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return _num(v)
    if isinstance(v, str):
        return v
    if v is None:
        return None
    if isinstance(v, (list, tuple)):
        return [_valor(x) for x in v]
    if isinstance(v, Tela):
        return f"<camada {getattr(v, '_num', '?')}>"
    if isinstance(v, CtxGravador):
        return f"<canvas {v._num}>"
    return f"<{type(v).__name__}>"


def largura_texto(txt):
    """Largura falsa (igual nas duas versões): 7 px por caractere."""
    return 7.0 * len(txt)


class _Medida:
    def __init__(self, w):
        self.width = w


class CtxGravador:
    """Contexto 2D falso que anota cada chamada e cada propriedade alterada."""

    def __init__(self, log, num):
        object.__setattr__(self, "_log", log)
        object.__setattr__(self, "_num", num)

    def __setattr__(self, nome, valor):
        self._log.append(["=" + nome, _valor(valor)])

    def __getattr__(self, nome):
        if nome.startswith("_"):
            raise AttributeError(nome)

        def chamada(*args):
            self._log.append([nome] + [_valor(a) for a in args])
            if nome == "measureText":
                return _Medida(largura_texto(args[0]))
            return None
        return chamada


class TelaGravadora(Tela):
    """Tela cujas camadas e imagens de pixels também são gravadas."""

    def __init__(self, ctx, largura, altura, dpr=1.0, gravador=None):
        super().__init__(ctx, largura, altura, dpr)
        self._grav = gravador

    def nova_camada(self, w=None, h=None):
        w = self.W if w is None else w
        h = self.H if h is None else h
        g = self._grav
        g.camadas += 1
        num = g.camadas
        self.ctx._log.append(["nova_camada", float(num), float(w), float(h)])
        t = TelaGravadora(CtxGravador(self.ctx._log, num), w, h, self.dpr, g)
        t._num = num
        t.canvas = f"<camada {num}>"
        return t

    def desenhar_camada(self, camada, x=0, y=0):
        self.ctx._log.append(["desenhar_camada", float(getattr(camada, "_num", -1)), _num(x), _num(y),
                              _num(camada.W), _num(camada.H)])

    def pixels(self, buf, w, h, x, y, dw, dh, suavizar=True):
        b = bytes(buf)
        n = len(b)
        soma = sum(b)
        pond = sum(b[i] * ((i % 251) + 1) for i in range(0, n, 7))
        self.ctx._log.append(["pixels", float(w), float(h), float(x), float(y), float(dw), float(dh),
                              bool(suavizar), float(n), float(soma), float(pond)])


class Gravador:
    def __init__(self):
        self.log = []
        self.camadas = 0

    def tela(self, W, H):
        return TelaGravadora(CtxGravador(self.log, 0), W, H, 1.0, self)


# ======================================================================= cenários
def cenarios(cls):
    """Lista de cenários para uma simulação. Cada cenário é uma lista de ações simples, iguais nas
    duas versões. Os cenários cobrem: valores padrão, cada controle nos extremos, os botões,
    o mouse (arrastar em vários pontos) e a troca de tema."""
    sim = cls()
    pars = sim._params
    W, H = 860, 520
    lista = []

    def base(nome, tema="claro", W=W, H=H):
        return {"nome": nome, "W": W, "H": H, "tema": tema, "acoes": []}

    # 1) padrão, alguns segundos, nos dois temas e em tela estreita
    for tema in ("claro", "escuro"):
        c = base(f"padrao_{tema}", tema)
        c["acoes"] = [["rodar", 150, 10]]
        lista.append(c)
    c = base("estreita", "claro", 360, 300)
    c["acoes"] = [["rodar", 90, 15]]
    lista.append(c)

    # 2) cada controle em cada valor interessante
    for par in pars:
        if par.tipo == "slider":
            valores = [par.minimo, par.maximo, (par.minimo + par.maximo) / 2]
        elif par.tipo == "escolha":
            valores = [v for v, _ in par.opcoes]
        elif par.tipo == "caixa":
            valores = [not par.valor]
        else:
            c = base(f"acao_{par.nome}")
            c["acoes"] = [["rodar", 60, 20], ["acao", par.nome], ["rodar", 60, 20]]
            lista.append(c)
            continue
        for v in valores:
            c = base(f"{par.nome}={v}")
            c["acoes"] = [["rodar", 20, 20], ["definir", par.nome, v], ["rodar", 90, 15]]
            lista.append(c)

    # 3) mouse: aperta, arrasta e solta em vários pontos do palco
    c = base("mouse")
    acoes = [["rodar", 10, 10]]
    for fx, fy in ((0.5, 0.5), (0.3, 0.4), (0.7, 0.6), (0.15, 0.8), (0.85, 0.25), (0.5, 0.15), (0.6, 0.9)):
        x, y = fx * W, fy * H
        acoes += [["ponteiro", "move", x, y], ["ponteiro", "baixo", x, y]]
        for k in range(1, 5):
            acoes.append(["ponteiro", "move", x + 18 * k, y - 11 * k])
            acoes.append(["rodar", 2, 1])
        acoes += [["ponteiro", "cima", x + 72, y - 44], ["rodar", 20, 10]]
    c["acoes"] = acoes
    lista.append(c)

    # 3b) mouse em grade: aperta e arrasta a partir de 7 × 5 pontos do palco (acha o que é arrastável)
    for tema, (Wm, Hm) in (("claro", (W, H)), ("escuro", (390, 330))):
        c = base(f"mouse_grade_{tema}", tema, Wm, Hm)
        acoes = [["rodar", 5, 5]]
        for j in range(5):
            for i in range(7):
                x, y = (i + 0.5) / 7 * Wm, (j + 0.5) / 5 * Hm
                acoes += [["ponteiro", "move", x, y], ["ponteiro", "baixo", x, y],
                          ["ponteiro", "move", x - 25, y + 15], ["rodar", 1, 1],
                          ["ponteiro", "move", x + 30, y - 20], ["rodar", 1, 1],
                          ["ponteiro", "cima", x + 30, y - 20], ["rodar", 3, 3]]
        c["acoes"] = acoes
        lista.append(c)

    # 4) troca de tema com a simulação aberta
    c = base("troca_tema")
    c["acoes"] = [["rodar", 30, 30], ["tema", "escuro"], ["rodar", 30, 10], ["tema", "claro"], ["rodar", 30, 10]]
    lista.append(c)

    # 5) velocidade 4× e 0,1× (passos maiores e menores)
    for vel in (4.0, 0.1):
        c = base(f"vel_{vel}")
        c["acoes"] = [["vel", vel], ["rodar", 120, 20]]
        lista.append(c)

    # 6) longo, com reinícios (botão ↺): chega ao fim, guarda histórico, recomeça
    for tema in ("claro", "escuro"):
        c = base(f"longo_{tema}", tema)
        c["acoes"] = [["vel", 4.0], ["rodar", 600, 60], ["reiniciar"], ["rodar", 600, 60], ["reiniciar"],
                      ["vel", 1.0], ["rodar", 60, 20]]
        lista.append(c)

    # 7) cenários escritos à mão para esta simulação (testes/cenarios_extra.py)
    for extra in _cenarios_extra().get(cls.id, []):
        c = base(extra["nome"], extra.get("tema", "claro"), extra.get("W", W), extra.get("H", H))
        c["acoes"] = extra["acoes"]
        lista.append(c)
    return lista


def _cenarios_extra():
    """testes/cenarios_extra.py, mais os arquivos dados com --extra=ARQUIVO.py (mesmo formato)."""
    import importlib.util
    todos = {}
    arquivos = [os.path.join(RAIZ, "testes", "cenarios_extra.py")]
    arquivos += [a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--extra=")]
    for k, arq in enumerate(arquivos):
        if not os.path.exists(arq):
            continue
        spec = importlib.util.spec_from_file_location(f"_cenarios_extra_{k}", arq)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for ident, lista in mod.CENARIOS.items():
            todos.setdefault(ident, []).extend(lista)
    return todos


# ======================================================================= execução (Python)
def executar_py(cls, cen):
    """Roda um cenário na versão Python e devolve o registro (lista de eventos)."""
    definir_tema(cen["tema"])
    g = Gravador()
    tela = g.tela(cen["W"], cen["H"])
    gt = Gravador()
    tela_g = gt.tela(cen["W"], 240)
    graf = Grafico()
    graf.configurar(cls.grafico)
    sim = cls()
    vel = 1.0
    reg = []

    def foto(rotulo):
        g.log.clear()
        sim.desenhar(tela)
        desenho = list(g.log)
        gt.log.clear()
        if sim.grafico is not None:
            graf.desenhar(tela_g, sim.t, sim.janela_grafico(), sim.unidade_tempo)
        reg.append({
            "rotulo": rotulo,
            "t": _num(sim.t),
            "terminou": bool(sim.terminou),
            "cursor": sim.cursor,
            "tempo": sim.texto_tempo(),
            "medidas": [[r, v] for r, v in sim.medidas()],
            "amostra": None if sim.amostra() is None else [None if v is None else _num(v) for v in sim.amostra()],
            "p": {k: _valor(v) for k, v in sorted(sim.p.items())},
            "desenho": desenho,
            "grafico": list(gt.log),
        })

    for i, a in enumerate(cen["acoes"]):
        tipo = a[0]
        if tipo == "rodar":
            n, cada = a[1], a[2]
            for k in range(n):
                if not sim.terminou:
                    h = (1 / 60) * vel * sim.escala_tempo
                    m = max(1, int(sim.subpassos))
                    for _ in range(m):
                        sim.passo(h / m)
                        sim.t += h / m
                        if sim.terminou:
                            break
                    if sim.grafico is not None:
                        graf.adicionar(sim.t, sim.amostra(), sim.janela_grafico())
                if (k + 1) % cada == 0 or k == n - 1:
                    foto(f"a{i}.q{k}")
        elif tipo == "definir":
            nome, v = a[1], a[2]
            par = next(p for p in sim._params if p.nome == nome)
            sim.p[nome] = v
            if par.reinicia:
                sim.reset()
                graf.limpar()
            else:
                sim.ao_mudar(nome)
            foto(f"a{i}.definir")
        elif tipo == "acao":
            sim.acao(a[1])
            foto(f"a{i}.acao")
        elif tipo == "ponteiro":
            sim.ponteiro(a[1], float(a[2]), float(a[3]))
            if a[1] != "move":
                foto(f"a{i}.ponteiro_{a[1]}")
        elif tipo == "tema":
            definir_tema(a[1])
            sim.tema_mudou()
            foto(f"a{i}.tema")
        elif tipo == "vel":
            vel = a[1]
        elif tipo == "reiniciar":
            sim.reset()
            graf.limpar()
            foto(f"a{i}.reiniciar")
        else:
            raise ValueError(f"ação desconhecida no cenário: {a}")
    definir_tema("claro")
    return reg


# ======================================================================= cobertura (Python)
class Cobertura:
    """Anota quais linhas do módulo Python da simulação os cenários executaram. Uma linha que
    nenhum cenário executa também não foi comparada com o JS: é o sinal para escrever um cenário
    novo em testes/cenarios_extra.py."""

    def __init__(self, cls):
        import inspect
        self.cls = cls
        self.arquivo = os.path.normcase(os.path.abspath(inspect.getsourcefile(cls)))
        self.executadas = set()
        self.possiveis = set()
        alvo = [f for _, f in inspect.getmembers(cls, inspect.isfunction)
                if f.__qualname__.split(".")[0] == cls.__name__]
        pilha = [f.__code__ for f in alvo]
        while pilha:
            co = pilha.pop()
            for _, _, linha in co.co_lines():
                if linha is not None and linha != co.co_firstlineno:
                    self.possiveis.add(linha)
            pilha += [c for c in co.co_consts if hasattr(c, "co_lines")]

    def _rastro(self, frame, evento, arg):
        if os.path.normcase(os.path.abspath(frame.f_code.co_filename)) != self.arquivo:
            return None
        if evento == "line":
            self.executadas.add(frame.f_lineno)
        return self._rastro

    def __enter__(self):
        sys.settrace(self._rastro)
        return self

    def __exit__(self, *a):
        sys.settrace(None)

    def relatorio(self):
        faltam = sorted(self.possiveis - self.executadas)
        if not faltam:
            return []
        fonte = open(self.arquivo, encoding="utf-8").read().splitlines()
        faixas, ini, ant = [], faltam[0], faltam[0]
        for n in faltam[1:] + [None]:
            if n is not None and n == ant + 1:
                ant = n
                continue
            faixas.append((ini, ant))
            if n is not None:
                ini = ant = n
        nome = os.path.basename(self.arquivo)
        return [f"{nome}:{a}{'' if a == b else '-' + str(b)}  {fonte[a - 1].strip()[:90]}" for a, b in faixas]


# ======================================================================= comparação
def _num_igual(a, b):
    if a is None or b is None:
        return a is b
    if math.isnan(a) and math.isnan(b):
        return True
    if math.isinf(a) or math.isinf(b):
        return a == b
    return abs(a - b) <= TOL_ABS + TOL_REL * max(abs(a), abs(b))


def _igual(a, b):
    if isinstance(a, float) and isinstance(b, (int, float)) and not isinstance(b, bool):
        return _num_igual(a, float(b))
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_igual(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_igual(a[k], b[k]) for k in a)
    return a == b


def comparar(reg_py, reg_js, limite=3):
    """Devolve uma lista de textos descrevendo as primeiras diferenças."""
    dif = []
    if len(reg_py) != len(reg_js):
        dif.append(f"número de quadros: Python {len(reg_py)}, JS {len(reg_js)}")
    for qp, qj in zip(reg_py, reg_js):
        for campo in ("t", "terminou", "cursor", "tempo", "medidas", "amostra", "p"):
            if not _igual(qp[campo], qj.get(campo)):
                dif.append(f"[{qp['rotulo']}] {campo}: Python={json.dumps(qp[campo], ensure_ascii=False)[:300]}"
                           f"  JS={json.dumps(qj.get(campo), ensure_ascii=False)[:300]}")
        for campo in ("desenho", "grafico"):
            a, b = qp[campo], qj.get(campo) or []
            for k in range(max(len(a), len(b))):
                ca = a[k] if k < len(a) else None
                cb = b[k] if k < len(b) else None
                if not _igual(ca, cb):
                    ctx = a[max(0, k - 3):k]
                    dif.append(f"[{qp['rotulo']}] {campo} chamada {k} de {len(a)} (Python) / {len(b)} (JS):\n"
                               f"      antes:  {json.dumps(ctx, ensure_ascii=False)[:400]}\n"
                               f"      Python: {json.dumps(ca, ensure_ascii=False)[:400]}\n"
                               f"      JS:     {json.dumps(cb, ensure_ascii=False)[:400]}")
                    break
        if len(dif) >= limite:
            break
    return dif[:limite]


# ======================================================================= lado JS (Edge)
class EdgeJS:
    def __init__(self, url, porta_cdp):
        self.perfil = tempfile.mkdtemp(prefix="edge_paridade_")
        self.proc = subprocess.Popen([tn.EDGE, "--headless=new", "--disable-gpu", "--no-first-run",
                                      f"--remote-debugging-port={porta_cdp}", f"--user-data-dir={self.perfil}",
                                      "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        pagina = None
        for _ in range(60):
            try:
                alvos = json.load(urllib.request.urlopen(f"http://127.0.0.1:{porta_cdp}/json/list"))
                pagina = next(a for a in alvos if a["type"] == "page")
                break
            except Exception:
                time.sleep(0.5)
        if pagina is None:
            raise RuntimeError("não consegui abrir o Edge")
        self.cdp = tn.CDP(tn.WS(pagina["webSocketDebuggerUrl"]))
        self.cdp.cmd("Runtime.enable")
        self.cdp.cmd("Page.enable")
        self.cdp.cmd("Page.navigate", url=url)
        if not tn.esperar(self.cdp, "window.PARIDADE_PRONTA === true", 30):
            erro = self.cdp.js("window.PARIDADE_ERRO || ''")
            raise RuntimeError(f"testes/paridade.html não carregou. {erro}")

    def ids(self):
        return self.cdp.js("Object.keys(SIMS_JS)")

    def executar(self, ident, cen):
        txt = self.cdp.js(f"executar_paridade({json.dumps(ident)}, {json.dumps(cen)})")
        r = json.loads(txt)
        if "erro" in r:
            raise RuntimeError(r["erro"])
        return r["registro"]

    def fechar(self):
        self.proc.terminate()


def main():
    porta = next((int(a.split("=", 1)[1]) for a in sys.argv[1:] if a.startswith("--porta=")), 8765)
    porta_cdp = next((int(a.split("=", 1)[1]) for a in sys.argv[1:] if a.startswith("--porta-cdp=")), 9333)
    salvar = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--salvar=")), None)
    limite = 12 if "--detalhes" in sys.argv else 3
    pedidos = [a for a in sys.argv[1:] if not a.startswith("--")]
    classes = {cls.id: cls for _, lista in AREAS for cls in lista}

    js = EdgeJS(f"http://localhost:{porta}/testes/paridade.html", porta_cdp)
    try:
        em_js = js.ids()
        alvo = pedidos or [i for i in classes if i in em_js]
        falhas = 0
        for ident in alvo:
            if ident not in em_js:
                print(f"--    {ident:<18} ainda não existe em JS")
                continue
            cls = classes[ident]
            cens = cenarios(cls)
            so = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--so=")), None)
            if so:
                cens = [c for c in cens if so in c["nome"]]
            ruins = []
            t0 = time.perf_counter()
            cob = Cobertura(cls) if "--cobertura" in sys.argv else None
            for cen in cens:
                try:
                    if cob:
                        with cob:
                            rp = executar_py(cls, cen)
                    else:
                        rp = executar_py(cls, cen)
                except Exception as ex:
                    ruins.append((cen["nome"], [f"erro no Python: {ex!r}"]))
                    continue
                try:
                    rj = js.executar(ident, cen)
                except Exception as ex:
                    ruins.append((cen["nome"], [f"erro no JS: {ex}"]))
                    continue
                if salvar:
                    os.makedirs(salvar, exist_ok=True)
                    for lado, reg in (("py", rp), ("js", rj)):
                        with open(os.path.join(salvar, f"{ident}__{cen['nome']}__{lado}.json"), "w",
                                  encoding="utf-8") as f:
                            json.dump(reg, f, ensure_ascii=False)
                d = comparar(rp, rj, limite)
                if d:
                    ruins.append((cen["nome"], d))
            dt = time.perf_counter() - t0
            if ruins:
                falhas += 1
                print(f"FALHA {ident:<18} {len(ruins)}/{len(cens)} cenários diferentes ({dt:.1f} s)")
                for nome, d in ruins[: (len(ruins) if limite > 3 else 4)]:
                    print(f"   cenário {nome}:")
                    for linha in d:
                        print("     ", linha)
            else:
                print(f"OK    {ident:<18} {len(cens)} cenários idênticos ({dt:.1f} s)")
            if cob:
                faltam = cob.relatorio()
                tot = len(cob.possiveis)
                print(f"      cobertura: {tot - sum(1 for _ in cob.possiveis - cob.executadas)}/{tot} linhas"
                      f" da classe executadas" + (" — linhas NUNCA executadas (sem comparação com o JS):" if faltam else ""))
                for linha in faltam:
                    print("        ", linha)
        print(f"\n{len(alvo) - falhas}/{len(alvo)} simulações com paridade Python = JS")
        return 1 if falhas else 0
    finally:
        js.fechar()


if __name__ == "__main__":
    sys.exit(main())
