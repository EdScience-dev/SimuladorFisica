# Publicar o simulador como site (grátis)

O simulador é um site estático: não tem banco de dados nem programa rodando no servidor. Por isso
qualquer hospedagem gratuita de arquivos serve. Depois de publicado, basta mandar o link: abre em
qualquer navegador, no computador ou no celular, sem instalar nada.

O endereço principal (`index.html`) abre a versão JavaScript. A versão Python fica no mesmo site,
em `python.html`.

## Opção recomendada: GitHub Pages

O código já está no GitHub, então é só ligar o Pages no próprio repositório.

1. Envie as mudanças para o GitHub (`git push`).
2. No GitHub, abra o repositório e vá em **Settings → Pages**.
3. Em **Build and deployment → Source**, escolha **Deploy from a branch**.
4. Em **Branch**, escolha `main` e a pasta `/ (root)`. Clique em **Save**.
5. Espere 1 ou 2 minutos. O endereço aparece no alto da mesma página:

   ```
   https://<usuario>.github.io/<repositorio>/
   ```

   Neste projeto: `https://edscience-dev.github.io/SimuladorFisica/`

A partir daí, cada `git push` na `main` atualiza o site sozinho em cerca de um minuto.

**Observações:**
- Na conta gratuita do GitHub, o Pages só funciona com repositório **público**.
- O arquivo vazio `.nojekyll` na raiz precisa continuar no projeto. Sem ele, o GitHub ignora os
  arquivos que começam com `_` (como `nucleo/__init__.py`), e a versão Python para de funcionar no
  site.
- Cada simulação tem um link próprio, bom para mandar direto para os alunos. Por exemplo:
  `https://edscience-dev.github.io/SimuladorFisica/#pendulo`

## Alternativas

| Serviço | Como publicar | Observação |
|---|---|---|
| **Netlify** | Arraste a pasta do projeto para <https://app.netlify.com/drop> | Não precisa de GitHub. Cria um endereço `*.netlify.app`. |
| **Cloudflare Pages** | Ligue ao repositório do GitHub em <https://pages.cloudflare.com> | Rede rápida no Brasil e domínio `*.pages.dev`. |
| **Pendrive ou pasta compartilhada** | Copie a pasta e abra o `index.html` com dois cliques | A versão JavaScript funciona sem servidor. Precisa de internet só para as fontes e as equações (KaTeX). |

## Usar um domínio próprio (opcional)

Se um dia quiser um endereço como `simulador.seudominio.com.br`: em **Settings → Pages → Custom
domain**, digite o domínio e siga as instruções de DNS mostradas pelo GitHub. O certificado HTTPS
é gratuito e automático.
