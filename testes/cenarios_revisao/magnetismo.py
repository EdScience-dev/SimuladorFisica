"""Cenários adversariais para a revisão de Magnetismo (formato de testes/cenarios_extra.py).

Tela padrão 860 x 520.
  imas:            esc = 1300 px/m, origem (430, 260). Em "atracao"/"repulsao" os ímãs ficam em
                   x = 313 e 547; o polo norte do ímã "um" fica em (488,5; 260).
  campo_corrente:  esc = 1733,3 px/m, origem (430, 260); o fio do modo "fio" fica em (430, 260).
  lorentz:         esc = 1040 px/m (altura 0,5 m).
"""

_GRADE_ESC = 1300.0


def _px(x, y, esc=_GRADE_ESC, ox=430.0, oy=260.0):
    return [ox + x * esc, oy - y * esc]


CENARIOS = {
    "imas": [
        # ponteiro antes do primeiro desenho (sem _geo): ponteiro() retorna sem fazer nada
        {"nome": "mag_ponteiro_antes_de_desenhar",
         "acoes": [["ponteiro", "move", 430, 260], ["ponteiro", "baixo", 430, 260],
                   ["ponteiro", "cima", 430, 260], ["rodar", 3, 1]]},
        # mouse exatamente sobre o polo norte: campo_de com r2 < 4e-6 (medidas, sem bússola)
        {"nome": "mag_mouse_no_polo",
         "acoes": [["rodar", 2, 1], ["ponteiro", "move", 488.5, 260], ["rodar", 2, 1],
                   ["ponteiro", "move", 488.5, 260.5], ["rodar", 1, 1],
                   ["ponteiro", "move", 371.5, 260], ["rodar", 1, 1]]},
        # Terra: limalha e bússolas (dentro() do círculo), bússola de teste dentro e fora, arraste
        {"nome": "mag_terra_limalha_bussolas_arraste",
         "acoes": [["definir", "config", "terra"], ["definir", "limalha", True], ["definir", "bussolas", True],
                   ["rodar", 2, 1], ["ponteiro", "move", 450, 260], ["rodar", 1, 1],
                   ["ponteiro", "move", 700, 100], ["rodar", 1, 1],
                   ["ponteiro", "baixo", 450, 270], ["ponteiro", "move", 520, 300], ["rodar", 2, 1],
                   ["ponteiro", "cima", 520, 300], ["acao", "inverter"], ["acao", "girar"], ["rodar", 2, 1]]},
        # Terra no tema escuro (rótulos N/S mag. sem selo), palco estreito
        {"nome": "mag_terra_escuro_estreito", "tema": "escuro", "W": 360, "H": 300,
         "acoes": [["definir", "config", "terra"], ["definir", "bussolas", True], ["rodar", 2, 1],
                   ["ponteiro", "move", 100, 60], ["rodar", 1, 1], ["tema", "claro"], ["rodar", 1, 1]]},
        # ímã em U: braço e base (dentro), limalha e bússolas, arraste, girar e inverter
        {"nome": "mag_u_bracos_base_arraste",
         "acoes": [["definir", "config", "u"], ["definir", "limalha", True], ["definir", "bussolas", True],
                   ["rodar", 2, 1],
                   ["ponteiro", "move", 469, 260], ["rodar", 1, 1],          # braço
                   ["ponteiro", "move", 430, 338], ["rodar", 1, 1],          # base
                   ["ponteiro", "move", 430, 270], ["rodar", 1, 1],          # vão entre os braços
                   ["ponteiro", "baixo", 430, 338], ["ponteiro", "move", 600, 200], ["rodar", 2, 1],
                   ["ponteiro", "cima", 600, 200], ["acao", "girar"], ["rodar", 1, 1],
                   ["acao", "inverter"], ["rodar", 1, 1], ["tema", "escuro"], ["rodar", 1, 1]]},
        # dois ímãs: arrasta o da direita para cima do outro (polos coincidentes: r2 limitado na
        # força), passa por perto, gira e inverte o último tocado
        {"nome": "mag_ima_sobre_ima",
         "acoes": [["definir", "config", "atracao"], ["rodar", 2, 1],
                   ["ponteiro", "move", 547, 260], ["ponteiro", "baixo", 547, 260],
                   ["ponteiro", "move", 400, 260], ["rodar", 1, 1],
                   ["ponteiro", "move", 313, 260], ["rodar", 1, 1],
                   ["ponteiro", "move", 330, 262], ["rodar", 1, 1],
                   ["ponteiro", "cima", 330, 262], ["acao", "girar"], ["rodar", 1, 1],
                   ["acao", "inverter"], ["rodar", 1, 1],
                   ["ponteiro", "baixo", 330, 262], ["ponteiro", "move", 700, 450], ["rodar", 1, 1],
                   ["ponteiro", "cima", 700, 450], ["rodar", 2, 1]]},
        # repulsão com limalha e bússolas enquanto arrasta (traçado grosseiro), intensidade extrema
        {"nome": "mag_repulsao_arraste_limalha",
         "acoes": [["definir", "config", "repulsao"], ["definir", "limalha", True], ["definir", "bussolas", True],
                   ["definir", "intens", 2.0], ["rodar", 2, 1],
                   ["ponteiro", "baixo", 313, 260], ["ponteiro", "move", 330, 200], ["rodar", 1, 1],
                   ["definir", "intens", 0.2], ["ponteiro", "move", 360, 150], ["rodar", 1, 1],
                   ["ponteiro", "cima", 360, 150], ["rodar", 1, 1]]},
        # ímãs muito afastados (força < 1e-4: sem seta) e muito perto, girados (seta para o lado)
        {"nome": "mag_forca_fraca_e_girada",
         "acoes": [["definir", "config", "atracao"], ["rodar", 1, 1],
                   ["ponteiro", "baixo", 547, 260], ["ponteiro", "move", 850, 20], ["rodar", 1, 1],
                   ["ponteiro", "cima", 850, 20], ["ponteiro", "baixo", 313, 260],
                   ["ponteiro", "move", 10, 510], ["rodar", 1, 1], ["ponteiro", "cima", 10, 510],
                   ["acao", "girar"], ["rodar", 1, 1],
                   ["ponteiro", "baixo", 10, 510], ["ponteiro", "move", 820, 70], ["rodar", 1, 1],
                   ["ponteiro", "cima", 820, 70], ["rodar", 1, 1]]},
    ],
    "campo_corrente": [
        {"nome": "mag_cc_ponteiro_antes_de_desenhar",
         "acoes": [["ponteiro", "move", 430, 260], ["ponteiro", "baixo", 100, 100],
                   ["ponteiro", "cima", 100, 100], ["rodar", 2, 1]]},
        # arrasta o fio para fora do palco e solta: o fio é removido (cada borda)
        {"nome": "mag_cc_remove_fio_fora",
         "acoes": [["definir", "config", "mesmo"], ["rodar", 2, 1],
                   ["ponteiro", "move", 360.7, 260], ["ponteiro", "baixo", 360.7, 260],
                   ["ponteiro", "move", -20, 100], ["rodar", 1, 1], ["ponteiro", "cima", -20, 100],
                   ["rodar", 1, 1], ["ponteiro", "baixo", 499.3, 260], ["ponteiro", "move", 870, 530],
                   ["ponteiro", "cima", 870, 530], ["rodar", 1, 1],
                   ["ponteiro", "move", 300, 300], ["rodar", 1, 1]]},
        # vazio: só a Terra (linhas retas), cliques adicionando fios dos dois tipos, fio no mouse
        {"nome": "mag_cc_vazio_terra_cliques",
         "acoes": [["definir", "config", "vazio"], ["definir", "terra", True], ["rodar", 2, 1],
                   ["ponteiro", "move", 300, 300], ["rodar", 1, 1],
                   ["ponteiro", "baixo", 300, 300], ["ponteiro", "cima", 300, 300],
                   ["definir", "clique", "entra"], ["ponteiro", "baixo", 560, 220],
                   ["ponteiro", "cima", 560, 220], ["ponteiro", "move", 560, 220], ["rodar", 1, 1],
                   ["ponteiro", "baixo", 565, 222], ["ponteiro", "move", 420, 230], ["rodar", 1, 1],
                   ["ponteiro", "cima", 420, 230], ["ponteiro", "move", 425, 232], ["rodar", 1, 1],
                   ["definir", "terra", False], ["rodar", 1, 1]]},
        # vazio sem Terra: camada sem linhas nem bússolas; medidas sem fio
        {"nome": "mag_cc_vazio_sem_nada",
         "acoes": [["definir", "config", "vazio"], ["rodar", 2, 1], ["ponteiro", "move", 200, 200],
                   ["rodar", 1, 1], ["acao", "inverter"], ["rodar", 1, 1]]},
        # solenoide: inverter (N/S trocam de lado), arrastar um fio, mouse no centro, Terra
        {"nome": "mag_cc_solenoide_inverter_arrastar",
         "acoes": [["definir", "config", "solenoide"], ["rodar", 2, 1], ["acao", "inverter"],
                   ["rodar", 1, 1], ["ponteiro", "move", 430, 260], ["rodar", 1, 1],
                   ["ponteiro", "baixo", 291.3, 199.3], ["ponteiro", "move", 200, 400], ["rodar", 1, 1],
                   ["ponteiro", "cima", 200, 400], ["definir", "terra", True], ["definir", "i", 20],
                   ["rodar", 1, 1], ["ponteiro", "baixo", 200, 400], ["ponteiro", "move", -5, 400],
                   ["ponteiro", "cima", -5, 400], ["rodar", 1, 1]]},
        # espira: arrasta um fio (elipse inclinada), tira um (sem elipse), põe de volta
        {"nome": "mag_cc_espira_inclinada",
         "acoes": [["definir", "config", "espira"], ["rodar", 2, 1],
                   ["ponteiro", "baixo", 430, 173.3], ["ponteiro", "move", 520, 150], ["rodar", 1, 1],
                   ["ponteiro", "cima", 520, 150], ["ponteiro", "move", 430, 340], ["rodar", 1, 1],
                   ["ponteiro", "baixo", 430, 346.7], ["ponteiro", "move", 430, 600],
                   ["ponteiro", "cima", 430, 600], ["rodar", 1, 1], ["ponteiro", "baixo", 300, 400],
                   ["ponteiro", "cima", 300, 400], ["rodar", 1, 1]]},
        # mouse sobre o fio (r2 limitado) e o fio no tema escuro, palco estreito
        {"nome": "mag_cc_mouse_no_fio_escuro", "tema": "escuro", "W": 360, "H": 300,
         "acoes": [["rodar", 2, 1], ["ponteiro", "move", 180, 150], ["rodar", 1, 1],
                   ["ponteiro", "move", 181, 150], ["rodar", 1, 1], ["ponteiro", "move", 355, 10],
                   ["rodar", 1, 1]]},
    ],
    "forca_fio": [
        # inverter bateria e campo ao mesmo tempo, atrito que segura a barra, B = 0
        {"nome": "mag_ff_inverter_e_atrito",
         "acoes": [["rodar", 30, 10], ["acao", "inverter"], ["rodar", 60, 20], ["definir", "B", 0.3],
                   ["rodar", 60, 20], ["definir", "mu", 0.5], ["definir", "i", 0.5], ["rodar", 60, 20],
                   ["definir", "B", 0], ["rodar", 30, 10], ["acao", "inverter"], ["definir", "B", -1],
                   ["definir", "i", 20], ["rodar", 200, 40]]},
        {"nome": "mag_ff_estreito_escuro", "tema": "escuro", "W": 360, "H": 300,
         "acoes": [["acao", "inverter"], ["rodar", 60, 20], ["definir", "B", 1], ["rodar", 60, 20]]},
    ],
    "fios_paralelos": [
        # distância mínima com atração forte (limite da curvatura pelo vão), i1 = 0, i2 = 0
        {"nome": "mag_fp_extremos",
         "acoes": [["definir", "d", 1], ["definir", "i1", 20], ["definir", "i2", 20], ["rodar", 60, 20],
                   ["definir", "i2", -20], ["rodar", 60, 20], ["definir", "i1", 0], ["rodar", 30, 10],
                   ["definir", "i1", -0.5], ["definir", "i2", 0], ["rodar", 30, 10],
                   ["definir", "d", 20], ["definir", "i2", 0.5], ["rodar", 30, 10]]},
        {"nome": "mag_fp_estreito", "W": 300, "H": 260,
         "acoes": [["definir", "d", 20], ["rodar", 30, 10], ["definir", "i1", -20], ["rodar", 30, 10]]},
    ],
    "lorentz": [
        # espectrômetro: várias partículas voltam pela borda e deixam marcas (mais de 8: só as
        # últimas 8 ficam); depois apagar
        {"nome": "mag_lz_espectrometro_marcas",
         "acoes": [["definir", "regiao", "metade"]]
                  + sum(([["definir", "part", p], ["rodar", 200, 100], ["reiniciar"], ["definir", "v", v],
                          ["rodar", 200, 100]]
                         for p, v in (("proton", 1.0), ("deuteron", 2.0), ("alfa", 3.0),
                                      ("antiproton", 2.0), ("neutron", 2.0), ("proton", 4.0))), [])
                  + [["acao", "limpar"], ["rodar", 10, 5]]},
        # espectrômetro com B negativo e campo E, palco estreito escuro
        {"nome": "mag_lz_espectrometro_B_negativo", "tema": "escuro", "W": 390, "H": 330,
         "acoes": [["definir", "regiao", "metade"], ["definir", "B", -30], ["rodar", 300, 50],
                   ["definir", "E", 3000], ["rodar", 300, 50]]},
        # órbita fechada por muito tempo: rastro passa de 900 pontos e é cortado (v = 5 × 10⁵ m/s
        # anda ~17 mm por quadro, um ponto novo por quadro; R ≈ 10 cm cabe no palco)
        {"nome": "mag_lz_orbita_longa",
         "acoes": [["definir", "v", 5], ["definir", "B", 50], ["rodar", 1000, 100], ["vel", 4.0],
                   ["rodar", 400, 100]]},
        # seletor de velocidades: E = vB (passa reto) e B pequeno (|B| <= 0,5 sem símbolos)
        {"nome": "mag_lz_seletor",
         "acoes": [["definir", "B", 20], ["definir", "E", 4000], ["rodar", 200, 50],
                   ["definir", "B", 0], ["rodar", 50, 25], ["definir", "vetores", False], ["rodar", 10, 5]]},
    ],
}


# Palco minúsculo e palco largo e baixo em todas as simulações (escalas negativas ou quase nulas,
# laços de símbolos sem nenhuma volta, camadas de 40 x 30 px).
_PALCOS = [("mini", 40, 30), ("faixa", 1400, 120)]
for _ident, _acoes in (
        ("imas", [["definir", "config", "repulsao"], ["definir", "limalha", True], ["definir", "bussolas", True],
                  ["rodar", 2, 1], ["ponteiro", "move", 20, 15], ["ponteiro", "baixo", 20, 15],
                  ["ponteiro", "move", 5, 5], ["rodar", 1, 1], ["tema", "escuro"], ["ponteiro", "cima", 5, 5],
                  ["rodar", 1, 1]]),
        ("campo_corrente", [["definir", "config", "solenoide"], ["definir", "terra", True], ["rodar", 2, 1],
                            ["ponteiro", "move", 20, 15], ["ponteiro", "baixo", 20, 15],
                            ["ponteiro", "move", 30, 10], ["rodar", 1, 1], ["tema", "escuro"],
                            ["ponteiro", "cima", 30, 10], ["rodar", 1, 1]]),
        ("forca_fio", [["rodar", 30, 10], ["acao", "inverter"], ["definir", "B", 0.7], ["rodar", 60, 20]]),
        ("fios_paralelos", [["rodar", 30, 10], ["definir", "i2", -15], ["rodar", 30, 10]]),
        ("lorentz", [["rodar", 30, 10], ["definir", "regiao", "metade"], ["definir", "E", 10000],
                     ["rodar", 60, 20]])):
    for _nome, _W, _H in _PALCOS:
        CENARIOS[_ident].append({"nome": f"mag_palco_{_nome}_{_ident}", "W": _W, "H": _H,
                                 "acoes": _acoes})

# troca de tema no meio do arraste (a camada em cache tem de ser refeita nas duas versões)
CENARIOS["imas"].append(
    {"nome": "mag_tema_durante_arraste",
     "acoes": [["definir", "config", "atracao"], ["definir", "bussolas", True], ["rodar", 2, 1],
               ["ponteiro", "baixo", 313, 260], ["ponteiro", "move", 300, 200], ["rodar", 1, 1],
               ["tema", "escuro"], ["ponteiro", "move", 290, 190], ["rodar", 1, 1], ["tema", "claro"],
               ["ponteiro", "baixo", 547, 260], ["ponteiro", "move", 560, 300], ["rodar", 1, 1],
               ["ponteiro", "cima", 560, 300], ["ponteiro", "cima", 560, 300], ["rodar", 1, 1]]})
CENARIOS["campo_corrente"].append(
    {"nome": "mag_cc_config_durante_arraste",
     "acoes": [["rodar", 2, 1], ["ponteiro", "baixo", 430, 260], ["ponteiro", "move", 500, 300],
               ["definir", "config", "opostos"], ["ponteiro", "move", 520, 310], ["rodar", 1, 1],
               ["ponteiro", "cima", -10, -10], ["rodar", 1, 1], ["tema", "escuro"], ["rodar", 1, 1]]})
