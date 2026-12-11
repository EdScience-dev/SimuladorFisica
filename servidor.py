"""Servidor local para rodar o simulador no navegador.

Serve as duas versões: index.html (JavaScript, a principal) e python.html (PyScript).
A versão JavaScript também abre com dois cliques no index.html, sem servidor. A versão
Python não: o PyScript precisa buscar os arquivos .py por HTTP. Rode:

    py servidor.py            (abre o navegador sozinho)
    py servidor.py 8080       (outra porta)

No VS Code: abra este arquivo e clique em ▶ (Run Python File), no canto superior direito.
Para parar, clique no ícone de lixeira do terminal ou use Ctrl+C.

O servidor desliga o cache, para que edições nos .py apareçam ao recarregar a página.
"""
import http.server
import os
import socketserver
import sys
import threading
import webbrowser

PORTA = next((int(a) for a in sys.argv[1:] if a.isdigit()), 8765)
PASTA = os.path.dirname(os.path.abspath(__file__))


class SemCache(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".py": "text/plain; charset=utf-8",
        ".toml": "text/plain; charset=utf-8",
        ".js": "text/javascript",
        ".svg": "image/svg+xml",
    }

    def __init__(self, *a, **k):
        super().__init__(*a, directory=PASTA, **k)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, formato, *args):
        if "--verboso" in sys.argv:
            super().log_message(formato, *args)


def main():
    url = f"http://localhost:{PORTA}/"
    try:
        srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORTA), SemCache)
    except OSError:
        # porta ocupada: quase sempre é o próprio simulador, já rodando em outro terminal
        print(f"A porta {PORTA} já está em uso (o simulador provavelmente já está rodando).")
        print(f"Abrindo {url} no navegador.")
        if "--sem-navegador" not in sys.argv:
            webbrowser.open(url)
        return
    with srv:
        print(f"Simulador de Física rodando em {url}")
        print(f"Versão Python (PyScript): {url}python.html")
        print("Feche esta janela (ou Ctrl+C) para parar.")
        if "--sem-navegador" not in sys.argv:
            threading.Timer(0.6, lambda: webbrowser.open(url)).start()
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
