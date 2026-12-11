"""Teste no navegador real: abre o Edge sem janela, carrega cada simulação,
deixa rodar alguns segundos, confere se o tempo andou e se não houve erro, e
salva uma captura de tela de cada uma.

Usa o protocolo de depuração do Chromium (CDP) com um cliente WebSocket
mínimo, só com a biblioteca padrão. Requer o servidor rodando:

    py servidor.py --sem-navegador
    py testes/teste_navegador.py [--py] [--pasta=CAPTURAS] [--celular] [--tema=claro|escuro]
                                 [--porta-cdp=9333] [id1 id2 ...]

Sem --py testa a versão JavaScript (index.html); com --py, a versão Python (python.html).
Na versão JS, as simulações que ainda só existem em Python ficam de fora.
--tema escolhe o tema antes de a página abrir (sem ele, vale o padrão da página: claro).
--porta-cdp permite rodar vários testes ao mesmo tempo (uma porta para cada).
--porta=NNNN usa um servidor em outra porta (padrão 8765).
"""
import base64
import json
import os
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
URL = "http://localhost:%d/" % next((int(a.split("=", 1)[1]) for a in sys.argv[1:] if a.startswith("--porta=")),
                                    8765)
if "--py" in sys.argv:
    URL += "python.html"   # versão Python (PyScript); sem --py, testa a versão JavaScript (index.html)
PORTA_CDP = next((int(a.split("=", 1)[1]) for a in sys.argv[1:] if a.startswith("--porta-cdp=")), 9333)


class WS:
    """Cliente WebSocket mínimo (texto, sem extensões)."""

    def __init__(self, url):
        assert url.startswith("ws://")
        host_porta, caminho = url[5:].split("/", 1)
        host, porta = host_porta.split(":")
        self.s = socket.create_connection((host, int(porta)), timeout=60)
        chave = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall((f"GET /{caminho} HTTP/1.1\r\nHost: {host_porta}\r\nUpgrade: websocket\r\n"
                        f"Connection: Upgrade\r\nSec-WebSocket-Key: {chave}\r\n"
                        f"Sec-WebSocket-Version: 13\r\n\r\n").encode())
        resp = b""
        while b"\r\n\r\n" not in resp:
            resp += self.s.recv(4096)
        assert b" 101 " in resp.split(b"\r\n")[0], resp
        self.buf = resp.split(b"\r\n\r\n", 1)[1]

    def enviar(self, texto):
        dados = texto.encode()
        cab = bytearray([0x81])
        n = len(dados)
        if n < 126:
            cab.append(0x80 | n)
        elif n < 65536:
            cab.append(0x80 | 126)
            cab += struct.pack(">H", n)
        else:
            cab.append(0x80 | 127)
            cab += struct.pack(">Q", n)
        masc = os.urandom(4)
        cab += masc
        self.s.sendall(bytes(cab) + bytes(b ^ masc[i % 4] for i, b in enumerate(dados)))

    def _ler(self, n):
        while len(self.buf) < n:
            parte = self.s.recv(1 << 20)
            if not parte:
                raise ConnectionError("conexão fechada")
            self.buf += parte
        dados, self.buf = self.buf[:n], self.buf[n:]
        return dados

    def receber(self):
        msg = b""
        while True:
            b0, b1 = self._ler(2)
            n = b1 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._ler(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._ler(8))[0]
            msg += self._ler(n)
            if b0 & 0x80:
                return msg.decode("utf-8", "replace")


class CDP:
    def __init__(self, ws):
        self.ws = ws
        self.id = 0
        self.eventos = []

    def cmd(self, metodo, **params):
        self.id += 1
        meu = self.id
        self.ws.enviar(json.dumps({"id": meu, "method": metodo, "params": params}))
        while True:
            m = json.loads(self.ws.receber())
            if m.get("id") == meu:
                if "error" in m:
                    raise RuntimeError(m["error"])
                return m.get("result", {})
            self.eventos.append(m)

    def js(self, expr):
        r = self.cmd("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
        return r.get("result", {}).get("value")


def esperar(cdp, expr, limite=90):
    t0 = time.time()
    while time.time() - t0 < limite:
        if cdp.js(expr):
            return True
        time.sleep(0.5)
    return False


def main():
    pasta = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--pasta=")), None)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    pasta = pasta or os.path.join(tempfile.gettempdir(), "simulador_capturas")
    os.makedirs(pasta, exist_ok=True)
    perfil = tempfile.mkdtemp(prefix="edge_cdp_")
    proc = subprocess.Popen([EDGE, "--headless=new", "--disable-gpu", "--no-first-run",
                             f"--remote-debugging-port={PORTA_CDP}", f"--user-data-dir={perfil}",
                             "--window-size=1400,1000", "about:blank"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:
                alvos = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORTA_CDP}/json/list"))
                pagina = next(a for a in alvos if a["type"] == "page")
                break
            except Exception:
                time.sleep(0.5)
        cdp = CDP(WS(pagina["webSocketDebuggerUrl"]))
        cdp.cmd("Runtime.enable")
        cdp.cmd("Page.enable")
        tema = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--tema=")), None)
        if tema:
            cdp.cmd("Page.addScriptToEvaluateOnNewDocument",
                    source=f"try {{ localStorage.setItem('tema', '{tema}'); }} catch (e) {{}}")
        if "--celular" in sys.argv:
            cdp.cmd("Emulation.setDeviceMetricsOverride", width=390, height=844, deviceScaleFactor=2, mobile=True)
        else:
            cdp.cmd("Emulation.setDeviceMetricsOverride", width=1400, height=1000, deviceScaleFactor=1, mobile=False)
        cdp.cmd("Page.navigate", url=URL)
        t0 = time.time()
        if not esperar(cdp, "document.getElementById('carregando') && document.getElementById('carregando').hidden"):
            print("FALHA: a página não terminou de carregar.", cdp.js("document.getElementById('carregando-msg').textContent"))
            return 1
        print(f"{'Python' if '--py' in sys.argv else 'Página JS'} carregado em {time.time() - t0:.1f} s")
        ids = args or cdp.js("Array.from(document.querySelectorAll('#cartoes a:not([data-python])'))"
                             ".map(a => a.getAttribute('href').slice(1))")
        falhas = 0
        for ident in ids:
            cdp.js(f"location.hash = '{ident}'")
            time.sleep(1.5)
            # quadros por segundo reais (o laço do Python roda dentro do requestAnimationFrame)
            fps = cdp.js("""new Promise(ok => { let n = 0; const t0 = performance.now();
                function f() { n++; if (performance.now() - t0 < 1000) requestAnimationFrame(f);
                               else ok(Math.round(n * 1000 / (performance.now() - t0))); }
                requestAnimationFrame(f); })""")
            info = cdp.js("""({
                tempo: document.getElementById('tempo').textContent,
                erro: document.getElementById('erro').hidden ? '' : document.getElementById('erro').textContent,
                titulo: document.getElementById('sim-titulo').textContent,
                medidas: document.getElementById('medidas').innerText.split('\\n').length
            })""")
            png = cdp.cmd("Page.captureScreenshot", format="png")["data"]
            with open(os.path.join(pasta, f"{ident}.png"), "wb") as f:
                f.write(base64.b64decode(png))
            ok = not info["erro"]
            falhas += not ok
            print(f"{'OK   ' if ok else 'FALHA'} {ident:<20} {info['tempo']:<18} {fps:>3} qps  {info['erro'][:300]}")
        erros = [e for e in cdp.eventos if e.get("method") == "Runtime.exceptionThrown"
                 or (e.get("method") == "Runtime.consoleAPICalled" and e["params"].get("type") == "error")]
        for e in erros[:10]:
            print("console:", json.dumps(e["params"])[:600])
        print(f"\nCapturas em: {pasta}")
        return 1 if falhas or erros else 0
    finally:
        proc.terminate()


if __name__ == "__main__":
    sys.exit(main())
