@echo off
REM Gera os prints de todas as simulacoes na pasta screenshots\ (Edge sem janela).
REM Precisa de internet na primeira vez (PyScript, Pyodide, KaTeX e fontes).
cd /d "%~dp0"
set "PY=py"
where py >nul 2>nul || set "PY=python"
echo Iniciando o servidor local...
start "SimuladorServidor" /min %PY% servidor.py --sem-navegador
timeout /t 3 /nobreak >nul
echo Abrindo cada simulacao e salvando os prints (leva alguns minutos)...
REM --py: tira os prints da versao Python, que ainda tem as 22 simulacoes (as duas versoes
REM desenham igual). Quando a traducao para JavaScript terminar, pode tirar o --py.
%PY% testes\teste_navegador.py --py --pasta=screenshots
taskkill /fi "WINDOWTITLE eq SimuladorServidor*" /t /f >nul 2>nul
echo.
echo Prints salvos em: %~dp0screenshots
pause
