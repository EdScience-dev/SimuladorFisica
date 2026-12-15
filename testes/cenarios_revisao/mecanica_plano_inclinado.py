"""Cenários adversariais para plano_inclinado (revisão independente)."""
import math

_varredura = [["rodar", 1, 1]]
for _ang in range(0, 61):
    _t = math.tan(math.radians(_ang))
    _varredura.append(["definir", "ang", float(_ang)])
    for _d in (-0.01, 0.0, 0.01):
        _mu = round(_t + _d, 2)
        if 0 <= _mu <= 1:
            # limiar estático (mue) com muc = 0
            _varredura += [["definir", "muc", 0.0], ["definir", "mue", _mu], ["rodar", 1, 1]]
            # limiar cinético (muc) com mue = 0
            _varredura += [["definir", "mue", 0.0], ["definir", "muc", _mu], ["rodar", 1, 1]]

CENARIOS = {
    "plano_inclinado": [
        {"nome": "varredura_limiares", "acoes": _varredura},
        # 45° com μe = 1 e μc = 1: empate exato Px = N (tg 45° = 1)
        {"nome": "empate_45",
         "acoes": [["definir", "ang", 45.0], ["definir", "mue", 1.0], ["definir", "muc", 1.0], ["rodar", 30, 10],
                   ["definir", "mue", 0.0], ["rodar", 30, 10], ["definir", "muc", 0.0], ["rodar", 30, 10]]},
        # valores fora do passo do slider: empates de arredondamento no rótulo θ e em fmt
        {"nome": "fora_do_passo",
         "acoes": [["definir", "ang", 2.5], ["rodar", 3, 1], ["definir", "ang", 0.5], ["rodar", 3, 1],
                   ["definir", "ang", 0.573], ["rodar", 3, 1],
                   ["definir", "ang", 12.5], ["rodar", 3, 1], ["definir", "m", 1.25], ["rodar", 3, 1],
                   ["definir", "m", 0.125], ["rodar", 3, 1], ["definir", "mue", 0.125], ["rodar", 3, 1],
                   ["definir", "ang", 90.0], ["rodar", 3, 1], ["definir", "ang", -10.0], ["rodar", 3, 1]]},
        # sem atrito: Fat = 0 (sem seta), tema escuro, sem valores/componentes
        {"nome": "sem_atrito_escuro", "tema": "escuro",
         "acoes": [["definir", "mue", 0.0], ["definir", "muc", 0.0], ["definir", "valores", False],
                   ["rodar", 20, 5], ["definir", "comp", False], ["rodar", 20, 5], ["tema", "claro"],
                   ["rodar", 20, 5], ["definir", "valores", True], ["rodar", 300, 50]]},
        # ângulo 0 (sem arco, Px = 0, Fat = 0)
        {"nome": "angulo_zero_temas",
         "acoes": [["definir", "ang", 0.0], ["rodar", 5, 5], ["tema", "escuro"], ["rodar", 5, 5],
                   ["definir", "valores", False], ["rodar", 5, 5]]},
        # palco minúsculo e degenerado
        {"nome": "palco_minimo", "W": 1, "H": 1, "acoes": [["rodar", 30, 10], ["tema", "escuro"], ["rodar", 5, 5]]},
        {"nome": "palco_zero_altura", "W": 300, "H": 0, "acoes": [["rodar", 10, 5], ["tema", "escuro"], ["rodar", 5, 5]]},
        {"nome": "palco_zero_largura", "W": 0, "H": 300, "acoes": [["rodar", 10, 5]]},
        {"nome": "palco_alto_estreito", "W": 120, "H": 900,
         "acoes": [["definir", "ang", 60.0], ["definir", "m", 0.5], ["rodar", 60, 10]]},
        # passos enormes: ultrapassa o fim de uma vez
        {"nome": "vel_enorme",
         "acoes": [["vel", 500.0], ["rodar", 3, 1], ["reiniciar"], ["vel", 37.3], ["rodar", 10, 1]]},
        # combinações extremas
        {"nome": "extremos_combinados",
         "acoes": [["definir", "ang", 60.0], ["definir", "m", 10.0], ["definir", "mue", 1.0],
                   ["definir", "muc", 1.0], ["rodar", 200, 20], ["definir", "muc", 0.0], ["rodar", 200, 20],
                   ["definir", "m", 0.5], ["definir", "ang", 1.0], ["definir", "mue", 0.0], ["rodar", 400, 40]]},
        # trocar comp/valores (não reiniciam) com o bloco deslizando e depois de chegar
        {"nome": "caixas_durante",
         "acoes": [["vel", 4.0], ["rodar", 20, 5], ["definir", "comp", False], ["rodar", 20, 5],
                   ["definir", "valores", False], ["rodar", 200, 50], ["definir", "comp", True],
                   ["tema", "escuro"], ["rodar", 5, 5], ["ponteiro", "baixo", 400, 300],
                   ["ponteiro", "move", 450, 300], ["ponteiro", "cima", 450, 300], ["rodar", 5, 5]]},
    ],
}
