# Laboratório Virtual de Física

Simulador de física educacional para o Ensino Médio que roda no navegador. São 22 simulações
interativas, com teoria, medidas em tempo real e gráficos. Não precisa instalar nada.

O projeto tem **duas versões com o mesmo conteúdo**:

| Versão | Página | Para quê |
|---|---|---|
| **JavaScript** (principal) | `index.html` | Abre na hora (0,7 MB), funciona com dois cliques sem servidor, ideal para mandar o link para os alunos |
| **Python** ([PyScript](https://pyscript.net)) | `python.html` | Versão original e referência. O Python roda dentro do navegador (Pyodide / WebAssembly) |

Por que existem duas, quais as vantagens da versão JavaScript e como as duas são mantidas iguais:
[docs/VERSAO_JAVASCRIPT.md](docs/VERSAO_JAVASCRIPT.md). Como publicar o site de graça:
[docs/PUBLICAR.md](docs/PUBLICAR.md).

Autor: Edelvan Chagas

## Simulações (22)

| Área | Simulações |
|---|---|
| Mecânica | Lançamento oblíquo · Pêndulo simples · Massa-mola (MHS) · Plano inclinado com atrito · Colisões 1D |
| Eletricidade | Campo elétrico de cargas pontuais · Lei de Ohm e associação de resistores · Carga e descarga de capacitor (RC) |
| Magnetismo | Ímãs, linhas de campo, limalha e bússolas (inclui a Terra) · Campo de correntes: fio, espira e solenoide (Oersted) · Força sobre fio em trilhos (F = B·i·L) · Força entre fios paralelos · Carga em campo magnético (Lorentz / espectrômetro) |
| Eletromagnetismo | Indução de Faraday-Lenz · Gerador elétrico com anéis (CA) e comutador (CC) |
| Ondas e Óptica | Ondas em uma corda (estacionárias) · Interferência de duas fontes · Refração e reflexão total · Lentes e formação de imagens |
| Termodinâmica | Gás ideal com partículas · Transformações gasosas e 1ª lei · Condução de calor em barra |

Cada simulação tem: controles, medidas em tempo real, gráfico, texto de teoria com as equações
(KaTeX) e uma lista "Experimente" com desafios para o aluno.

**Tema claro e escuro.** O simulador abre no tema claro. O botão **☾ escuro / ☀ claro**, no canto do
cabeçalho, troca o tema na hora, sem recarregar a simulação. O navegador guarda a escolha para a
próxima visita.

## Telas

Prints gerados com `gerar_prints.bat`, que abre cada simulação no Edge sem janela e salva a tela em `screenshots/`.

### Mecânica

<table>
<tr>
<td align="center" width="50%"><img src="screenshots/lancamento.png" width="420" alt="Lançamento oblíquo"><br>Lançamento oblíquo</td>
<td align="center" width="50%"><img src="screenshots/pendulo.png" width="420" alt="Pêndulo simples"><br>Pêndulo simples</td>
</tr>
<tr>
<td align="center" width="50%"><img src="screenshots/massa_mola.png" width="420" alt="Sistema massa-mola"><br>Sistema massa-mola</td>
<td align="center" width="50%"><img src="screenshots/plano_inclinado.png" width="420" alt="Plano inclinado com atrito"><br>Plano inclinado com atrito</td>
</tr>
<tr>
<td align="center" width="50%"><img src="screenshots/colisoes.png" width="420" alt="Colisões em uma dimensão"><br>Colisões em uma dimensão</td>
<td></td>
</tr>
</table>

### Eletricidade

<table>
<tr>
<td align="center" width="50%"><img src="screenshots/campo_eletrico.png" width="420" alt="Campo elétrico de cargas pontuais"><br>Campo elétrico de cargas pontuais</td>
<td align="center" width="50%"><img src="screenshots/circuito.png" width="420" alt="Lei de Ohm e associação de resistores"><br>Lei de Ohm e associação de resistores</td>
</tr>
<tr>
<td align="center" width="50%"><img src="screenshots/rc.png" width="420" alt="Carga e descarga de um capacitor (RC)"><br>Carga e descarga de um capacitor (RC)</td>
<td></td>
</tr>
</table>

### Magnetismo

<table>
<tr>
<td align="center" width="50%"><img src="screenshots/imas.png" width="420" alt="Ímãs, linhas de campo e bússolas"><br>Ímãs, linhas de campo e bússolas</td>
<td align="center" width="50%"><img src="screenshots/campo_corrente.png" width="420" alt="Campo magnético de correntes (Oersted)"><br>Campo magnético de correntes (Oersted)</td>
</tr>
<tr>
<td align="center" width="50%"><img src="screenshots/forca_fio.png" width="420" alt="Força magnética sobre um fio (trilhos)"><br>Força magnética sobre um fio (trilhos)</td>
<td align="center" width="50%"><img src="screenshots/fios_paralelos.png" width="420" alt="Força entre fios paralelos"><br>Força entre fios paralelos</td>
</tr>
<tr>
<td align="center" width="50%"><img src="screenshots/lorentz.png" width="420" alt="Carga em campo magnético"><br>Carga em campo magnético</td>
<td></td>
</tr>
</table>

### Eletromagnetismo

<table>
<tr>
<td align="center" width="50%"><img src="screenshots/inducao.png" width="420" alt="Indução eletromagnética (Faraday-Lenz)"><br>Indução eletromagnética (Faraday-Lenz)</td>
<td align="center" width="50%"><img src="screenshots/gerador.png" width="420" alt="Gerador elétrico (CA e CC)"><br>Gerador elétrico (CA e CC)</td>
</tr>
</table>

### Ondas e Óptica

<table>
<tr>
<td align="center" width="50%"><img src="screenshots/corda.png" width="420" alt="Ondas em uma corda"><br>Ondas em uma corda</td>
<td align="center" width="50%"><img src="screenshots/interferencia.png" width="420" alt="Interferência de ondas (duas fontes)"><br>Interferência de ondas (duas fontes)</td>
</tr>
<tr>
<td align="center" width="50%"><img src="screenshots/refracao.png" width="420" alt="Refração e reflexão da luz"><br>Refração e reflexão da luz</td>
<td align="center" width="50%"><img src="screenshots/lentes.png" width="420" alt="Lentes esféricas e formação de imagens"><br>Lentes esféricas e formação de imagens</td>
</tr>
</table>

### Termodinâmica

<table>
<tr>
<td align="center" width="50%"><img src="screenshots/gas_ideal.png" width="420" alt="Gás ideal: partículas, pressão e temperatura"><br>Gás ideal: partículas, pressão e temperatura</td>
<td align="center" width="50%"><img src="screenshots/transformacoes.png" width="420" alt="Transformações gasosas e 1ª lei"><br>Transformações gasosas e 1ª lei</td>
</tr>
<tr>
<td align="center" width="50%"><img src="screenshots/conducao.png" width="420" alt="Condução de calor em uma barra"><br>Condução de calor em uma barra</td>
<td></td>
</tr>
</table>

## Como abrir

**Versão JavaScript:** dê dois cliques no **`index.html`**. Não precisa de servidor nem de instalação.
É preciso internet só para as fontes e para desenhar as equações (KaTeX); sem internet, o simulador
funciona e as equações aparecem como texto.

**As duas versões, com servidor local:** dê dois cliques em **`iniciar.bat`**, ou rode no terminal,
dentro desta pasta:

```
py servidor.py
```

Ele abre o navegador em `http://localhost:8765/` (versão JavaScript). A versão Python fica em
`http://localhost:8765/python.html`. Ela não abre com dois cliques, porque o PyScript precisa
buscar os arquivos `.py` por HTTP, e precisa de internet na primeira abertura para baixar o
Pyodide (cerca de 6 MB).

Cada simulação tem um endereço próprio, por exemplo `http://localhost:8765/#pendulo`.

## Publicar na internet

O site é 100% estático. O jeito mais simples é o GitHub Pages, de graça: **Settings → Pages →
Deploy from a branch → `main` / root**. O site fica em `https://edscience-dev.github.io/SimuladorFisica/`.
Passo a passo e alternativas em [docs/PUBLICAR.md](docs/PUBLICAR.md).

**Antes de cada commit/push que mude CSS ou JS**, rode:

```
py ferramentas/atualizar_versao.py
```

O comando carimba um número de versão novo (`estilo.css?v=…`, `js/…?v=…`) no `index.html` e no
`python.html`. Sem ele, o navegador de quem já visitou o site pode passar até 10 minutos usando o CSS e
o JS antigos (cache do GitHub Pages) junto com o HTML novo, e a página aparece quebrada.

## Estrutura

```
index.html            página da versão JavaScript (principal)
python.html           página da versão Python (PyScript)
estilo.css            visual, comum às duas versões (mesma identidade da Bancada de Estudos)

js/                   VERSÃO JAVASCRIPT
  dados.js            textos, controles e gráficos das simulações — GERADO a partir do Python
  app.js              interface: menu, controles, laço de animação (tradução de main.py)
  nucleo/
    py.js             funções que reproduzem o Python onde o JS difere (%, round, formatação…)
    tela.js           desenho no <canvas> (tradução de nucleo/tela.py)
    grafico.js        gráfico de séries temporais (tradução de nucleo/grafico.py)
    sim.js            classe base Simulacao (tradução de nucleo/sim.py)
  sims/               uma área por arquivo, tradução linha a linha de sims/*.py

main.py               VERSÃO PYTHON: interface (menu, controles, laço de animação, gráfico)
pyscript.toml         lista dos arquivos .py carregados no navegador
nucleo/
  tela.py             desenho no <canvas> (círculo, seta, mola, texto, pixels…)
  grafico.py          gráfico de séries temporais (com 2º eixo opcional)
  sim.py              classe base Simulacao e tipos de controle (Slider, Escolha, Caixa, Acao)
sims/
  mecanica.py  eletricidade.py  magnetismo.py  eletromagnetismo.py  ondas.py  termodinamica.py

ferramentas/
  exportar_dados.py   gera js/dados.js a partir das classes Python
  atualizar_versao.py carimba ?v= novo no CSS/JS das páginas (rode antes de publicar)
testes/
  teste_sims.py       teste rápido de todas as simulações no Python comum (sem navegador)
  teste_navegador.py  abre cada simulação no Edge sem janela, mede quadros/s e salva capturas
  paridade.py         compara as versões Python e JavaScript chamada por chamada
  paridade.html/.js   lado JavaScript do teste de paridade
  cenarios_extra.py   cenários escritos à mão para o teste de paridade
  cenarios_revisao/   cenários das revisões independentes de cada tradução (somados aos de cima)
docs/
  VERSAO_JAVASCRIPT.md  por que existe a versão JS, vantagens, como as duas ficam iguais
  PUBLICAR.md           como publicar o site de graça
servidor.py           servidor local sem cache
iniciar.bat           abre o simulador no navegador (servidor local)
gerar_prints.bat      gera os prints de todas as simulações em screenshots/
screenshots/          prints usados neste README
.nojekyll             necessário no GitHub Pages (não apagar)
```

## Como mudar ou criar uma simulação (nas duas versões)

O Python é a **referência**. Os textos ficam só no Python; o código da física e do desenho existe nas
duas linguagens, com os mesmos nomes e na mesma ordem.

| O que mudou | Onde mexer | Depois |
|---|---|---|
| Texto (título, teoria, desafios, dica), controles ou gráfico | só na classe Python em `sims/` | `py ferramentas/exportar_dados.py` |
| Física, desenho, medidas, mouse | na classe Python **e** na classe JS correspondente em `js/sims/` | `py testes/paridade.py <id>` |
| Simulação nova | as duas coisas acima | registrar a classe JS e rodar os testes |

### Criar uma simulação nova

1. Em um dos módulos de `sims/` (ou num módulo novo), crie uma classe que herda de `Simulacao`:

```python
class MinhaSim(Simulacao):
    id = "minha_sim"                     # vira o endereço #minha_sim
    titulo = "Título"
    area = "Mecânica"
    resumo = "Uma frase."
    teoria = r"<p>Texto com equação $F = m a$.</p>"
    desafios = ("Pergunta 1", "Pergunta 2")
    grafico = {"series": [("x (m)", COR["teal"])], "janela": 10}   # ou None

    def parametros(self):
        return [Slider("m", "Massa", 0.1, 5, 1, 0.1, "kg")]

    def reiniciar(self):      # estado inicial (lê os controles em self.p)
        self.x = 0.0

    def passo(self, dt):      # física: avança dt segundos
        ...

    def desenhar(self, tela): # desenho a cada quadro
        fundo_padrao(tela)
        tela.circulo(100, 100, 10, COR["teal"])

    def medidas(self):
        return [("Posição", fmt(self.x, 2, "m"))]

    def amostra(self):        # valores para o gráfico
        return (self.x,)
```

2. Acrescente a classe à lista `SIMS` do módulo.
3. Se criou um módulo novo, importe-o em `sims/__init__.py` e inclua o arquivo em `pyscript.toml`.
4. Rode `py testes/teste_sims.py` para conferir.
5. Gere os dados para o JS: `py ferramentas/exportar_dados.py`.
6. Traduza a classe para o arquivo da mesma área em `js/sims/` (um arquivo novo precisa de uma linha
   `<script>` no `index.html`). Só o código entra no JS; os textos e os controles vêm de `js/dados.js`:

```js
class MinhaSim extends Simulacao {
  static id = "minha_sim";              // o mesmo id da classe Python

  reiniciar() { this.x = 0.0; }
  passo(dt) { /* ... */ }
  desenhar(tela) {
    fundo_padrao(tela);
    tela.circulo(100, 100, 10, COR.teal);
  }
  medidas() { return [["Posição", fmt(this.x, 2, "m")]]; }
  amostra() { return [this.x]; }
}
registrar_sim(MinhaSim);
```

   Na tradução, os argumentos com nome do Python viram um objeto no fim da chamada:
   `tela.texto(t, x, y, cor, 11, mono=True)` vira `tela.texto(t, x, y, cor, 11, {mono: true})`.
   Onde o JavaScript se comporta diferente do Python (`%` com negativos, `round`, `f"{x:.1f}"`),
   use as funções de `js/nucleo/py.js`: `py.mod`, `py.round`, `py.fixo`…

7. Confira a paridade: `py testes/paridade.py --cobertura minha_sim`. Se a cobertura apontar linhas
   que nenhum cenário executa (um objeto que só se arrasta num ponto exato, por exemplo), escreva um
   cenário em `testes/cenarios_extra.py`.

**Cores e tema.** Use sempre `COR["..."]` dentro de `desenhar()`, nunca guardada em variável na
importação: o dicionário `COR` muda de conteúdo quando o tema é trocado. Para um tom que precisa ser
diferente em cada tema, use `conforme_tema(escuro, claro)`, de `nucleo/tela.py`. Se a simulação guarda
desenhos prontos (camadas ou mapas de pixels), apague-os em `tema_mudou(self)`. A versão padrão já
zera `self._chave`.

## Testes

```
py testes/teste_sims.py                          # todas as simulações em Python, sem navegador
py ferramentas/exportar_dados.py --verificar     # js/dados.js está em dia com o Python?
py servidor.py --sem-navegador                   # em outro terminal (os testes abaixo usam o servidor)
py testes/paridade.py                            # Python × JavaScript, chamada por chamada
py testes/paridade.py --cobertura pendulo        # idem, mostrando linhas do Python não testadas
py testes/teste_navegador.py                     # versão JS no navegador real (Edge sem janela)
py testes/teste_navegador.py --py                # versão Python no navegador real
py testes/teste_navegador.py --celular pendulo   # tela de celular, só uma simulação
py testes/teste_navegador.py --tema=escuro       # testa no tema escuro (o padrão é o claro)
```

Outras opções do `teste_navegador.py` e do `paridade.py`: `--porta=N` (porta do servidor, padrão
8765) e `--porta-cdp=N` (porta de controle do Edge, padrão 9333). O `teste_navegador.py` também
aceita `--pasta=DIR` (onde salvar as capturas). O `paridade.py` aceita `--so=NOME`, `--detalhes`,
`--salvar=DIR` e `--extra=ARQ.py` (a descrição está no começo do arquivo). O `teste_sims.py`
também alterna o tema no meio do teste de cada simulação.

**Como o teste de paridade funciona.** O teste roda cerca de 30 cenários por simulação nas duas
versões, com um canvas falso que anota cada chamada de desenho. Os cenários são:
- valores padrão;
- cada controle nos extremos;
- mouse arrastando em uma grade de pontos;
- troca de tema;
- velocidades diferentes;
- execuções longas com reinício;
- os cenários de `testes/cenarios_extra.py`.

Depois ele compara chamada por chamada, além das medidas, dos pontos do gráfico e do tempo.
Qualquer diferença aparece com o lugar exato onde as versões se separam.
