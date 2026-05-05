"""
run_ngrok.py - Inicia o Streamlit e expoe via ngrok publicamente
Execute: python run_ngrok.py
"""
import subprocess, time, threading, sys

NGROK_TOKEN = "3DHVoEFV4FzcptM01ZNVoXwAkKc_4FgEroEQeGEdMbHtdsXy6"
PORT = 8501

def start_streamlit():
    subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py",
                      "--server.port", str(PORT), "--server.headless", "true"])

try:
    from pyngrok import ngrok
    ngrok.set_auth_token(NGROK_TOKEN)
    print("Iniciando Streamlit...")
    t = threading.Thread(target=start_streamlit, daemon=True)
    t.start()
    time.sleep(4)
    tunnel = ngrok.connect(PORT)
    print("=" * 55)
    print(f"  SISTEMA ONLINE: {tunnel.public_url}")
    print("  Compartilhe este link para acesso externo.")
    print("=" * 55)
    print("Pressione Ctrl+C para encerrar.")
    while True:
        time.sleep(1)
except ImportError:
    print("pyngrok nao instalado. Rodando apenas localmente...")
    start_streamlit()
    print(f"Acesse: http://localhost:{PORT}")
    input("Pressione Enter para encerrar.")