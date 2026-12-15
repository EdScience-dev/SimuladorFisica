"""Cenários da revisão de Eletricidade (formato de testes/cenarios_extra.py).

Tela padrão 860 x 520: no campo elétrico esc = 520/3 ≈ 173,3 px/m e a origem fica em (430, 260);
na configuração "uma" a carga fica no centro, no dipolo em (326, 260) [+] e (534, 260) [−].
"""
import math

# anel de 8 cargas +2 µC (raio ≈ 0,8 m) em volta do centro: dentro do plano, o centro é um ponto de
# equilíbrio estável para uma carga de prova positiva, que fica oscilando para sempre (o rastro passa
# de 600 pontos e é cortado: del r[:100])
_ANEL = [["definir", "config", "vazio"], ["rodar", 1, 1], ["definir", "clique", "mais2"]]
for _k in range(8):
    _a = 2 * math.pi * _k / 8
    _x, _y = round(430 + 140 * math.cos(_a)), round(260 - 140 * math.sin(_a))
    _ANEL += [["ponteiro", "baixo", _x, _y], ["ponteiro", "cima", _x, _y]]

CENARIOS = {
    "campo_eletrico": [
        # mouse antes do primeiro desenho (ainda não há _geo: ponteiro e medidas não fazem nada)
        {"nome": "ele_ponteiro_antes_de_desenhar",
         "acoes": [["ponteiro", "move", 430, 300], ["ponteiro", "baixo", 430, 300],
                   ["ponteiro", "cima", 430, 300], ["rodar", 5, 5]]},
        # pega exatamente a carga central, arrasta (com troca de tema no meio) e solta fora do palco
        {"nome": "ele_arrasta_e_solta_fora",
         "acoes": [["rodar", 2, 2], ["ponteiro", "move", 430, 260], ["ponteiro", "baixo", 430, 260],
                   ["ponteiro", "move", 600, 300], ["rodar", 2, 1], ["tema", "escuro"],
                   ["ponteiro", "move", 700, 100], ["rodar", 2, 1], ["ponteiro", "cima", -5, 100],
                   ["ponteiro", "move", 400, 200], ["rodar", 5, 5]]},
        # solta fora pelos quatro lados (x < 0, y < 0, x > W, y > H) e dentro
        {"nome": "ele_solta_nos_quatro_lados",
         "acoes": [["definir", "config", "placas"], ["rodar", 2, 2]] + [
             a for (x0, y0, x1, y1) in ((343.3, 104, 400, -1), (343.3, 135.2, 861, 300),
                                        (516.7, 104, 300, 521), (516.7, 135.2, 300, 300))
             for a in (["ponteiro", "move", x0, y0], ["ponteiro", "baixo", x0, y0],
                       ["ponteiro", "move", (x0 + x1) / 2, (y0 + y1) / 2], ["rodar", 1, 1],
                       ["ponteiro", "cima", x1, y1], ["rodar", 2, 1])]},
        # só cargas negativas: as linhas saem das negativas (sentido -1, setas invertidas)
        {"nome": "ele_so_negativas",
         "acoes": [["definir", "config", "vazio"], ["rodar", 1, 1], ["definir", "clique", "menos2"],
                   ["ponteiro", "baixo", 300, 200], ["ponteiro", "baixo", 560, 330],
                   ["definir", "clique", "menos"], ["ponteiro", "baixo", 430, 100],
                   ["ponteiro", "move", 500, 260], ["rodar", 5, 5],
                   ["definir", "potencial", True], ["definir", "vetores", True], ["rodar", 3, 1],
                   ["tema", "escuro"], ["rodar", 3, 1]]},
        # cargas de prova: no dipolo (caem na negativa), saindo do palco, e "limpar"
        {"nome": "ele_provas_dipolo",
         "acoes": [["definir", "config", "dipolo"], ["rodar", 1, 1], ["definir", "clique", "prova"],
                   ["ponteiro", "baixo", 380, 200], ["ponteiro", "baixo", 300, 260],
                   ["ponteiro", "baixo", 480, 330], ["ponteiro", "baixo", 100, 60],
                   ["ponteiro", "move", 450, 300], ["rodar", 240, 20], ["ponteiro", "baixo", 430, 400],
                   ["rodar", 10, 5], ["acao", "limpar_prova"], ["rodar", 5, 5],
                   ["ponteiro", "baixo", 430, 400], ["acao", "limpar"], ["rodar", 5, 5]]},
        # anel de cargas: a carga de prova oscila por muito tempo (rastro > 600 pontos)
        {"nome": "ele_prova_no_anel",
         "acoes": _ANEL + [["definir", "clique", "prova"], ["ponteiro", "baixo", 480, 250],
                           ["ponteiro", "move", 700, 450], ["rodar", 900, 100]]},
        # muitas cargas (> 4: mapa com resolução menor) com potencial e vetores, nos dois temas,
        # e mouse sobre o mapa à direita (caixa alinhada à direita)
        {"nome": "ele_placas_potencial_vetores",
         "acoes": [["definir", "config", "placas"], ["definir", "potencial", True],
                   ["definir", "vetores", True], ["ponteiro", "move", 700, 300], ["rodar", 3, 1],
                   ["tema", "escuro"], ["rodar", 3, 1], ["ponteiro", "move", 430, 260], ["rodar", 3, 1]]},
        # mouse exatamente sobre uma carga (r² limitado a 1e-6) e no ponto de campo nulo entre
        # duas cargas iguais (campo zero: sem a seta E)
        {"nome": "ele_mouse_sobre_carga_e_campo_nulo",
         "acoes": [["definir", "config", "iguais"], ["rodar", 1, 1], ["ponteiro", "move", 326, 260],
                   ["rodar", 2, 1], ["ponteiro", "move", 430, 260], ["rodar", 2, 1],
                   ["definir", "potencial", True], ["rodar", 2, 1]]},
        # +2 µC e −2 µC exatamente no mesmo ponto (arrasta a negativa até o mesmo pixel): os campos
        # se cancelam exatamente em todo lugar (e == 0): linhas param no 1º passo, sonda sem seta,
        # vetores não aparecem, ângulo atan2(0, 0)
        {"nome": "ele_par_coincidente",
         "acoes": [["definir", "config", "vazio"], ["definir", "vetores", True], ["rodar", 1, 1],
                   ["definir", "clique", "mais2"], ["ponteiro", "baixo", 300, 200],
                   ["definir", "clique", "menos2"], ["ponteiro", "baixo", 600, 300],
                   ["ponteiro", "baixo", 600, 300], ["ponteiro", "move", 450, 250], ["rodar", 1, 1],
                   ["ponteiro", "move", 300, 200], ["rodar", 1, 1], ["ponteiro", "cima", 300, 200],
                   ["ponteiro", "move", 500, 400], ["rodar", 3, 1], ["definir", "potencial", True],
                   ["definir", "clique", "prova"], ["ponteiro", "baixo", 500, 400],
                   ["rodar", 2, 1], ["tema", "escuro"], ["rodar", 2, 1]]},
        # palco minúsculo (mapa 8 × 6 pixels; régua de 1 m maior que o palco) e palco largo e baixo,
        # com cargas de prova e passos grandes (vel 4).
        # Com H = 30 (esc = 10 px/m) os pontos da linha de campo ficam a 0,25 px um do outro e a seta
        # do meio teria exatamente 0,5 px — o limite "tam < 0.5" de Tela.seta. Aí 1 ulp de diferença
        # entre math.hypot (CPython, arredondamento correto) e Math.hypot (V8) decide se a seta sai:
        # ver EXCLUIDOS_LIBM abaixo. Com H = 33 o mesmo palco minúsculo fica longe desse fio da navalha.
        {"nome": "ele_campo_palco_minusculo_h30", "W": 40, "H": 30,
         "acoes": [["rodar", 2, 1]]},
        {"nome": "ele_palco_minusculo", "W": 40, "H": 33,
         "acoes": [["definir", "potencial", True], ["definir", "vetores", True], ["rodar", 2, 1],
                   ["definir", "clique", "prova"], ["ponteiro", "baixo", 30, 10], ["ponteiro", "move", 5, 5],
                   ["vel", 4.0], ["rodar", 30, 5]]},
        {"nome": "ele_palco_largo_baixo", "W": 1400, "H": 120, "tema": "escuro",
         "acoes": [["definir", "config", "dipolo"], ["definir", "potencial", True], ["rodar", 2, 1],
                   ["definir", "clique", "prova"], ["ponteiro", "baixo", 700, 20], ["ponteiro", "baixo", 1300, 60],
                   ["ponteiro", "move", 1200, 100], ["vel", 4.0], ["rodar", 60, 10]]},
    ],
    "circuito": [
        # muda a associação e o sentido durante a animação (fases guardadas por associação)
        {"nome": "ele_troca_assoc_e_sentido",
         "acoes": [["rodar", 30, 10], ["definir", "assoc", "paralelo"], ["rodar", 30, 10],
                   ["definir", "sentido", "real"], ["definir", "assoc", "misto"], ["rodar", 30, 10],
                   ["definir", "assoc", "serie"], ["definir", "valores", False], ["rodar", 30, 10],
                   ["tema", "escuro"], ["definir", "U", 24.0], ["definir", "R1", 1.0], ["rodar", 30, 10]]},
        # palcos extremos (antes da correção, as margens passavam do palco e o circuito ficava espelhado)
        {"nome": "ele_palco_minusculo", "W": 40, "H": 30,
         "acoes": [["rodar", 10, 5], ["definir", "assoc", "paralelo"], ["rodar", 10, 5],
                   ["definir", "assoc", "misto"], ["rodar", 10, 5]]},
        # W = 180 e H = 100 davam ZeroDivisionError em resistor() antes da correção
        {"nome": "ele_palco_w180_h100", "W": 180, "H": 100,
         "acoes": [["rodar", 10, 5], ["definir", "assoc", "paralelo"], ["rodar", 10, 5],
                   ["definir", "assoc", "misto"], ["definir", "valores", True], ["rodar", 10, 5]]},
        {"nome": "ele_palco_estreito_359", "W": 359, "H": 199,
         "acoes": [["definir", "assoc", "misto"], ["rodar", 20, 5]]},
        {"nome": "ele_palco_largo_baixo", "W": 1400, "H": 120, "tema": "escuro",
         "acoes": [["definir", "assoc", "paralelo"], ["definir", "sentido", "real"], ["rodar", 30, 10]]},
    ],
    "rc": [
        {"nome": "ele_ponteiro_antes_de_desenhar",
         "acoes": [["ponteiro", "move", 300, 100], ["ponteiro", "baixo", 300, 100], ["rodar", 5, 5]]},
        # clica na chave (pivô e pontos médios) e longe dela; cursor muda
        {"nome": "ele_clica_na_chave",
         "acoes": [["rodar", 30, 10], ["ponteiro", "move", 10, 10], ["ponteiro", "move", 379.1, 88],
                   ["ponteiro", "baixo", 379.1, 88], ["ponteiro", "cima", 379.1, 88], ["rodar", 60, 10],
                   ["ponteiro", "baixo", 379.1, 88], ["rodar", 60, 10], ["ponteiro", "baixo", 10, 10],
                   ["rodar", 10, 5]]},
        # alternância automática a cada 5τ com τ pequeno e velocidade alta
        {"nome": "ele_auto_rapido",
         "acoes": [["definir", "R", 1.0], ["definir", "C", 10.0], ["definir", "auto", True],
                   ["rodar", 120, 10], ["vel", 4.0], ["definir", "E", 1.0], ["rodar", 120, 10]]},
        # palcos extremos; no minúsculo, todo o palco fica a menos de 40 px da chave
        {"nome": "ele_palco_minusculo", "W": 40, "H": 30,
         "acoes": [["rodar", 10, 5], ["ponteiro", "move", 20, 15], ["ponteiro", "baixo", 20, 15],
                   ["rodar", 10, 5]]},
        # W = 180 dava ZeroDivisionError em resistor() antes da correção
        {"nome": "ele_palco_w180", "W": 180, "H": 300,
         "acoes": [["rodar", 20, 5], ["ponteiro", "move", 90, 50], ["ponteiro", "baixo", 90, 50],
                   ["rodar", 20, 5]]},
        {"nome": "ele_palco_largo_baixo", "W": 1400, "H": 120, "tema": "escuro",
         "acoes": [["definir", "auto", True], ["definir", "R", 1.0], ["definir", "C", 10.0],
                   ["vel", 0.1], ["rodar", 60, 10]]},
    ],
}

# Falham por diferenca da biblioteca matematica, nao da traducao (ver comentario do cenario):
# math.hypot(3282127.689053729, 963719.6427127527) = 3420689.655172414 no CPython (correto) e
# Math.hypot(...) = 3420689.6551724137 no V8, com as mesmas entradas; a seta do meio da linha
# de campo fica exatamente no limite de 0,5 px de Tela.seta.
EXCLUIDOS_LIBM = {"ele_campo_palco_minusculo_h30"}
