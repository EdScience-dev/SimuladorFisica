// ARQUIVO GERADO AUTOMATICAMENTE por ferramentas/exportar_dados.py — não edite à mão.
// Textos, controles e configuração do gráfico de cada simulação, lidos das classes Python
// em sims/. Para mudar um texto ou um controle, edite o Python e rode:
//     py ferramentas/exportar_dados.py
var DADOS = {
 "areas": [
  [
   "Mecânica",
   [
    "lancamento",
    "pendulo",
    "massa_mola",
    "plano_inclinado",
    "colisoes"
   ]
  ],
  [
   "Eletricidade",
   [
    "campo_eletrico",
    "circuito",
    "rc"
   ]
  ],
  [
   "Magnetismo",
   [
    "imas",
    "campo_corrente",
    "forca_fio",
    "fios_paralelos",
    "lorentz"
   ]
  ],
  [
   "Eletromagnetismo",
   [
    "inducao",
    "gerador"
   ]
  ],
  [
   "Ondas e Óptica",
   [
    "corda",
    "interferencia",
    "refracao",
    "lentes"
   ]
  ],
  [
   "Termodinâmica",
   [
    "gas_ideal",
    "transformacoes",
    "conducao"
   ]
  ]
 ],
 "sims": {
  "lancamento": {
   "id": "lancamento",
   "titulo": "Lançamento oblíquo",
   "area": "Mecânica",
   "resumo": "Um projétil é lançado com velocidade e ângulo escolhidos. Na horizontal o movimento é uniforme; na vertical, uniformemente variado por causa da gravidade.",
   "teoria": "\n<p>O lançamento oblíquo é a soma de dois movimentos independentes. A velocidade inicial\n$v_0$ se divide em uma componente horizontal e uma vertical:</p>\n$$v_{0x} = v_0\\cos\\theta \\qquad v_{0y} = v_0\\,\\mathrm{sen}\\,\\theta$$\n<h3>Horizontal: movimento uniforme (MU)</h3>\n<p>Sem resistência do ar, nada acelera o projétil na horizontal: $v_x$ é constante.</p>\n$$x = v_{0x}\\,t$$\n<h3>Vertical: movimento uniformemente variado (MUV)</h3>\n<p>A gravidade freia o projétil na subida e o acelera na descida.</p>\n$$y = h_0 + v_{0y}\\,t - \\frac{g\\,t^2}{2} \\qquad v_y = v_{0y} - g\\,t$$\n<h3>Alcance e altura máxima (lançado do chão)</h3>\n$$A = \\frac{v_0^2\\,\\mathrm{sen}\\,2\\theta}{g} \\qquad H = \\frac{v_0^2\\,\\mathrm{sen}^2\\theta}{2g}$$\n<p class=\"nota\">Os pontos do rastro são marcados a cada 0,1 s. Repare que eles ficam igualmente\nespaçados na horizontal (MU), mas não na vertical (MUV).</p>\n",
   "desafios": [
    "Mantenha $v_0$ fixo e teste 30°, 45° e 60°. Qual ângulo dá o maior alcance?",
    "Compare 30° com 60° (ângulos complementares). O que acontece com o alcance? E com o tempo de voo?",
    "Troque a Terra pela Lua com o mesmo lançamento. Quantas vezes o alcance aumenta? Compare com $g_T/g_L$.",
    "Ligue a resistência do ar. O ângulo de maior alcance continua sendo 45°?",
    "No ponto mais alto da trajetória, a velocidade é zero? Observe os vetores."
   ],
   "dica": "",
   "grafico": {
    "series": [
     [
      "altura y (m)",
      "#0F7A71"
     ],
     [
      "vy (m/s)",
      "#A65E08"
     ]
    ],
    "janela": null
   },
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "slider",
     "nome": "v0",
     "rotulo": "Velocidade inicial",
     "valor": 20,
     "reinicia": true,
     "minimo": 1,
     "maximo": 40,
     "passo": 0.5,
     "unidade": "m/s",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "ang",
     "rotulo": "Ângulo de lançamento",
     "valor": 45,
     "reinicia": true,
     "minimo": 0,
     "maximo": 90,
     "passo": 1,
     "unidade": "°",
     "casas": 0
    },
    {
     "tipo": "slider",
     "nome": "h0",
     "rotulo": "Altura inicial",
     "valor": 0,
     "reinicia": true,
     "minimo": 0,
     "maximo": 30,
     "passo": 1,
     "unidade": "m",
     "casas": 0
    },
    {
     "tipo": "escolha",
     "nome": "g",
     "rotulo": "Gravidade",
     "valor": 9.8,
     "reinicia": true,
     "opcoes": [
      [
       9.8,
       "Terra (9,8 m/s²)"
      ],
      [
       1.62,
       "Lua (1,62 m/s²)"
      ],
      [
       3.71,
       "Marte (3,71 m/s²)"
      ],
      [
       24.8,
       "Júpiter (24,8 m/s²)"
      ]
     ]
    },
    {
     "tipo": "caixa",
     "nome": "ar",
     "rotulo": "Resistência do ar",
     "valor": false,
     "reinicia": true
    },
    {
     "tipo": "caixa",
     "nome": "vetores",
     "rotulo": "Mostrar vetores de velocidade",
     "valor": true,
     "reinicia": false
    },
    {
     "tipo": "caixa",
     "nome": "comparar",
     "rotulo": "Manter trajetórias anteriores",
     "valor": true,
     "reinicia": false
    },
    {
     "tipo": "acao",
     "nome": "limpar",
     "rotulo": "Apagar trajetórias anteriores",
     "valor": null,
     "reinicia": false
    }
   ]
  },
  "pendulo": {
   "id": "pendulo",
   "titulo": "Pêndulo simples",
   "area": "Mecânica",
   "resumo": "Uma massa presa a um fio oscila sob a ação da gravidade. Descubra do que o período depende e do que ele não depende.",
   "teoria": "\n<p>Quando o pêndulo é afastado da vertical, a componente do peso ao longo da trajetória,\n$P\\,\\mathrm{sen}\\,\\theta$, puxa a massa de volta. É a <b>força restauradora</b>.</p>\n$$F_{rest} = -\\,m\\,g\\,\\mathrm{sen}\\,\\theta$$\n<h3>Período para pequenas oscilações</h3>\n<p>Para ângulos pequenos (até uns 15°), $\\mathrm{sen}\\,\\theta \\approx \\theta$ e o movimento\né um MHS, com período:</p>\n$$T = 2\\pi\\sqrt{\\frac{L}{g}}$$\n<p>Repare que a massa <b>não aparece</b> na fórmula.</p>\n<h3>Energia</h3>\n$$E_c = \\frac{m v^2}{2} \\qquad E_p = m\\,g\\,L\\,(1-\\cos\\theta) \\qquad E_m = E_c + E_p$$\n<p class=\"nota\">Para ângulos grandes, o período real fica maior que o previsto pela fórmula.\nCompare o \"T medido\" com o \"T teórico\" a 10° e a 80°.</p>\n",
   "desafios": [
    "Mude a massa durante a oscilação. O período muda?",
    "Quadruplique o comprimento (0,5 m → 2 m). O que acontece com o período?",
    "Leve o pêndulo para a Lua. Quanto vale o período lá?",
    "Compare o T medido com o T teórico a 10°, 45° e 80°. A partir de que ângulo a fórmula falha?",
    "Ligue o amortecimento. Para onde vai a energia mecânica?"
   ],
   "dica": "Arraste a massa para mudar o ângulo",
   "grafico": {
    "series": [
     [
      "θ (graus)",
      "#0F7A71"
     ]
    ],
    "janela": 10
   },
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "slider",
     "nome": "L",
     "rotulo": "Comprimento do fio",
     "valor": 1.0,
     "reinicia": true,
     "minimo": 0.2,
     "maximo": 3.0,
     "passo": 0.05,
     "unidade": "m",
     "casas": 2
    },
    {
     "tipo": "slider",
     "nome": "ang0",
     "rotulo": "Ângulo inicial",
     "valor": 20,
     "reinicia": true,
     "minimo": 2,
     "maximo": 90,
     "passo": 1,
     "unidade": "°",
     "casas": 0
    },
    {
     "tipo": "slider",
     "nome": "m",
     "rotulo": "Massa",
     "valor": 1.0,
     "reinicia": false,
     "minimo": 0.1,
     "maximo": 5.0,
     "passo": 0.1,
     "unidade": "kg",
     "casas": 1
    },
    {
     "tipo": "escolha",
     "nome": "g",
     "rotulo": "Gravidade",
     "valor": 9.8,
     "reinicia": true,
     "opcoes": [
      [
       9.8,
       "Terra (9,8 m/s²)"
      ],
      [
       1.62,
       "Lua (1,62 m/s²)"
      ],
      [
       3.71,
       "Marte (3,71 m/s²)"
      ],
      [
       24.8,
       "Júpiter (24,8 m/s²)"
      ]
     ]
    },
    {
     "tipo": "slider",
     "nome": "b",
     "rotulo": "Amortecimento (atrito com o ar)",
     "valor": 0,
     "reinicia": false,
     "minimo": 0,
     "maximo": 0.5,
     "passo": 0.01,
     "unidade": "1/s",
     "casas": 2
    },
    {
     "tipo": "caixa",
     "nome": "forcas",
     "rotulo": "Mostrar forças",
     "valor": true,
     "reinicia": false
    }
   ]
  },
  "massa_mola": {
   "id": "massa_mola",
   "titulo": "Sistema massa-mola",
   "area": "Mecânica",
   "resumo": "Um bloco preso a uma mola oscila em movimento harmônico simples (MHS). Acompanhe a troca entre energia cinética e potencial elástica.",
   "teoria": "\n<p>A mola exerce uma força proporcional à deformação $x$ e sempre contrária a ela\n(<b>Lei de Hooke</b>):</p>\n$$F = -k\\,x$$\n<p>Com essa força restauradora, o bloco executa um <b>movimento harmônico simples</b>:</p>\n$$x(t) = A\\cos(\\omega t) \\qquad \\omega = \\sqrt{\\frac{k}{m}} \\qquad T = 2\\pi\\sqrt{\\frac{m}{k}}$$\n<h3>Energia</h3>\n$$E_c = \\frac{m v^2}{2} \\qquad E_p = \\frac{k x^2}{2} \\qquad E_m = \\frac{k A^2}{2}$$\n<p>Sem atrito, a energia mecânica é constante: nos extremos ela é toda potencial e, no\ncentro, toda cinética.</p>\n<p class=\"nota\">O período não depende da amplitude, só de $m$ e $k$.</p>\n",
   "desafios": [
    "Dobre a amplitude. O período muda? E a energia mecânica, aumenta quantas vezes?",
    "Quadruplique a massa. O período dobra?",
    "Onde a velocidade é máxima? E a aceleração? Use o gráfico e as medidas.",
    "Ligue o atrito. Observe as barras de energia: para onde vai a energia perdida?"
   ],
   "dica": "Arraste o bloco para esticar ou comprimir a mola",
   "grafico": {
    "series": [
     [
      "x (m)",
      "#0F7A71"
     ],
     [
      "v (m/s)",
      "#A65E08"
     ]
    ],
    "janela": 10
   },
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "slider",
     "nome": "k",
     "rotulo": "Constante elástica k",
     "valor": 20,
     "reinicia": false,
     "minimo": 5,
     "maximo": 100,
     "passo": 1,
     "unidade": "N/m",
     "casas": 0
    },
    {
     "tipo": "slider",
     "nome": "m",
     "rotulo": "Massa do bloco",
     "valor": 1,
     "reinicia": false,
     "minimo": 0.2,
     "maximo": 5,
     "passo": 0.1,
     "unidade": "kg",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "A",
     "rotulo": "Amplitude inicial",
     "valor": 0.3,
     "reinicia": true,
     "minimo": 0.05,
     "maximo": 0.5,
     "passo": 0.01,
     "unidade": "m",
     "casas": 2
    },
    {
     "tipo": "slider",
     "nome": "b",
     "rotulo": "Atrito (amortecimento)",
     "valor": 0,
     "reinicia": false,
     "minimo": 0,
     "maximo": 2,
     "passo": 0.05,
     "unidade": "kg/s",
     "casas": 2
    },
    {
     "tipo": "caixa",
     "nome": "energia",
     "rotulo": "Mostrar barras de energia",
     "valor": true,
     "reinicia": false
    },
    {
     "tipo": "caixa",
     "nome": "forca",
     "rotulo": "Mostrar força e velocidade",
     "valor": true,
     "reinicia": false
    }
   ]
  },
  "plano_inclinado": {
   "id": "plano_inclinado",
   "titulo": "Plano inclinado com atrito",
   "area": "Mecânica",
   "resumo": "Um bloco sobre uma rampa. Decomponha o peso, compare com o atrito estático máximo e descubra o ângulo em que o bloco começa a deslizar.",
   "teoria": "\n<p>O peso $P = m\\,g$ se decompõe em uma componente <b>paralela</b> à rampa, que tende a fazer o\nbloco descer, e uma <b>perpendicular</b>, equilibrada pela normal:</p>\n$$P_x = P\\,\\mathrm{sen}\\,\\theta \\qquad P_y = P\\cos\\theta = N$$\n<h3>Atrito</h3>\n<p>Parado, o atrito estático se ajusta até um valor máximo. Deslizando, vale o atrito cinético:</p>\n$$f_{e,\\,max} = \\mu_e\\,N \\qquad f_c = \\mu_c\\,N$$\n<p>O bloco começa a deslizar quando $P_x > \\mu_e N$, isto é, quando:</p>\n$$\\mathrm{tg}\\,\\theta > \\mu_e$$\n<h3>Aceleração ao deslizar</h3>\n$$a = g\\,(\\mathrm{sen}\\,\\theta - \\mu_c\\cos\\theta)$$\n<p class=\"nota\">A massa se cancela na aceleração. Blocos leves e pesados descem juntos se os\ncoeficientes forem iguais.</p>\n",
   "desafios": [
    "Com μe = 0,40, aumente o ângulo devagar. Em que ângulo o bloco começa a deslizar? Confira com tg θ = μe.",
    "Mude a massa e compare a aceleração. Ela depende de m?",
    "Com o bloco parado, o atrito vale μe·N? Compare 'Atrito atual' com 'Atrito estático máximo'.",
    "Zere os atritos. A aceleração vira g·sen θ?"
   ],
   "dica": "",
   "grafico": {
    "series": [
     [
      "v (m/s)",
      "#0F7A71"
     ],
     [
      "posição s (m)",
      "#A65E08"
     ]
    ],
    "janela": null
   },
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "slider",
     "nome": "ang",
     "rotulo": "Ângulo da rampa",
     "valor": 25,
     "reinicia": true,
     "minimo": 0,
     "maximo": 60,
     "passo": 1,
     "unidade": "°",
     "casas": 0
    },
    {
     "tipo": "slider",
     "nome": "m",
     "rotulo": "Massa do bloco",
     "valor": 2,
     "reinicia": true,
     "minimo": 0.5,
     "maximo": 10,
     "passo": 0.1,
     "unidade": "kg",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "mue",
     "rotulo": "Coef. de atrito estático μe",
     "valor": 0.4,
     "reinicia": true,
     "minimo": 0,
     "maximo": 1,
     "passo": 0.01,
     "unidade": "",
     "casas": 2
    },
    {
     "tipo": "slider",
     "nome": "muc",
     "rotulo": "Coef. de atrito cinético μc",
     "valor": 0.3,
     "reinicia": true,
     "minimo": 0,
     "maximo": 1,
     "passo": 0.01,
     "unidade": "",
     "casas": 2
    },
    {
     "tipo": "caixa",
     "nome": "comp",
     "rotulo": "Mostrar componentes do peso",
     "valor": true,
     "reinicia": false
    },
    {
     "tipo": "caixa",
     "nome": "valores",
     "rotulo": "Mostrar valores das forças",
     "valor": true,
     "reinicia": false
    }
   ]
  },
  "colisoes": {
   "id": "colisoes",
   "titulo": "Colisões em uma dimensão",
   "area": "Mecânica",
   "resumo": "Dois carrinhos colidem em um trilho sem atrito. A quantidade de movimento total se conserva sempre; a energia cinética, só nas colisões elásticas.",
   "teoria": "\n<p>A <b>quantidade de movimento</b> (momento linear) de um corpo é:</p>\n$$\\vec p = m\\,\\vec v$$\n<p>Em uma colisão, as forças entre os carrinhos são internas ao sistema. Por isso o momento\ntotal se conserva:</p>\n$$m_1 v_1 + m_2 v_2 = m_1 v_1' + m_2 v_2'$$\n<h3>Coeficiente de restituição</h3>\n$$e = \\frac{\\text{velocidade de afastamento}}{\\text{velocidade de aproximação}} = \\frac{v_2' - v_1'}{v_1 - v_2}$$\n<p>Se $e = 1$, a colisão é <b>elástica</b> e a energia cinética se conserva. Se $e = 0$, é\n<b>perfeitamente inelástica</b>: os carrinhos saem grudados e a perda de energia é a maior\npossível. Entre os dois, a colisão é <b>parcialmente elástica</b>.</p>\n",
   "desafios": [
    "Com massas iguais, $e = 1$ e o carrinho 2 parado, o que acontece? (Pense no bilhar.)",
    "Faça m1 muito maior que m2 em uma colisão elástica. Com que velocidade sai o carrinho leve?",
    "Com $e = 0$, quanta energia cinética é perdida? Para onde ela vai?",
    "Em todas as situações, observe a linha 'p total' no gráfico. Ela muda na colisão?"
   ],
   "dica": "",
   "grafico": {
    "series": [
     [
      "v1 (m/s)",
      "#0F7A71"
     ],
     [
      "v2 (m/s)",
      "#A65E08"
     ],
     [
      "p total (kg·m/s)",
      "#1C2129"
     ]
    ],
    "janela": null
   },
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "slider",
     "nome": "m1",
     "rotulo": "Massa do carrinho 1",
     "valor": 2,
     "reinicia": true,
     "minimo": 0.5,
     "maximo": 10,
     "passo": 0.5,
     "unidade": "kg",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "v1",
     "rotulo": "Velocidade inicial 1",
     "valor": 6,
     "reinicia": true,
     "minimo": -10,
     "maximo": 10,
     "passo": 0.5,
     "unidade": "m/s",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "m2",
     "rotulo": "Massa do carrinho 2",
     "valor": 2,
     "reinicia": true,
     "minimo": 0.5,
     "maximo": 10,
     "passo": 0.5,
     "unidade": "kg",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "v2",
     "rotulo": "Velocidade inicial 2",
     "valor": 0,
     "reinicia": true,
     "minimo": -10,
     "maximo": 10,
     "passo": 0.5,
     "unidade": "m/s",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "e",
     "rotulo": "Coef. de restituição e",
     "valor": 1,
     "reinicia": true,
     "minimo": 0,
     "maximo": 1,
     "passo": 0.05,
     "unidade": "",
     "casas": 2
    },
    {
     "tipo": "caixa",
     "nome": "barras",
     "rotulo": "Mostrar barras de momento e energia",
     "valor": true,
     "reinicia": false
    }
   ]
  },
  "campo_eletrico": {
   "id": "campo_eletrico",
   "titulo": "Campo elétrico de cargas pontuais",
   "area": "Eletricidade",
   "resumo": "Monte uma distribuição de cargas e veja as linhas de campo, o mapa do potencial e como uma carga de prova é empurrada pelo campo.",
   "teoria": "\n<p>Uma carga $Q$ cria ao seu redor um <b>campo elétrico</b>. Em um ponto à distância $d$:</p>\n$$E = \\frac{k\\,|Q|}{d^2} \\qquad k = 8{,}99\\times10^{9}\\ \\mathrm{N\\,m^2/C^2}$$\n<p>O campo aponta para <b>fora</b> das cargas positivas e para <b>dentro</b> das negativas. Com\nvárias cargas, os campos se somam como vetores (superposição).</p>\n<h3>Força sobre uma carga</h3>\n$$\\vec F = q\\,\\vec E$$\n<h3>Potencial elétrico</h3>\n<p>O potencial é uma grandeza escalar (não tem direção):</p>\n$$V = \\frac{k\\,Q}{d}$$\n<p>As faixas mais marcadas no mapa do potencial são <b>equipotenciais</b>: linhas de mesmo $V$. Elas\ncruzam as linhas de campo sempre em ângulo reto.</p>\n<p class=\"nota\">As linhas de campo nunca se cruzam. Onde elas estão mais juntas, o campo é mais\nintenso.</p>\n",
   "desafios": [
    "Passe o mouse em pontos a 0,5 m e a 1 m de uma carga isolada. O campo cai pela metade ou a um quarto?",
    "No dipolo, procure um ponto onde o campo seja zero. Ele existe? E com duas cargas positivas?",
    "Nas placas paralelas, compare o campo em vários pontos entre as placas. O que você percebe?",
    "Solte cargas de prova perto do dipolo. A trajetória segue exatamente a linha de campo? Por quê?",
    "Ligue o mapa do potencial. Onde ficam as equipotenciais em relação às linhas de campo?"
   ],
   "dica": "Arraste as cargas · clique para adicionar · solte fora do palco para remover",
   "grafico": null,
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "escolha",
     "nome": "config",
     "rotulo": "Configuração inicial",
     "valor": "uma",
     "reinicia": true,
     "opcoes": [
      [
       "uma",
       "Uma carga positiva"
      ],
      [
       "dipolo",
       "Dipolo (+ e −)"
      ],
      [
       "iguais",
       "Duas cargas positivas"
      ],
      [
       "placas",
       "Placas paralelas (capacitor)"
      ],
      [
       "vazio",
       "Vazio (monte a sua)"
      ]
     ]
    },
    {
     "tipo": "escolha",
     "nome": "clique",
     "rotulo": "Clique no palco para…",
     "valor": "mais",
     "reinicia": false,
     "opcoes": [
      [
       "mais",
       "adicionar carga +1 µC"
      ],
      [
       "menos",
       "adicionar carga −1 µC"
      ],
      [
       "mais2",
       "adicionar carga +2 µC"
      ],
      [
       "menos2",
       "adicionar carga −2 µC"
      ],
      [
       "prova",
       "soltar uma carga de prova (+)"
      ]
     ]
    },
    {
     "tipo": "caixa",
     "nome": "linhas",
     "rotulo": "Linhas de campo",
     "valor": true,
     "reinicia": false
    },
    {
     "tipo": "caixa",
     "nome": "vetores",
     "rotulo": "Vetores do campo (grade)",
     "valor": false,
     "reinicia": false
    },
    {
     "tipo": "caixa",
     "nome": "potencial",
     "rotulo": "Mapa do potencial e equipotenciais",
     "valor": false,
     "reinicia": false
    },
    {
     "tipo": "acao",
     "nome": "limpar_prova",
     "rotulo": "Remover cargas de prova",
     "valor": null,
     "reinicia": false
    },
    {
     "tipo": "acao",
     "nome": "limpar",
     "rotulo": "Remover todas as cargas",
     "valor": null,
     "reinicia": false
    }
   ]
  },
  "circuito": {
   "id": "circuito",
   "titulo": "Lei de Ohm e associação de resistores",
   "area": "Eletricidade",
   "resumo": "Uma bateria alimenta três resistores em série, em paralelo ou em associação mista. Veja a corrente em cada ramo, a tensão em cada resistor e quem esquenta mais.",
   "teoria": "\n<p>A <b>1ª Lei de Ohm</b> relaciona a tensão $U$ sobre um resistor, sua resistência $R$ e a\ncorrente $i$ que o atravessa:</p>\n$$U = R\\,i$$\n<p>A potência dissipada (efeito Joule) é:</p>\n$$P = U\\,i = R\\,i^2 = \\frac{U^2}{R}$$\n<h3>Associação em série</h3>\n<p>A mesma corrente passa por todos; as tensões se somam.</p>\n$$R_{eq} = R_1 + R_2 + R_3$$\n<h3>Associação em paralelo</h3>\n<p>Todos ficam sob a mesma tensão; as correntes se somam (lei dos nós).</p>\n$$\\frac{1}{R_{eq}} = \\frac{1}{R_1} + \\frac{1}{R_2} + \\frac{1}{R_3}$$\n<h3>Associação mista (R1 em série com R2 ∥ R3)</h3>\n$$R_{eq} = R_1 + \\frac{R_2\\,R_3}{R_2 + R_3}$$\n<p class=\"nota\">As bolinhas mostram o movimento das cargas: quanto mais rápidas, maior a corrente.\nO brilho avermelhado dos resistores indica a potência dissipada.</p>\n",
   "desafios": [
    "Em série, qual resistor esquenta mais: o de maior ou o de menor resistência? E em paralelo?",
    "No paralelo, some as correntes dos três ramos. O resultado bate com a corrente total? (Lei dos nós.)",
    "No paralelo, a $R_{eq}$ é maior ou menor que o menor dos resistores?",
    "Na associação mista, qual resistor recebe a corrente total?",
    "Troque o sentido para 'real (elétrons)'. O que muda no desenho? E nos valores?"
   ],
   "dica": "",
   "grafico": null,
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "escolha",
     "nome": "assoc",
     "rotulo": "Associação",
     "valor": "serie",
     "reinicia": false,
     "opcoes": [
      [
       "serie",
       "Série"
      ],
      [
       "paralelo",
       "Paralelo"
      ],
      [
       "misto",
       "Mista: R1 + (R2 ∥ R3)"
      ]
     ]
    },
    {
     "tipo": "slider",
     "nome": "U",
     "rotulo": "Tensão da bateria",
     "valor": 12,
     "reinicia": false,
     "minimo": 1,
     "maximo": 24,
     "passo": 0.5,
     "unidade": "V",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "R1",
     "rotulo": "Resistor R1",
     "valor": 10,
     "reinicia": false,
     "minimo": 1,
     "maximo": 100,
     "passo": 1,
     "unidade": "Ω",
     "casas": 0
    },
    {
     "tipo": "slider",
     "nome": "R2",
     "rotulo": "Resistor R2",
     "valor": 20,
     "reinicia": false,
     "minimo": 1,
     "maximo": 100,
     "passo": 1,
     "unidade": "Ω",
     "casas": 0
    },
    {
     "tipo": "slider",
     "nome": "R3",
     "rotulo": "Resistor R3",
     "valor": 30,
     "reinicia": false,
     "minimo": 1,
     "maximo": 100,
     "passo": 1,
     "unidade": "Ω",
     "casas": 0
    },
    {
     "tipo": "escolha",
     "nome": "sentido",
     "rotulo": "Sentido da corrente mostrado",
     "valor": "conv",
     "reinicia": false,
     "opcoes": [
      [
       "conv",
       "Convencional (cargas +)"
      ],
      [
       "real",
       "Real (elétrons)"
      ]
     ]
    },
    {
     "tipo": "caixa",
     "nome": "valores",
     "rotulo": "Mostrar valores nos resistores",
     "valor": true,
     "reinicia": false
    }
   ]
  },
  "rc": {
   "id": "rc",
   "titulo": "Carga e descarga de um capacitor (RC)",
   "area": "Eletricidade",
   "resumo": "Um capacitor se carrega através de um resistor. Mude a chave para descarregá-lo e descubra o papel da constante de tempo τ = RC.",
   "teoria": "\n<p>Um capacitor armazena carga elétrica. A carga $q$ é proporcional à tensão entre as placas:</p>\n$$q = C\\,V_C$$\n<h3>Carga</h3>\n<p>Ligado à bateria através de $R$, o capacitor não se carrega instantaneamente:</p>\n$$V_C(t) = E\\left(1 - e^{-t/\\tau}\\right) \\qquad \\tau = R\\,C$$\n<h3>Descarga</h3>\n$$V_C(t) = V_0\\,e^{-t/\\tau}$$\n<p>A corrente é máxima no início e cai exponencialmente: $i = V_R / R$.</p>\n<h3>O significado de τ</h3>\n<p>Após $1\\tau$ o capacitor atinge cerca de <b>63%</b> da carga final; após $5\\tau$, mais de\n<b>99%</b>. Na prática, considera-se \"carregado\" depois de 5τ.</p>\n<p class=\"nota\">A cada instante, a tensão da bateria se divide entre o resistor e o capacitor:\n$E = V_R + V_C$ durante a carga.</p>\n",
   "desafios": [
    "Com R = 10 kΩ e C = 100 µF, quanto vale τ? Meça no gráfico o tempo para chegar a 63% de E.",
    "Dobre R. O capacitor carrega mais rápido ou mais devagar? E se dobrar C?",
    "Durante a carga, some $V_R + V_C$ em vários instantes. O que você obtém?",
    "Na descarga, a corrente muda de sentido? Observe o sinal de VR (proporcional a i) no gráfico.",
    "Ligue 'Alternar a chave sozinho' e observe a forma de onda de Vc."
   ],
   "dica": "Clique na chave para alternar entre carga e descarga",
   "grafico": {
    "series": [
     [
      "Vc (V)",
      "#0F7A71"
     ],
     [
      "VR = R·i (V)",
      "#A65E08"
     ]
    ]
   },
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "slider",
     "nome": "E",
     "rotulo": "Tensão da bateria E",
     "valor": 10,
     "reinicia": false,
     "minimo": 1,
     "maximo": 20,
     "passo": 0.5,
     "unidade": "V",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "R",
     "rotulo": "Resistência R",
     "valor": 10,
     "reinicia": false,
     "minimo": 1,
     "maximo": 100,
     "passo": 1,
     "unidade": "kΩ",
     "casas": 0
    },
    {
     "tipo": "slider",
     "nome": "C",
     "rotulo": "Capacitância C",
     "valor": 100,
     "reinicia": false,
     "minimo": 10,
     "maximo": 1000,
     "passo": 10,
     "unidade": "µF",
     "casas": 0
    },
    {
     "tipo": "acao",
     "nome": "chave",
     "rotulo": "Alternar a chave (carga ⇄ descarga)",
     "valor": null,
     "reinicia": false
    },
    {
     "tipo": "caixa",
     "nome": "auto",
     "rotulo": "Alternar a chave sozinho a cada 5τ",
     "valor": false,
     "reinicia": false
    }
   ]
  },
  "imas": {
   "id": "imas",
   "titulo": "Ímãs, linhas de campo e bússolas",
   "area": "Magnetismo",
   "resumo": "Todo ímã tem polo norte e polo sul. Arraste ímãs, veja as linhas de campo, a limalha de ferro e as bússolas, e descubra por que a bússola aponta para o norte.",
   "teoria": "\n<p>Um ímã cria ao seu redor um <b>campo magnético</b> $\\vec B$, medido em tesla (T). As linhas de\ncampo saem do <b>polo norte</b> e chegam ao <b>polo sul</b>. Por dentro do ímã elas continuam do sul\npara o norte: as linhas magnéticas são sempre <b>fechadas</b>.</p>\n<h3>Interação entre polos</h3>\n<p>Polos de mesmo nome se <b>repelem</b>; polos de nomes diferentes se <b>atraem</b>. A força cai\nrapidamente com a distância.</p>\n<h3>Bússola</h3>\n<p>A agulha é um pequeno ímã que se alinha ao campo: o seu polo norte (vermelho) aponta no\nsentido de $\\vec B$, tangente às linhas de campo. A limalha de ferro faz o mesmo: cada grão vira um\npequeno ímã e se alinha.</p>\n<h3>Inseparabilidade dos polos</h3>\n<p>Partindo um ímã ao meio, não se obtém um polo isolado: cada pedaço vira um ímã completo, com norte\ne sul.</p>\n<p class=\"nota\">A Terra se comporta como um grande ímã. O norte da bússola aponta para o norte\ngeográfico porque ali existe um polo <b>sul magnético</b>. Os polos magnéticos e geográficos não\ncoincidem (cerca de 11° de diferença).</p>\n",
   "desafios": [
    "Ligue a limalha de ferro. Onde ela fica mais concentrada e alinhada? O que isso indica sobre o campo?",
    "Passe a bússola de teste em volta de um ímã. Perto do polo norte do ímã, para onde aponta o norte da agulha?",
    "Ponha dois ímãs frente a frente e inverta um deles. Quando há atração e quando há repulsão?",
    "Aproxime os ímãs à metade da distância. A força apenas dobra ou aumenta muito mais?",
    "No ímã em U, como ficam as linhas entre os polos? Por que esse formato é usado em motores e alto-falantes?",
    "No modo Terra, o norte da bússola aponta para qual polo magnético?"
   ],
   "dica": "Arraste os ímãs · passe o mouse para usar a bússola de teste",
   "grafico": null,
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "escolha",
     "nome": "config",
     "rotulo": "Configuração",
     "valor": "um",
     "reinicia": true,
     "opcoes": [
      [
       "um",
       "Um ímã em barra"
      ],
      [
       "atracao",
       "Dois ímãs: polos diferentes frente a frente"
      ],
      [
       "repulsao",
       "Dois ímãs: polos iguais frente a frente"
      ],
      [
       "u",
       "Ímã em U (ferradura)"
      ],
      [
       "terra",
       "A Terra como um grande ímã"
      ]
     ]
    },
    {
     "tipo": "slider",
     "nome": "intens",
     "rotulo": "Intensidade dos ímãs",
     "valor": 1.0,
     "reinicia": false,
     "minimo": 0.2,
     "maximo": 2.0,
     "passo": 0.1,
     "unidade": "×",
     "casas": 1
    },
    {
     "tipo": "caixa",
     "nome": "linhas",
     "rotulo": "Linhas de campo",
     "valor": true,
     "reinicia": false
    },
    {
     "tipo": "caixa",
     "nome": "limalha",
     "rotulo": "Limalha de ferro",
     "valor": false,
     "reinicia": false
    },
    {
     "tipo": "caixa",
     "nome": "bussolas",
     "rotulo": "Bússolas espalhadas",
     "valor": false,
     "reinicia": false
    },
    {
     "tipo": "caixa",
     "nome": "forcas",
     "rotulo": "Força entre os ímãs",
     "valor": true,
     "reinicia": false
    },
    {
     "tipo": "acao",
     "nome": "inverter",
     "rotulo": "Inverter o último ímã tocado (troca N e S)",
     "valor": null,
     "reinicia": false
    },
    {
     "tipo": "acao",
     "nome": "girar",
     "rotulo": "Girar 90° o último ímã tocado",
     "valor": null,
     "reinicia": false
    }
   ]
  },
  "campo_corrente": {
   "id": "campo_corrente",
   "titulo": "Campo magnético de correntes (Oersted)",
   "area": "Magnetismo",
   "resumo": "Em 1820, Oersted viu uma bússola desviar perto de um fio com corrente. Veja o campo de um fio, de dois fios, de uma espira e de um solenoide.",
   "teoria": "\n<p>Toda corrente elétrica cria um campo magnético ao seu redor. Esta foi a descoberta de\n<b>Oersted</b> (1820) que uniu a eletricidade e o magnetismo.</p>\n<h3>Fio retilíneo longo</h3>\n<p>As linhas de campo são circunferências centradas no fio. A intensidade a uma distância $d$:</p>\n$$B = \\frac{\\mu_0\\, i}{2\\pi\\, d} \\qquad \\mu_0 = 4\\pi\\times10^{-7}\\ \\mathrm{T\\,m/A}$$\n<p>O sentido é dado pela <b>regra da mão direita</b>: o polegar aponta no sentido da corrente e os\ndedos se curvam no sentido das linhas de campo. Aqui, ⊙ é corrente saindo da tela (campo\nanti-horário) e ⊗ é corrente entrando (campo horário).</p>\n<h3>Espira circular (no centro)</h3>\n$$B = \\frac{\\mu_0\\, i}{2R}$$\n<h3>Solenoide</h3>\n<p>Muitas espiras enfileiradas criam um campo quase <b>uniforme</b> no interior, como o de um ímã em\nbarra, com polo norte em uma ponta e sul na outra:</p>\n$$B = \\mu_0\\, n\\, i \\qquad n = \\frac{N}{\\ell}\\ \\text{(espiras por metro)}$$\n<p class=\"nota\">Nas vistas em corte da espira e do solenoide, cada fio é tratado como um fio\nretilíneo longo, então os valores são aproximados. As linhas foram desenhadas com espaçamento\nproporcional ao campo: onde elas se apertam, B é maior. Ligue o campo da Terra para refazer o experimento de Oersted: longe do fio\nas bússolas apontam para o norte; perto dele, seguem o campo do fio.</p>\n",
   "desafios": [
    "Com um fio, meça B a 1 cm, 2 cm e 4 cm. Como B varia com a distância? Confira com μ0·i/(2π·d).",
    "Ligue o campo da Terra. A que distância do fio o campo da corrente fica igual ao da Terra?",
    "Dois fios com correntes no mesmo sentido: o que acontece com o campo no ponto entre eles? E com correntes opostas?",
    "No solenoide, compare o campo dentro e fora. Qual ponta é o polo norte? Inverta a corrente e veja.",
    "Monte o seu: adicione vários fios lado a lado com a mesma corrente. O que você construiu?"
   ],
   "dica": "Arraste os fios · clique para adicionar · solte fora do palco para remover",
   "grafico": null,
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "escolha",
     "nome": "config",
     "rotulo": "Configuração",
     "valor": "fio",
     "reinicia": true,
     "opcoes": [
      [
       "fio",
       "Um fio retilíneo"
      ],
      [
       "mesmo",
       "Dois fios, correntes no mesmo sentido"
      ],
      [
       "opostos",
       "Dois fios, correntes opostas"
      ],
      [
       "espira",
       "Espira circular (vista em corte)"
      ],
      [
       "solenoide",
       "Solenoide (vista em corte)"
      ],
      [
       "vazio",
       "Vazio (monte o seu)"
      ]
     ]
    },
    {
     "tipo": "slider",
     "nome": "i",
     "rotulo": "Corrente em cada fio",
     "valor": 5,
     "reinicia": false,
     "minimo": 0.5,
     "maximo": 20,
     "passo": 0.5,
     "unidade": "A",
     "casas": 1
    },
    {
     "tipo": "escolha",
     "nome": "clique",
     "rotulo": "Clique no palco para…",
     "valor": "sai",
     "reinicia": false,
     "opcoes": [
      [
       "sai",
       "adicionar fio ⊙ (corrente saindo)"
      ],
      [
       "entra",
       "adicionar fio ⊗ (corrente entrando)"
      ]
     ]
    },
    {
     "tipo": "caixa",
     "nome": "linhas",
     "rotulo": "Linhas de campo",
     "valor": true,
     "reinicia": false
    },
    {
     "tipo": "caixa",
     "nome": "bussolas",
     "rotulo": "Bússolas espalhadas",
     "valor": true,
     "reinicia": false
    },
    {
     "tipo": "caixa",
     "nome": "terra",
     "rotulo": "Somar o campo da Terra (23 µT para cima = norte)",
     "valor": false,
     "reinicia": false
    },
    {
     "tipo": "acao",
     "nome": "inverter",
     "rotulo": "Inverter o sentido de todas as correntes",
     "valor": null,
     "reinicia": false
    }
   ]
  },
  "forca_fio": {
   "id": "forca_fio",
   "titulo": "Força magnética sobre um fio (trilhos)",
   "area": "Magnetismo",
   "resumo": "Uma barra metálica fecha o circuito sobre dois trilhos, dentro de um campo magnético. A corrente na barra sofre a força F = B·i·L e a barra começa a andar.",
   "teoria": "\n<p>Um fio com corrente dentro de um campo magnético sofre uma força. Para um trecho reto de\ncomprimento $L$, perpendicular ao campo:</p>\n$$F = B\\,i\\,L$$\n<p>Em geral, $F = B\\,i\\,L\\,\\mathrm{sen}\\,\\theta$, onde $\\theta$ é o ângulo entre o fio e o campo.</p>\n<h3>Direção e sentido</h3>\n<p>A força é perpendicular ao fio e ao campo. Use a <b>regra da mão direita espalmada</b> (\"regra\ndo tapa\"): polegar no sentido da corrente, os outros dedos no sentido de $\\vec B$; a força sai da\npalma da mão.</p>\n<p>É a mesma força de Lorentz que age em cada carga em movimento dentro do fio, somada sobre todas\nelas.</p>\n<p class=\"nota\">Este é o princípio do <b>motor elétrico</b>, do alto-falante e do canhão de trilhos\n(railgun). ⊗ = campo entrando na tela; ⊙ = campo saindo.</p>\n",
   "desafios": [
    "Inverta a bateria. O que acontece com a força? E se você inverter o campo B?",
    "E se inverter a bateria e o campo ao mesmo tempo?",
    "Dobre a corrente. A aceleração dobra? (Cuidado com o atrito.)",
    "Com atrito, existe uma corrente mínima para a barra começar a andar? Calcule e teste: B·i·L = μ·m·g.",
    "Confira o sentido da força com a regra da mão direita espalmada."
   ],
   "dica": "",
   "grafico": {
    "series": [
     [
      "v (m/s)",
      "#0F7A71"
     ],
     [
      "x (m)",
      "#A65E08"
     ]
    ],
    "janela": null
   },
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "slider",
     "nome": "B",
     "rotulo": "Campo B (negativo = entrando ⊗)",
     "valor": -0.3,
     "reinicia": false,
     "minimo": -1,
     "maximo": 1,
     "passo": 0.01,
     "unidade": "T",
     "casas": 2
    },
    {
     "tipo": "slider",
     "nome": "i",
     "rotulo": "Corrente",
     "valor": 2,
     "reinicia": false,
     "minimo": 0,
     "maximo": 20,
     "passo": 0.5,
     "unidade": "A",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "L",
     "rotulo": "Distância entre os trilhos L",
     "valor": 0.15,
     "reinicia": true,
     "minimo": 0.05,
     "maximo": 0.3,
     "passo": 0.01,
     "unidade": "m",
     "casas": 2
    },
    {
     "tipo": "slider",
     "nome": "m",
     "rotulo": "Massa da barra",
     "valor": 0.1,
     "reinicia": true,
     "minimo": 0.01,
     "maximo": 0.5,
     "passo": 0.01,
     "unidade": "kg",
     "casas": 2
    },
    {
     "tipo": "slider",
     "nome": "mu",
     "rotulo": "Atrito barra-trilho μ",
     "valor": 0.05,
     "reinicia": false,
     "minimo": 0,
     "maximo": 0.5,
     "passo": 0.01,
     "unidade": "",
     "casas": 2
    },
    {
     "tipo": "caixa",
     "nome": "regra",
     "rotulo": "Mostrar a regra da mão (i, B, F)",
     "valor": true,
     "reinicia": false
    },
    {
     "tipo": "acao",
     "nome": "inverter",
     "rotulo": "Inverter a bateria (sentido da corrente)",
     "valor": null,
     "reinicia": false
    }
   ]
  },
  "fios_paralelos": {
   "id": "fios_paralelos",
   "titulo": "Força entre fios paralelos",
   "area": "Magnetismo",
   "resumo": "Dois fios com corrente se atraem ou se repelem: cada um está dentro do campo magnético do outro. Foi com esse efeito que o ampère foi definido.",
   "teoria": "\n<p>O fio 1 cria um campo magnético no lugar onde está o fio 2:</p>\n$$B_1 = \\frac{\\mu_0\\, i_1}{2\\pi\\, d}$$\n<p>O fio 2, com corrente $i_2$, sofre a força $F = B_1\\, i_2\\, L$. Então, por metro de fio:</p>\n$$\\frac{F}{L} = \\frac{\\mu_0\\, i_1\\, i_2}{2\\pi\\, d}$$\n<h3>Atração ou repulsão</h3>\n<p>Correntes no <b>mesmo sentido</b> se <b>atraem</b>; correntes em <b>sentidos opostos</b> se\n<b>repelem</b> (o contrário das cargas elétricas!).</p>\n<h3>Ação e reação</h3>\n<p>A força do fio 1 no fio 2 tem o mesmo módulo e sentido oposto à do fio 2 no fio 1, mesmo que as\ncorrentes sejam diferentes (3ª lei de Newton).</p>\n<p class=\"nota\">Até 2019, o ampère era definido assim: a corrente que, em dois fios paralelos\nseparados por 1 m, produz uma força de $2\\times10^{-7}$ N por metro. A curvatura dos fios no desenho\né exagerada para ficar visível.</p>\n",
   "desafios": [
    "Com as correntes no mesmo sentido, os fios se atraem ou se repelem? E com sentidos opostos?",
    "Dobre só i1. A força no fio 2 dobra? E a força no fio 1?",
    "Reduza a distância pela metade. O que acontece com a força?",
    "Calcule a força por metro entre dois fios a 1 m com 1 A cada. Compare com a antiga definição do ampère.",
    "Observe os símbolos do campo do fio 1: de que lado do fio 1 o campo entra na tela?"
   ],
   "dica": "",
   "grafico": null,
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "slider",
     "nome": "i1",
     "rotulo": "Corrente no fio 1 (+ para cima)",
     "valor": 10,
     "reinicia": false,
     "minimo": -20,
     "maximo": 20,
     "passo": 0.5,
     "unidade": "A",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "i2",
     "rotulo": "Corrente no fio 2 (+ para cima)",
     "valor": 10,
     "reinicia": false,
     "minimo": -20,
     "maximo": 20,
     "passo": 0.5,
     "unidade": "A",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "d",
     "rotulo": "Distância entre os fios",
     "valor": 5,
     "reinicia": false,
     "minimo": 1,
     "maximo": 20,
     "passo": 0.5,
     "unidade": "cm",
     "casas": 1
    },
    {
     "tipo": "caixa",
     "nome": "campo",
     "rotulo": "Mostrar o campo do fio 1",
     "valor": true,
     "reinicia": false
    }
   ]
  },
  "lorentz": {
   "id": "lorentz",
   "titulo": "Carga em campo magnético",
   "area": "Magnetismo",
   "resumo": "Uma partícula carregada entra em um campo magnético uniforme e passa a fazer um movimento circular. Veja como o raio depende da massa, da carga, da velocidade e de B.",
   "teoria": "\n<p>Uma carga $q$ que se move com velocidade $v$ perpendicular a um campo magnético $B$ sofre a\n<b>força magnética</b> (força de Lorentz):</p>\n$$F = |q|\\,v\\,B$$\n<p>A força é sempre perpendicular à velocidade (regra da mão direita). Por isso ela muda a\n<b>direção</b> do movimento, mas não o módulo da velocidade: o movimento é circular e uniforme.</p>\n<h3>Raio e período</h3>\n<p>A força magnética faz o papel de resultante centrípeta, $|q|vB = mv^2/R$:</p>\n$$R = \\frac{m\\,v}{|q|\\,B} \\qquad T = \\frac{2\\pi m}{|q|\\,B}$$\n<p>O período não depende da velocidade!</p>\n<h3>Seletor de velocidades</h3>\n<p>Com um campo elétrico $E$ perpendicular a $B$, a força elétrica $qE$ pode cancelar a magnética.\nSó passam em linha reta as partículas com:</p>\n$$v = \\frac{E}{B}$$\n<p class=\"nota\">⊙ = campo saindo da tela; ⊗ = campo entrando na tela. O espectrômetro de massa usa\na região com campo só na metade direita: partículas mais pesadas fazem semicírculos maiores.</p>\n",
   "desafios": [
    "Dobre a velocidade do próton. O raio dobra? E o período, muda?",
    "No modo espectrômetro, lance próton, dêuteron e partícula alfa com a mesma velocidade. Qual vai mais longe?",
    "Troque o próton pelo antipróton. Para que lado ele curva? E o nêutron?",
    "Com B = 20 mT e v = 2 × 10⁵ m/s, que campo E faz o próton passar reto? Teste.",
    "Inverta o sentido de B (valor negativo). O que muda na trajetória?"
   ],
   "dica": "",
   "grafico": {
    "series": [
     [
      "vx (10⁵ m/s)",
      "#0F7A71"
     ],
     [
      "vy (10⁵ m/s)",
      "#A65E08"
     ]
    ],
    "janela": 2e-05
   },
   "escala_tempo": 2e-06,
   "unidade_tempo": [
    "µs",
    1000000.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "escolha",
     "nome": "part",
     "rotulo": "Partícula",
     "valor": "proton",
     "reinicia": true,
     "opcoes": [
      [
       "proton",
       "Próton (+e, 1 u)"
      ],
      [
       "deuteron",
       "Dêuteron (+e, 2 u)"
      ],
      [
       "alfa",
       "Partícula alfa (+2e, 4 u)"
      ],
      [
       "antiproton",
       "Antipróton (−e, 1 u)"
      ],
      [
       "neutron",
       "Nêutron (sem carga)"
      ]
     ]
    },
    {
     "tipo": "slider",
     "nome": "v",
     "rotulo": "Velocidade (× 10⁵ m/s)",
     "valor": 2,
     "reinicia": true,
     "minimo": 0.5,
     "maximo": 5,
     "passo": 0.1,
     "unidade": "",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "B",
     "rotulo": "Campo magnético B",
     "valor": 20,
     "reinicia": true,
     "minimo": -50,
     "maximo": 50,
     "passo": 1,
     "unidade": "mT",
     "casas": 0
    },
    {
     "tipo": "slider",
     "nome": "E",
     "rotulo": "Campo elétrico E (para cima)",
     "valor": 0,
     "reinicia": true,
     "minimo": 0,
     "maximo": 10000,
     "passo": 100,
     "unidade": "V/m",
     "casas": 0
    },
    {
     "tipo": "escolha",
     "nome": "regiao",
     "rotulo": "Região com campo",
     "valor": "toda",
     "reinicia": true,
     "opcoes": [
      [
       "toda",
       "Toda a tela"
      ],
      [
       "metade",
       "Só a metade direita (espectrômetro)"
      ]
     ]
    },
    {
     "tipo": "caixa",
     "nome": "vetores",
     "rotulo": "Mostrar velocidade e força",
     "valor": true,
     "reinicia": false
    },
    {
     "tipo": "acao",
     "nome": "limpar",
     "rotulo": "Apagar marcas do detector",
     "valor": null,
     "reinicia": false
    }
   ]
  },
  "inducao": {
   "id": "inducao",
   "titulo": "Indução eletromagnética (Faraday-Lenz)",
   "area": "Eletromagnetismo",
   "resumo": "Mova um ímã perto de uma bobina e veja surgir uma tensão induzida. Só há corrente quando o fluxo magnético varia.",
   "teoria": "\n<p>O <b>fluxo magnético</b> mede quanto campo atravessa uma espira de área $A$:</p>\n$$\\Phi = B\\,A\\cos\\theta$$\n<h3>Lei de Faraday</h3>\n<p>Uma tensão (força eletromotriz) é induzida na bobina quando o fluxo <b>varia</b>. Com $N$ espiras:</p>\n$$\\varepsilon = -N\\,\\frac{\\Delta\\Phi}{\\Delta t}$$\n<p>Quanto mais rápido o ímã se move, maior a tensão. Ímã parado não induz nada, mesmo dentro da bobina.</p>\n<h3>Lei de Lenz</h3>\n<p>O sinal negativo indica que a corrente induzida cria um campo que se <b>opõe à variação</b> do\nfluxo. Ao aproximar o polo norte, a face da bobina voltada para o ímã vira um polo norte e o repele;\nao afastá-lo, vira um polo sul e o atrai.</p>\n<p class=\"nota\">É assim que funcionam geradores, dínamos de bicicleta, transformadores e o\ncarregamento sem fio de celulares.</p>\n",
   "desafios": [
    "Deixe o ímã parado dentro da bobina. Há tensão induzida? Por quê?",
    "Mova o ímã devagar e depois rápido. Como muda o pico de ε?",
    "Dobre o número de espiras. O que acontece com ε?",
    "Observe o polo que aparece na face da bobina ao aproximar e ao afastar o ímã. Isso concorda com a Lei de Lenz?",
    "No modo oscilante, compare os gráficos de Φ e ε. Onde ε é máximo: quando Φ é máximo ou quando Φ varia mais rápido?"
   ],
   "dica": "Arraste o ímã para dentro e para fora da bobina",
   "grafico": {
    "series": [
     [
      "Φ (mWb)",
      "#0F7A71"
     ],
     [
      "ε (V)",
      "#A65E08",
      2
     ]
    ],
    "janela": 8,
    "y_fixo": [
     0,
     1
    ],
    "y2_fixo": [
     -0.1,
     0.1
    ]
   },
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "escolha",
     "nome": "modo",
     "rotulo": "Movimento do ímã",
     "valor": "mouse",
     "reinicia": false,
     "opcoes": [
      [
       "mouse",
       "Arrastar com o mouse"
      ],
      [
       "oscila",
       "Oscilando sozinho"
      ],
      [
       "parado",
       "Parado"
      ]
     ]
    },
    {
     "tipo": "slider",
     "nome": "f",
     "rotulo": "Frequência da oscilação",
     "valor": 0.8,
     "reinicia": false,
     "minimo": 0.2,
     "maximo": 3,
     "passo": 0.1,
     "unidade": "Hz",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "N",
     "rotulo": "Número de espiras N",
     "valor": 20,
     "reinicia": false,
     "minimo": 1,
     "maximo": 100,
     "passo": 1,
     "unidade": "",
     "casas": 0
    },
    {
     "tipo": "slider",
     "nome": "B0",
     "rotulo": "Intensidade do ímã",
     "valor": 0.2,
     "reinicia": false,
     "minimo": 0.05,
     "maximo": 0.5,
     "passo": 0.01,
     "unidade": "T",
     "casas": 2
    },
    {
     "tipo": "escolha",
     "nome": "polo",
     "rotulo": "Polo voltado para a bobina",
     "valor": "N",
     "reinicia": false,
     "opcoes": [
      [
       "N",
       "Norte"
      ],
      [
       "S",
       "Sul"
      ]
     ]
    }
   ]
  },
  "gerador": {
   "id": "gerador",
   "titulo": "Gerador elétrico (CA e CC)",
   "area": "Eletromagnetismo",
   "resumo": "Uma bobina gira entre os polos de um ímã. O fluxo magnético varia o tempo todo e surge uma tensão alternada. Com um comutador, a corrente passa a ter sempre o mesmo sentido.",
   "teoria": "\n<p>Um <b>gerador</b> transforma energia mecânica em energia elétrica. Uma bobina de $N$ espiras e área\n$A$ gira com velocidade angular $\\omega = 2\\pi f$ dentro de um campo magnético uniforme $B$. O ângulo\nentre o campo e a normal da espira é $\\theta = \\omega t$, então o fluxo varia o tempo todo:</p>\n$$N\\Phi = N\\,B\\,A\\cos(\\omega t)$$\n<h3>Tensão induzida</h3>\n<p>Pela lei de Faraday, $\\varepsilon = -N\\,\\Delta\\Phi/\\Delta t$. Para a rotação uniforme:</p>\n$$\\varepsilon = N\\,B\\,A\\,\\omega\\,\\mathrm{sen}(\\omega t) \\qquad \\varepsilon_{\\text{máx}} = N\\,B\\,A\\,\\omega$$\n<p>A tensão é <b>máxima</b> quando o plano da espira está paralelo ao campo (fluxo nulo, mas variando\nmais rápido) e <b>zero</b> quando a espira está de frente para os polos (fluxo máximo).</p>\n<h3>Corrente alternada (anéis coletores)</h3>\n<p>Cada ponta da bobina fica ligada a um anel, e escovas fixas encostam nos anéis. A tensão troca de\nsinal a cada meia volta. O valor <b>eficaz</b> (o que produz o mesmo aquecimento que uma tensão\ncontínua) é $\\varepsilon_{ef} = \\varepsilon_{\\text{máx}}/\\sqrt{2}$.</p>\n<h3>Corrente contínua (comutador)</h3>\n<p>O comutador é um anel partido em duas metades. A cada meia volta, ele troca qual ponta da bobina\ntoca cada escova, bem no instante em que $\\varepsilon$ muda de sinal. A corrente na lâmpada passa a\nter sempre o mesmo sentido: é contínua, mas <b>pulsante</b>. Assim funcionam os dínamos antigos.</p>\n<p class=\"nota\">Usinas hidrelétricas, eólicas e termelétricas usam o mesmo princípio; muda só o que\nfaz a bobina (ou o ímã) girar. No Brasil, a rede elétrica é de 60 Hz. Aqui a resistência da bobina\nfoi desprezada e a lâmpada vale 10 Ω.</p>\n",
   "desafios": [
    "Pause quando a espira estiver de frente para os polos (Φ máximo). Quanto vale ε nesse instante?",
    "Agora pause com a espira paralela ao campo (Φ = 0). E ε? Explique pela lei de Faraday.",
    "Dobre a frequência. O que acontece com εmáx e com o número de picos no gráfico?",
    "Calcule εmáx = N·B·A·ω com os valores atuais e confira nas medidas.",
    "Troque para comutador. O que muda no gráfico da tensão? E no movimento das cargas no fio?",
    "Um gerador de dois polos ligado à rede de 60 Hz dá quantas voltas por minuto?"
   ],
   "dica": "",
   "grafico": {
    "series": [
     [
      "N·Φ (mWb)",
      "#0F7A71"
     ],
     [
      "U na lâmpada (V)",
      "#A65E08",
      2
     ]
    ],
    "janela": 4
   },
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "escolha",
     "nome": "saida",
     "rotulo": "Ligação com o circuito externo",
     "valor": "ca",
     "reinicia": false,
     "opcoes": [
      [
       "ca",
       "Anéis coletores (corrente alternada)"
      ],
      [
       "cc",
       "Comutador (corrente contínua pulsante)"
      ]
     ]
    },
    {
     "tipo": "slider",
     "nome": "f",
     "rotulo": "Frequência de rotação",
     "valor": 0.5,
     "reinicia": false,
     "minimo": 0.1,
     "maximo": 3,
     "passo": 0.1,
     "unidade": "Hz",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "N",
     "rotulo": "Número de espiras N",
     "valor": 50,
     "reinicia": false,
     "minimo": 1,
     "maximo": 100,
     "passo": 1,
     "unidade": "",
     "casas": 0
    },
    {
     "tipo": "slider",
     "nome": "B",
     "rotulo": "Campo magnético B",
     "valor": 0.3,
     "reinicia": false,
     "minimo": 0.05,
     "maximo": 1,
     "passo": 0.01,
     "unidade": "T",
     "casas": 2
    },
    {
     "tipo": "caixa",
     "nome": "vista",
     "rotulo": "Vista de cima (ângulo θ)",
     "valor": true,
     "reinicia": false
    }
   ]
  },
  "corda": {
   "id": "corda",
   "titulo": "Ondas em uma corda",
   "area": "Ondas e Óptica",
   "resumo": "Um oscilador agita a ponta de uma corda. Veja a onda se propagar, refletir na outra ponta e formar ondas estacionárias nas frequências certas.",
   "teoria": "\n<p>Uma onda transporta <b>energia</b>, não matéria: cada pedaço da corda só sobe e desce (observe o\nponto vermelho), enquanto o formato da onda viaja pela corda.</p>\n<h3>Equação fundamental da ondulatória</h3>\n$$v = \\lambda\\,f \\qquad T = \\frac{1}{f}$$\n<p>A velocidade depende só da corda (tensão e densidade), não do oscilador. Mudar a frequência muda\no comprimento de onda.</p>\n<h3>Reflexão</h3>\n<p>Na ponta <b>fixa</b>, o pulso volta invertido. Na ponta <b>livre</b>, volta do mesmo lado.</p>\n<h3>Ondas estacionárias</h3>\n<p>A onda que vai e a que volta se somam. Em certas frequências, formam-se <b>nós</b> (pontos parados) e\n<b>ventres</b>. Para uma corda de comprimento $L$ presa nas duas pontas:</p>\n$$f_n = \\frac{n\\,v}{2L} \\qquad n = 1, 2, 3, \\dots$$\n<p class=\"nota\">A escala vertical se ajusta sozinha quando a amplitude cresce muito (ressonância).\nUse a régua à esquerda como referência.</p>\n",
   "desafios": [
    "Gere um pulso com a ponta fixa e depois com a ponta livre. Em qual delas o pulso volta invertido?",
    "Mantenha v e dobre a frequência. O que acontece com λ?",
    "Com ponta fixa, ajuste f para a 1ª, 2ª e 3ª frequências de ressonância (veja as medidas). Conte os nós.",
    "Escolha 'sem reflexão'. Por que não se formam ondas estacionárias?",
    "Observe o ponto vermelho. Ele anda para a direita junto com a onda?"
   ],
   "dica": "",
   "grafico": {
    "series": [
     [
      "y do ponto vermelho (cm)",
      "#C2412F"
     ]
    ],
    "janela": 6
   },
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "escolha",
     "nome": "fonte",
     "rotulo": "Fonte",
     "valor": "continua",
     "reinicia": true,
     "opcoes": [
      [
       "continua",
       "Onda contínua (oscilador)"
      ],
      [
       "pulso",
       "Pulso único"
      ]
     ]
    },
    {
     "tipo": "slider",
     "nome": "f",
     "rotulo": "Frequência do oscilador",
     "valor": 1.0,
     "reinicia": false,
     "minimo": 0.2,
     "maximo": 3,
     "passo": 0.05,
     "unidade": "Hz",
     "casas": 2
    },
    {
     "tipo": "slider",
     "nome": "A",
     "rotulo": "Amplitude do oscilador",
     "valor": 6,
     "reinicia": false,
     "minimo": 1,
     "maximo": 20,
     "passo": 0.5,
     "unidade": "cm",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "v",
     "rotulo": "Velocidade da onda na corda",
     "valor": 2,
     "reinicia": false,
     "minimo": 1,
     "maximo": 5,
     "passo": 0.1,
     "unidade": "m/s",
     "casas": 1
    },
    {
     "tipo": "escolha",
     "nome": "ponta",
     "rotulo": "Ponta direita da corda",
     "valor": "fixa",
     "reinicia": false,
     "opcoes": [
      [
       "fixa",
       "Fixa"
      ],
      [
       "livre",
       "Livre (anel na haste)"
      ],
      [
       "aberta",
       "Sem reflexão (corda infinita)"
      ]
     ]
    },
    {
     "tipo": "slider",
     "nome": "gama",
     "rotulo": "Amortecimento",
     "valor": 0.05,
     "reinicia": false,
     "minimo": 0,
     "maximo": 0.5,
     "passo": 0.01,
     "unidade": "1/s",
     "casas": 2
    },
    {
     "tipo": "caixa",
     "nome": "regua",
     "rotulo": "Mostrar o comprimento de onda λ",
     "valor": true,
     "reinicia": false
    },
    {
     "tipo": "acao",
     "nome": "pulso",
     "rotulo": "Gerar pulso",
     "valor": null,
     "reinicia": false
    }
   ]
  },
  "interferencia": {
   "id": "interferencia",
   "titulo": "Interferência de ondas (duas fontes)",
   "area": "Ondas e Óptica",
   "resumo": "Duas fontes geram ondas circulares, como gotas em uma cuba de água. Onde as ondas se encontram, elas se reforçam ou se anulam.",
   "teoria": "\n<p>Quando duas ondas se encontram, seus deslocamentos se somam (<b>princípio da superposição</b>).\nO resultado depende da <b>diferença de caminho</b> $\\Delta = |d_1 - d_2|$ entre o ponto e as fontes.</p>\n<h3>Fontes em fase</h3>\n$$\\text{construtiva: } \\Delta = m\\,\\lambda \\qquad \\text{destrutiva: } \\Delta = \\left(m + \\tfrac{1}{2}\\right)\\lambda$$\n<p>com $m = 0, 1, 2, \\dots$ Os pontos de interferência destrutiva formam as <b>linhas nodais</b>\n(hipérboles), onde a água fica parada.</p>\n<h3>Fontes em oposição de fase</h3>\n<p>As condições se invertem: $\\Delta = m\\lambda$ passa a ser destrutiva.</p>\n<p class=\"nota\">O mesmo fenômeno, com luz, é o experimento da fenda dupla de Young (1801), que\nmostrou que a luz é uma onda. A faixa à direita mostra o padrão de franjas em um anteparo.</p>\n",
   "desafios": [
    "Desligue a fonte 2 e depois ligue de novo. O que surge?",
    "Aproxime as fontes (d pequeno). As linhas nodais ficam mais ou menos numerosas?",
    "Passe o mouse sobre uma linha nodal. Quanto vale Δ em unidades de λ?",
    "Diminua λ mantendo d. O que acontece com o espaçamento das franjas no anteparo?",
    "Coloque as fontes em oposição de fase. O que acontece na linha central?"
   ],
   "dica": "Passe o mouse para medir a diferença de caminho",
   "grafico": null,
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "slider",
     "nome": "lam",
     "rotulo": "Comprimento de onda λ",
     "valor": 2.5,
     "reinicia": false,
     "minimo": 1,
     "maximo": 6,
     "passo": 0.1,
     "unidade": "cm",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "d",
     "rotulo": "Distância entre as fontes d",
     "valor": 6,
     "reinicia": false,
     "minimo": 0,
     "maximo": 16,
     "passo": 0.5,
     "unidade": "cm",
     "casas": 1
    },
    {
     "tipo": "escolha",
     "nome": "fase",
     "rotulo": "Fontes",
     "valor": 0,
     "reinicia": false,
     "opcoes": [
      [
       0,
       "Em fase"
      ],
      [
       180,
       "Em oposição de fase (180°)"
      ]
     ]
    },
    {
     "tipo": "caixa",
     "nome": "fonte2",
     "rotulo": "Fonte 2 ligada",
     "valor": true,
     "reinicia": false
    },
    {
     "tipo": "escolha",
     "nome": "modo",
     "rotulo": "Mostrar",
     "valor": "onda",
     "reinicia": false,
     "opcoes": [
      [
       "onda",
       "Ondas (instantâneo)"
      ],
      [
       "intens",
       "Intensidade média (franjas)"
      ]
     ]
    }
   ]
  },
  "refracao": {
   "id": "refracao",
   "titulo": "Refração e reflexão da luz",
   "area": "Ondas e Óptica",
   "resumo": "Um laser atravessa a fronteira entre dois meios. Veja o raio desviar (Lei de Snell) e descubra quando acontece a reflexão total.",
   "teoria": "\n<p>O <b>índice de refração</b> indica quanto a luz fica mais lenta em um meio:</p>\n$$n = \\frac{c}{v}$$\n<h3>Lei de Snell-Descartes</h3>\n<p>Ao mudar de meio, a luz muda de direção. Os ângulos são medidos a partir da <b>normal</b>\n(linha tracejada perpendicular à superfície):</p>\n$$n_1\\,\\mathrm{sen}\\,\\theta_1 = n_2\\,\\mathrm{sen}\\,\\theta_2$$\n<p>Ao entrar em um meio mais refringente ($n_2 > n_1$), o raio se aproxima da normal; ao sair,\nse afasta.</p>\n<h3>Reflexão total</h3>\n<p>Indo do meio mais refringente para o menos, existe um <b>ângulo limite</b>. Acima dele, toda a\nluz é refletida:</p>\n$$\\mathrm{sen}\\,\\theta_L = \\frac{n_2}{n_1}$$\n<p class=\"nota\">A espessura dos raios indica a fração da luz refletida e transmitida (equações de\nFresnel). É a reflexão total que guia a luz nas fibras ópticas.</p>\n",
   "desafios": [
    "Do ar para a água, o raio se aproxima ou se afasta da normal?",
    "Com incidência de 0°, o raio desvia?",
    "Ponha a água em cima (n1 = 1,33) e o ar embaixo (n2 = 1,00). Aumente o ângulo até a luz não sair mais. Confira com o ângulo limite.",
    "Por que o diamante brilha tanto? Calcule o ângulo limite diamante → ar.",
    "Em incidência quase rasante (perto de 90°), o que acontece com a fração refletida?"
   ],
   "dica": "Arraste o laser para mudar o ângulo de incidência",
   "grafico": null,
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "slider",
     "nome": "n1",
     "rotulo": "Índice do meio 1 (em cima)",
     "valor": 1.0,
     "reinicia": false,
     "minimo": 1.0,
     "maximo": 2.5,
     "passo": 0.01,
     "unidade": "",
     "casas": 2
    },
    {
     "tipo": "slider",
     "nome": "n2",
     "rotulo": "Índice do meio 2 (embaixo)",
     "valor": 1.33,
     "reinicia": false,
     "minimo": 1.0,
     "maximo": 2.5,
     "passo": 0.01,
     "unidade": "",
     "casas": 2
    },
    {
     "tipo": "slider",
     "nome": "th1",
     "rotulo": "Ângulo de incidência θ1",
     "valor": 40,
     "reinicia": false,
     "minimo": 0,
     "maximo": 89,
     "passo": 1,
     "unidade": "°",
     "casas": 0
    },
    {
     "tipo": "caixa",
     "nome": "refl",
     "rotulo": "Mostrar raio refletido",
     "valor": true,
     "reinicia": false
    },
    {
     "tipo": "caixa",
     "nome": "angulos",
     "rotulo": "Mostrar ângulos",
     "valor": true,
     "reinicia": false
    }
   ]
  },
  "lentes": {
   "id": "lentes",
   "titulo": "Lentes esféricas e formação de imagens",
   "area": "Ondas e Óptica",
   "resumo": "Mova um objeto diante de uma lente convergente ou divergente e veja a imagem se formar pelos raios principais. Confira com a equação de Gauss.",
   "teoria": "\n<p>Uma lente desvia os raios de luz. Três <b>raios principais</b> bastam para achar a imagem:</p>\n<p>1) o raio <b>paralelo</b> ao eixo sai passando pelo foco $F'$;\n2) o raio que passa pelo <b>centro óptico</b> não desvia;\n3) o raio que passa pelo <b>foco</b> $F$ sai paralelo ao eixo.</p>\n<h3>Equação de Gauss</h3>\n$$\\frac{1}{f} = \\frac{1}{p} + \\frac{1}{p'}$$\n<h3>Aumento linear</h3>\n$$A = \\frac{i}{o} = -\\frac{p'}{p}$$\n<p>Convenção: $f > 0$ para lente convergente e $f < 0$ para divergente. Se $p' > 0$, a imagem é\n<b>real</b> (do outro lado da lente, pode ser projetada); se $p' < 0$, é <b>virtual</b> (vista através\nda lente). Se $A < 0$, a imagem é invertida.</p>\n<p class=\"nota\">Linhas tracejadas são prolongamentos de raios: a luz não passa por elas, mas o olho\n\"vê\" a imagem virtual ali.</p>\n",
   "desafios": [
    "Na lente convergente, coloque o objeto além de 2F, entre F e 2F e entre F e a lente. Classifique cada imagem.",
    "Onde está o objeto quando a imagem tem o mesmo tamanho dele?",
    "Coloque o objeto exatamente no foco. O que acontece com os raios?",
    "Na lente divergente, a imagem pode ser real? Teste várias posições.",
    "Qual posição do objeto faz a lente convergente funcionar como lupa?"
   ],
   "dica": "Arraste o objeto (a seta) ao longo do eixo",
   "grafico": null,
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "escolha",
     "nome": "tipo",
     "rotulo": "Lente",
     "valor": "conv",
     "reinicia": false,
     "opcoes": [
      [
       "conv",
       "Convergente"
      ],
      [
       "div",
       "Divergente"
      ]
     ]
    },
    {
     "tipo": "slider",
     "nome": "f",
     "rotulo": "Distância focal |f|",
     "valor": 15,
     "reinicia": false,
     "minimo": 5,
     "maximo": 30,
     "passo": 0.5,
     "unidade": "cm",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "p",
     "rotulo": "Distância do objeto p",
     "valor": 35,
     "reinicia": false,
     "minimo": 3,
     "maximo": 60,
     "passo": 0.5,
     "unidade": "cm",
     "casas": 1
    },
    {
     "tipo": "slider",
     "nome": "o",
     "rotulo": "Altura do objeto",
     "valor": 6,
     "reinicia": false,
     "minimo": 2,
     "maximo": 10,
     "passo": 0.5,
     "unidade": "cm",
     "casas": 1
    },
    {
     "tipo": "caixa",
     "nome": "raios",
     "rotulo": "Mostrar os três raios principais",
     "valor": true,
     "reinicia": false
    }
   ]
  },
  "gas_ideal": {
   "id": "gas_ideal",
   "titulo": "Gás ideal: partículas, pressão e temperatura",
   "area": "Termodinâmica",
   "resumo": "Partículas em movimento caótico dentro de uma caixa com pistão. A pressão nasce dos choques com as paredes; a temperatura mede a agitação das partículas.",
   "teoria": "\n<p>No modelo do <b>gás ideal</b>, as partículas são pequenas, se movem ao acaso e só interagem nos\nchoques. A <b>pressão</b> é o efeito médio dos choques com as paredes; a <b>temperatura</b> mede a\nenergia cinética média das partículas:</p>\n$$\\overline{E_c} \\propto T$$\n<h3>Equação de Clapeyron</h3>\n$$P\\,V = n\\,R\\,T \\qquad\\text{ou}\\qquad P\\,V = N\\,k\\,T$$\n<p>com $N$ partículas e $k$ a constante de Boltzmann. Desta equação saem as leis de Boyle\n($PV$ = constante a $T$ fixa), Charles e Gay-Lussac.</p>\n<h3>Distribuição de velocidades</h3>\n<p>As partículas não têm todas a mesma velocidade. O histograma segue a distribuição de\nMaxwell-Boltzmann (curva), que se alarga quando o gás esquenta.</p>\n<p class=\"nota\">A simulação é em 2D e usa unidades arbitrárias (u.a.): o \"volume\" é a área da caixa e a\npressão é força por comprimento de parede. As relações entre P, V, N e T são as mesmas.</p>\n<p class=\"nota\">A pressão medida fica alguns por cento acima da prevista porque as partículas têm tamanho\ne ocupam parte do volume, como em um gás real (correção de van der Waals). Desligue as colisões entre\npartículas e veja a razão se aproximar de 1.</p>\n",
   "desafios": [
    "Mantenha T fixa e reduza o volume pela metade. A pressão dobra? (Lei de Boyle.)",
    "Dobre a temperatura com volume fixo. O que acontece com a pressão? E com o histograma?",
    "Dobre o número de partículas. A pressão dobra?",
    "Desligue 'paredes a temperatura constante' e comprima o gás. A temperatura muda? Por quê?",
    "Desligue as colisões entre partículas e comece de novo. O histograma continua parecido com a curva?"
   ],
   "dica": "",
   "grafico": {
    "series": [
     [
      "P medida",
      "#0F7A71"
     ],
     [
      "P prevista = NkT/V",
      "#A65E08"
     ]
    ],
    "janela": 15
   },
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "slider",
     "nome": "N",
     "rotulo": "Número de partículas N",
     "valor": 60,
     "reinicia": true,
     "minimo": 10,
     "maximo": 150,
     "passo": 1,
     "unidade": "",
     "casas": 0
    },
    {
     "tipo": "slider",
     "nome": "T",
     "rotulo": "Temperatura das paredes",
     "valor": 300,
     "reinicia": false,
     "minimo": 100,
     "maximo": 1000,
     "passo": 10,
     "unidade": "K",
     "casas": 0
    },
    {
     "tipo": "slider",
     "nome": "V",
     "rotulo": "Volume (largura da caixa)",
     "valor": 1.0,
     "reinicia": false,
     "minimo": 0.5,
     "maximo": 1.5,
     "passo": 0.05,
     "unidade": "u.a.",
     "casas": 2
    },
    {
     "tipo": "caixa",
     "nome": "termo",
     "rotulo": "Paredes a temperatura constante",
     "valor": true,
     "reinicia": false
    },
    {
     "tipo": "caixa",
     "nome": "colisoes",
     "rotulo": "Colisões entre partículas",
     "valor": true,
     "reinicia": false
    },
    {
     "tipo": "caixa",
     "nome": "histo",
     "rotulo": "Mostrar histograma de velocidades",
     "valor": true,
     "reinicia": false
    }
   ]
  },
  "transformacoes": {
   "id": "transformacoes",
   "titulo": "Transformações gasosas e 1ª lei",
   "area": "Termodinâmica",
   "resumo": "Um mol de gás ideal sofre uma transformação isotérmica, isobárica, isocórica ou adiabática. Acompanhe o diagrama P×V, o trabalho, o calor e a energia interna.",
   "teoria": "\n<p>A <b>1ª lei da termodinâmica</b> é a conservação da energia aplicada a um gás:</p>\n$$Q = \\tau + \\Delta U$$\n<p>O calor $Q$ recebido vira trabalho $\\tau$ realizado pelo gás e/ou aumento da energia interna $\\Delta U$.\nPara um gás ideal monoatômico:</p>\n$$\\Delta U = \\tfrac{3}{2}\\,n\\,R\\,\\Delta T$$\n<p>O <b>trabalho</b> é a área sob a curva no diagrama P×V (positivo na expansão).</p>\n<h3>As quatro transformações</h3>\n<p><b>Isotérmica</b> ($T$ constante): $PV$ = constante, $\\Delta U = 0$, $Q = \\tau = nRT\\ln(V_f/V_i)$.<br>\n<b>Isobárica</b> ($P$ constante): $\\tau = P\\,\\Delta V$, $Q = \\tfrac{5}{2}nR\\Delta T$.<br>\n<b>Isocórica</b> ($V$ constante): $\\tau = 0$, $Q = \\Delta U$.<br>\n<b>Adiabática</b> ($Q = 0$): $PV^{\\gamma}$ = constante com $\\gamma = 5/3$, $\\tau = -\\Delta U$.</p>\n<p class=\"nota\">Estado inicial: n = 1 mol, P = 100 kPa, T = 300 K (V ≈ 24,9 L). Unidades: kPa·L = J.</p>\n",
   "desafios": [
    "Na isotérmica, compare Q e τ. Para onde vai o calor recebido?",
    "Expanda o gás de forma isotérmica e depois adiabática até o mesmo volume. Em qual a pressão final é menor? Por quê?",
    "Na adiabática, o gás esfria ao expandir. De onde vem a energia para o trabalho?",
    "Na isocórica o gás recebe calor, mas não realiza trabalho. Onde fica a energia?",
    "Compare o trabalho de uma isobárica e de uma isotérmica com o mesmo V final. Qual tem área maior?"
   ],
   "dica": "",
   "grafico": null,
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "escolha",
     "nome": "proc",
     "rotulo": "Transformação",
     "valor": "isot",
     "reinicia": true,
     "opcoes": [
      [
       "isot",
       "Isotérmica (T constante)"
      ],
      [
       "isob",
       "Isobárica (P constante)"
      ],
      [
       "isoc",
       "Isocórica (V constante)"
      ],
      [
       "adia",
       "Adiabática (Q = 0)"
      ]
     ]
    },
    {
     "tipo": "slider",
     "nome": "Vf",
     "rotulo": "Volume final (isotérmica, isobárica, adiabática)",
     "valor": 40,
     "reinicia": true,
     "minimo": 10,
     "maximo": 50,
     "passo": 1,
     "unidade": "L",
     "casas": 0
    },
    {
     "tipo": "slider",
     "nome": "Tf",
     "rotulo": "Temperatura final (isocórica)",
     "valor": 500,
     "reinicia": true,
     "minimo": 100,
     "maximo": 600,
     "passo": 10,
     "unidade": "K",
     "casas": 0
    },
    {
     "tipo": "caixa",
     "nome": "isotermas",
     "rotulo": "Mostrar isotermas no diagrama",
     "valor": true,
     "reinicia": false
    }
   ]
  },
  "conducao": {
   "id": "conducao",
   "titulo": "Condução de calor em uma barra",
   "area": "Termodinâmica",
   "resumo": "Uma ponta da barra é aquecida e a outra fica em contato com um corpo frio. Veja o calor se espalhar e compare materiais bons e maus condutores.",
   "teoria": "\n<p>O calor flui espontaneamente do corpo mais quente para o mais frio. Na <b>condução</b>, a energia\npassa de partícula para partícula, sem transporte de matéria.</p>\n<h3>Lei de Fourier</h3>\n<p>Em regime permanente, o fluxo de calor (potência) através de uma barra de comprimento $L$ e seção $A$:</p>\n$$\\Phi = \\frac{k\\,A\\,(T_q - T_f)}{L}$$\n<p>$k$ é a <b>condutividade térmica</b>: cobre ≈ 385 W/(m·K), vidro ≈ 0,8 W/(m·K).</p>\n<h3>Regime transitório</h3>\n<p>Antes de estabilizar, a temperatura de cada ponto muda com o tempo. A rapidez depende da\n<b>difusividade</b> $\\alpha = k/(\\rho c)$. O tempo característico é da ordem de $L^2/\\alpha$.</p>\n<p class=\"nota\">Com as duas pontas em temperaturas fixas, o perfil final é uma reta. Com a ponta direita\nisolada, a barra toda acaba na temperatura da fonte quente.</p>\n",
   "desafios": [
    "Compare cobre e vidro: quanto tempo cada um leva para chegar perto do regime permanente? (Veja o relógio.)",
    "No regime permanente, o perfil de temperatura vira uma reta? Por quê?",
    "Isole a ponta direita. Qual é a temperatura final da barra inteira?",
    "Por que panelas têm cabo de madeira ou plástico?"
   ],
   "dica": "",
   "grafico": {
    "series": [
     [
      "T1 (°C)",
      "#C2412F"
     ],
     [
      "T2 (°C)",
      "#A65E08"
     ],
     [
      "T3 (°C)",
      "#0F7A71"
     ]
    ],
    "janela": null
   },
   "escala_tempo": 1.0,
   "unidade_tempo": [
    "s",
    1.0
   ],
   "subpassos": 1,
   "parametros": [
    {
     "tipo": "escolha",
     "nome": "mat",
     "rotulo": "Material da barra",
     "valor": "cobre",
     "reinicia": true,
     "opcoes": [
      [
       "cobre",
       "Cobre"
      ],
      [
       "aluminio",
       "Alumínio"
      ],
      [
       "ferro",
       "Ferro"
      ],
      [
       "inox",
       "Aço inox"
      ],
      [
       "vidro",
       "Vidro"
      ],
      [
       "madeira",
       "Madeira"
      ]
     ]
    },
    {
     "tipo": "slider",
     "nome": "Tq",
     "rotulo": "Temperatura da fonte quente",
     "valor": 100,
     "reinicia": false,
     "minimo": 40,
     "maximo": 200,
     "passo": 5,
     "unidade": "°C",
     "casas": 0
    },
    {
     "tipo": "slider",
     "nome": "Tf",
     "rotulo": "Temperatura da fonte fria",
     "valor": 0,
     "reinicia": false,
     "minimo": 0,
     "maximo": 40,
     "passo": 1,
     "unidade": "°C",
     "casas": 0
    },
    {
     "tipo": "escolha",
     "nome": "dir",
     "rotulo": "Ponta direita",
     "valor": "fria",
     "reinicia": false,
     "opcoes": [
      [
       "fria",
       "Em contato com a fonte fria"
      ],
      [
       "isolada",
       "Isolada"
      ]
     ]
    },
    {
     "tipo": "caixa",
     "nome": "perfil",
     "rotulo": "Mostrar perfil de temperatura",
     "valor": true,
     "reinicia": false
    }
   ]
  }
 }
};
