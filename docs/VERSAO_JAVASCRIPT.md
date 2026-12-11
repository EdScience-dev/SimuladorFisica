# Por que existe uma versão em JavaScript

O Laboratório Virtual de Física nasceu em Python. O código roda dentro do navegador com o
[PyScript](https://pyscript.net), que leva um interpretador Python inteiro (Pyodide, compilado
para WebAssembly) até a página. A versão em JavaScript faz **exatamente as mesmas simulações**, com
os mesmos textos, controles, medidas e desenhos. A diferença é que o navegador já entende
JavaScript e não precisa baixar um interpretador antes de começar.

Por isso a versão JavaScript passou a ser a **principal**: é ela que abre no endereço do site.
A versão Python continua no projeto, completa e funcionando, em `python.html`.

## Vantagens

### 1. Abre na hora, mesmo em internet fraca

Medição na primeira visita (cache vazio):

| | Versão JavaScript | Versão Python (PyScript) |
|---|---|---|
| Dados baixados | **0,44 MB** | 5,97 MB |
| Tempo até poder usar | **0,6 s** | 3,5 s |
| Arquivos pedidos ao servidor | 19 | 40 |

*Valores medidos com a Mecânica já traduzida, no Edge e com servidor local. As fontes e o KaTeX estão
incluídos nas duas colunas. A versão Python baixa os 6 MB do interpretador antes de mostrar qualquer
coisa.*

Esses 6 MB pesam muito no celular do aluno, no plano de dados pré-pago e no Wi-Fi da escola
dividido por uma turma inteira. Numa conexão de 2 Mbit/s, o interpretador sozinho leva uns 25 s
para chegar. A versão JavaScript inteira chega em 2 a 3 s.

### 2. Funciona com dois cliques, sem servidor

Dá para abrir o `index.html` direto do computador, do pendrive ou de uma pasta compartilhada, sem
instalar nada e sem rodar `servidor.py`. A versão Python não abre assim: o PyScript precisa buscar
os arquivos `.py` por HTTP.

### 3. Publica em qualquer hospedagem gratuita

O site é feito só de arquivos estáticos (HTML, CSS e JS). Isso basta para GitHub Pages, Netlify,
Cloudflare Pages ou qualquer servidor de arquivos. Dá para mandar um link e qualquer pessoa abre no
navegador, inclusive no celular. Veja [PUBLICAR.md](PUBLICAR.md).

### 4. Roda melhor em computadores e celulares simples

O laço de animação roda direto no motor JavaScript do navegador, sem a camada de tradução entre
Python e o canvas. Sobra mais folga para manter os 60 quadros por segundo em máquinas modestas.

### 5. Menos dependências externas

A versão JavaScript não depende da disponibilidade da CDN do PyScript nem de uma versão específica
do Pyodide. As únicas dependências externas são opcionais: as fontes e o KaTeX, que desenha as
equações. Sem internet, o navegador usa fontes parecidas.

## O que se perde, e como isso foi resolvido

| Custo | Como foi tratado |
|---|---|
| **Dois códigos para manter.** Uma correção feita só num lado faria as versões divergirem. | Os textos têm **uma fonte só** (ver abaixo), e o **teste de paridade** acusa qualquer diferença de comportamento entre as duas versões. |
| **O "feito em Python" deixa de ser a vitrine.** | A versão Python continua no site (`python.html`) e no repositório. Ela é a referência: o JS é traduzido a partir dela, linha a linha, com os mesmos nomes. |
| **Trabalho de tradução.** São 22 simulações. | A tradução foi feita por etapas, uma área por vez. Até terminar, as simulações ainda não traduzidas continuam no menu e abrem na versão Python, então nada fica de fora. |

## Como as duas versões ficam iguais

1. **Uma fonte só para os textos.** Título, resumo, teoria, desafios, dicas, lista de controles e
   configuração do gráfico continuam escritos uma única vez, nas classes Python de `sims/`. O script
   `ferramentas/exportar_dados.py` gera `js/dados.js` a partir delas. Corrigiu um texto? Rode o
   exportador e as duas versões mudam juntas.

2. **Tradução espelhada.** Cada classe JavaScript em `js/sims/` tem os mesmos métodos, os mesmos
   nomes de variáveis e a mesma ordem de comandos da classe Python correspondente. Quem muda a física
   num lado encontra o mesmo trecho no outro sem procurar.

3. **Teste de paridade** (`testes/paridade.py`). Roda as duas versões lado a lado, nos mesmos
   cenários, e compara cada chamada de desenho no canvas, cada medida, cada ponto do gráfico, o tempo
   e o cursor do mouse. Os cenários são cerca de 30 por simulação:
   - valores padrão e cada controle nos extremos;
   - mouse arrastando em uma grade de pontos;
   - troca de tema;
   - velocidades diferentes;
   - execuções longas com reinício;
   - cenários escritos à mão.

   Qualquer diferença aparece com o ponto exato onde as versões se separam. A opção `--cobertura`
   lista as linhas do Python que nenhum cenário executou, para que nada fique sem comparação.

## Estado da tradução

| Área | Simulações | Versão JavaScript |
|---|---|---|
| Mecânica | 5 | ✅ traduzida e verificada |
| Eletricidade | 3 | em Python (abre em `python.html`) |
| Magnetismo | 5 | em Python |
| Eletromagnetismo | 2 | em Python |
| Ondas e Óptica | 4 | em Python |
| Termodinâmica | 3 | em Python |
