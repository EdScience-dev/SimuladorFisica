"""Cenários adversariais para a revisão da Termodinâmica (formato de testes/cenarios_extra.py).

Uso: py testes/paridade.py --extra=testes/cenarios_revisao/termodinamica.py gas_ideal transformacoes conducao

Gás ideal: com N ≤ 14 só existem as partículas 0…13, cujos cos/sin iniciais dão o mesmo resultado no
Windows (UCRT) e no V8. As partículas 14, 37, 48, 105, 132 e 138 recebem cos/sin diferentes no último
bit (a UCRT erra por mais de 0,5 ulp; o V8 arredonda certo), e o gás é caótico: a diferença cresce.
Por isso os cenários do gás aqui usam N = 14 (ou N = 0), e não dependem da libm.
"""

V0 = 8.314 * 300.0 / 100.0   # volume inicial das Transformacoes (L)

CENARIOS = {
    "gas_ideal": [
        # sem partículas (fora da faixa do controle): kT_medido() devolve 0, termostato não age,
        # P prevista = 0 (razão 0), histograma vazio
        {"nome": "ter_gas_sem_particulas",
         "acoes": [["rodar", 5, 5], ["definir", "N", 0], ["rodar", 30, 10],
                   ["definir", "termo", False], ["rodar", 10, 5]]},
        # velocidade 0: passo(0) volta logo (dt <= 0)
        {"nome": "ter_gas_vel_zero",
         "acoes": [["definir", "N", 14], ["vel", 0.0], ["rodar", 10, 5], ["vel", 1.0], ["rodar", 10, 5]]},
        # palco estreito: o histograma não cabe (w < 80); palco minúsculo (escala negativa)
        {"nome": "ter_gas_palco_estreito", "W": 250, "H": 200,
         "acoes": [["definir", "N", 14], ["rodar", 60, 15]]},
        {"nome": "ter_gas_palco_minusculo", "W": 60, "H": 50, "tema": "escuro",
         "acoes": [["definir", "N", 14], ["rodar", 30, 10], ["definir", "histo", False], ["rodar", 10, 5]]},
        # pistão: comprime e expande durante a corrida (vp limitado a ±0,3), sem termostato
        {"nome": "ter_gas_pistao_adiabatico",
         "acoes": [["definir", "N", 14], ["definir", "termo", False], ["rodar", 30, 10],
                   ["definir", "V", 0.5], ["rodar", 150, 15], ["definir", "V", 1.5], ["rodar", 240, 20],
                   ["definir", "V", 1.0], ["rodar", 120, 20]]},
        # pistão com termostato, temperatura alta e baixa, velocidade 4×
        {"nome": "ter_gas_pistao_termostato_4x",
         "acoes": [["definir", "N", 14], ["vel", 4.0], ["definir", "T", 1000], ["definir", "V", 0.5],
                   ["rodar", 200, 20], ["definir", "T", 100], ["definir", "V", 1.5], ["rodar", 200, 20]]},
        # muitas colisões: gás denso e quente, caixa pequena, longo; depois sem colisões
        {"nome": "ter_gas_denso_longo",
         "acoes": [["definir", "V", 0.5], ["definir", "N", 14], ["definir", "T", 1000], ["vel", 4.0],
                   ["rodar", 900, 90], ["definir", "colisoes", False], ["rodar", 300, 60]]},
        # troca de tema e de histograma no meio; reinício
        {"nome": "ter_gas_tema_histo_reinicio", "tema": "escuro",
         "acoes": [["definir", "N", 10], ["rodar", 40, 20], ["tema", "claro"], ["definir", "histo", False],
                   ["rodar", 40, 20], ["tema", "escuro"], ["definir", "histo", True], ["reiniciar"],
                   ["rodar", 40, 20]]},
        # passos enormes (vel 100): muitos subpassos de 6 ms por quadro, termostato com fator mínimo 1
        {"nome": "ter_gas_vel_100",
         "acoes": [["definir", "N", 14], ["vel", 100.0], ["definir", "V", 0.55], ["rodar", 60, 10]]},
    ],
    "transformacoes": [
        # Vf exatamente igual a V0: nada de área, de seta de trabalho nem de rótulo da área
        {"nome": "ter_tr_vf_igual_v0",
         "acoes": [["definir", "Vf", V0], ["rodar", 300, 30],
                   ["definir", "proc", "isob"], ["definir", "Vf", V0], ["rodar", 300, 60],
                   ["definir", "proc", "adia"], ["definir", "Vf", V0], ["rodar", 300, 60]]},
        # compressões (Vf < V0): τ < 0, Q < 0 na isotérmica, área vermelha, adiabática esquenta
        {"nome": "ter_tr_compressoes",
         "acoes": [["definir", "Vf", 10], ["rodar", 300, 30],
                   ["definir", "proc", "isob"], ["definir", "Vf", 10], ["rodar", 300, 30],
                   ["definir", "proc", "adia"], ["definir", "Vf", 10], ["rodar", 300, 30]]},
        # isocórica resfriando (Tf < 300) e sem mudar (Tf = 300: dQ = 0)
        {"nome": "ter_tr_isocorica_fria_e_parada", "tema": "escuro",
         "acoes": [["definir", "proc", "isoc"], ["definir", "Tf", 100], ["rodar", 300, 30],
                   ["definir", "Tf", 300], ["rodar", 300, 60], ["definir", "isotermas", False],
                   ["rodar", 10, 5]]},
        # troca de tema no meio do processo; vel 0,1 (passos minúsculos: dQ e dW pequenos)
        {"nome": "ter_tr_tema_e_lento",
         "acoes": [["definir", "proc", "adia"], ["definir", "Vf", 50], ["vel", 0.1], ["rodar", 30, 10],
                   ["tema", "escuro"], ["rodar", 30, 10], ["tema", "claro"], ["vel", 1.0], ["rodar", 300, 50]]},
        # palcos estreitos e baixos (diagrama some; cilindro alto/baixo)
        {"nome": "ter_tr_palco_baixo", "W": 1200, "H": 160,
         "acoes": [["definir", "Vf", 50], ["rodar", 300, 50]]},
        {"nome": "ter_tr_palco_limite", "W": 405, "H": 300, "tema": "escuro",
         "acoes": [["definir", "proc", "isob"], ["rodar", 300, 50]]},
    ],
    "conducao": [
        # vel enorme: mais de 2000 passos por quadro (limite), sobra acumulada em acum
        {"nome": "ter_cond_limite_2000_passos",
         "acoes": [["vel", 3000.0], ["rodar", 20, 5], ["definir", "dir", "isolada"], ["rodar", 20, 5]]},
        # passos menores que h (acum < h na maioria dos quadros)
        {"nome": "ter_cond_vel_lenta",
         "acoes": [["definir", "mat", "vidro"], ["vel", 0.1], ["rodar", 60, 10]]},
        # fontes mudando durante a corrida (não reiniciam), ponta isolada e de volta
        {"nome": "ter_cond_fontes_mudando", "tema": "escuro",
         "acoes": [["definir", "mat", "aluminio"], ["rodar", 60, 20], ["definir", "Tq", 200], ["definir", "Tf", 40],
                   ["rodar", 60, 20], ["definir", "dir", "isolada"], ["rodar", 120, 30],
                   ["definir", "Tq", 40], ["definir", "dir", "fria"], ["rodar", 120, 30],
                   ["tema", "claro"], ["definir", "perfil", False], ["rodar", 10, 5]]},
        # cada material com reinício e unidades de tempo (min, h, dias) longo
        {"nome": "ter_cond_materiais_longo",
         "acoes": [["vel", 8.0], ["definir", "mat", "inox"], ["rodar", 300, 100], ["reiniciar"],
                   ["definir", "mat", "madeira"], ["rodar", 300, 100], ["definir", "mat", "ferro"],
                   ["rodar", 300, 100]]},
        # palco baixo: perfil não cabe (gy1 - gy0 <= 60); palco estreito
        {"nome": "ter_cond_palco_baixo", "W": 860, "H": 200,
         "acoes": [["rodar", 30, 10]]},
        {"nome": "ter_cond_palco_estreito", "W": 300, "H": 520, "tema": "escuro",
         "acoes": [["definir", "dir", "isolada"], ["rodar", 30, 10]]},
    ],
}

# Cenários que falham só porque cos/sin da libm do Windows (CPython) difere do V8 no último bit.
EXCLUIDOS_LIBM = set()
