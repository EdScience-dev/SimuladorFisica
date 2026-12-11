"""Cenários escritos à mão para o teste de paridade (testes/paridade.py).

Os cenários automáticos (controles nos extremos, mouse em grade, tema, reinícios) não alcançam
tudo: arrastar exatamente um objeto, chegar a um estado raro etc. Quando
`py testes/paridade.py --cobertura` mostrar linhas do Python que nenhum cenário executa,
escreva aqui um cenário que passe por elas.

Formato: CENARIOS[id] = [ {"nome": ..., "acoes": [...], opcional "tema", "W", "H"}, ... ]
Ações: ["rodar", quadros, foto_a_cada], ["definir", nome, valor], ["acao", nome],
       ["ponteiro", "baixo"|"move"|"cima", x, y], ["tema", "claro"|"escuro"], ["vel", fator],
       ["reiniciar"].
A tela padrão tem 860 × 520 px.
"""

CENARIOS = {
    # histórico de trajetórias: só guarda as 6 últimas (precisa de 8 lançamentos completos para ver)
    "lancamento": [
        {"nome": "oito_lancamentos",
         "acoes": [["vel", 4.0]] + [a for k in range(8) for a in (
             ["definir", "ang", 20.0 + 8 * k], ["rodar", 260, 130], ["reiniciar"])] + [["rodar", 5, 5]]},
    ],
    # mouse antes do primeiro desenho (ainda não há geometria guardada: ponteiro sai sem fazer nada)
    "pendulo": [
        {"nome": "ponteiro_antes_de_desenhar",
         "acoes": [["ponteiro", "move", 430, 300], ["ponteiro", "baixo", 430, 300],
                   ["ponteiro", "cima", 430, 300], ["rodar", 5, 5]]},
        # arrasta a massa (20°, L = 1 m: centro em ~(545,6; 369,6)) até a vertical (θ = 0, sem o arco
        # do ângulo; ao soltar, ang0 = 2), depois para cima do ponto de suspensão (limite de 0,95π;
        # ao soltar, ang0 = 90)
        {"nome": "arrasta_vertical_e_acima",
         "acoes": [["rodar", 2, 2], ["ponteiro", "move", 545.6, 369.6], ["ponteiro", "baixo", 545.6, 369.6],
                   ["ponteiro", "move", 430, 400], ["rodar", 2, 1], ["ponteiro", "cima", 430, 400],
                   ["rodar", 20, 10],
                   ["ponteiro", "move", 430, 390], ["ponteiro", "baixo", 430, 390],
                   ["ponteiro", "move", 435, 10], ["rodar", 2, 1], ["ponteiro", "cima", 435, 10],
                   ["rodar", 30, 10]]},
    ],
    "massa_mola": [
        {"nome": "ponteiro_antes_de_desenhar",
         "acoes": [["ponteiro", "move", 560, 210], ["ponteiro", "baixo", 560, 210],
                   ["ponteiro", "cima", 560, 210], ["rodar", 5, 5]]},
        # bloco em x = 0,3 m: centro em x ≈ 627,8 px, chão em y = 234 px, lado 50 px.
        # Arrasta além dos limites (±0,55 m) para os dois lados e solta.
        {"nome": "arrasta_ate_os_limites",
         "acoes": [["rodar", 1, 1], ["ponteiro", "move", 628, 210], ["ponteiro", "baixo", 628, 210],
                   ["ponteiro", "move", 900, 210], ["rodar", 2, 1], ["ponteiro", "move", 100, 210],
                   ["rodar", 2, 1], ["ponteiro", "cima", 100, 210], ["rodar", 40, 10]]},
    ],
    # bloco já deslizando (25° > arctg 0,40) e passo com dt = 0: v não cresce e o bloco volta ao
    # repouso (ramo "v <= 0"). A interface nunca chama passo com dt = 0; aqui serve só para
    # comparar esse trecho do código entre as duas versões.
    "plano_inclinado": [
        {"nome": "passo_dt_zero",
         "acoes": [["vel", 0.0], ["rodar", 2, 1], ["vel", 1.0], ["rodar", 30, 10]]},
    ],
}
