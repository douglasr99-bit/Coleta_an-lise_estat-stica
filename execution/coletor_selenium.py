"""
coletor_selenium.py — Coletor de Dados da Roleta via Selenium

Acessa a página da roleta (Blaze Double), captura os resultados
exibidos na interface e armazena no banco de dados SQLite.

⚠️ Este script NÃO realiza apostas. Apenas coleta dados.
"""

import os
import sys
import time
import signal
from datetime import datetime
from dotenv import load_dotenv

# Adiciona o diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException, NoSuchElementException, WebDriverException
)

try:
    from webdriver_manager.chrome import ChromeDriverManager
except ImportError:
    ChromeDriverManager = None

from execution.db_manager import criar_tabelas, inserir_resultado

# Carrega variáveis de ambiente
load_dotenv()

# Configurações do .env
ROLETA_URL = os.getenv("ROLETA_URL", "https://blaze1.space/pt/games/double")
INTERVALO_COLETA = int(os.getenv("INTERVALO_COLETA", "30"))
MAX_RODADAS = int(os.getenv("MAX_RODADAS", "0"))
HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
CHROMEDRIVER_PATH = os.getenv("CHROMEDRIVER_PATH", "")

# Flag de controle para encerramento gracioso
executando = True

def signal_handler(sig, frame):
    """Captura Ctrl+C para encerrar o loop."""
    global executando
    print("\n🛑 Interrupção detectada. Encerrando...")
    executando = False

signal.signal(signal.SIGINT, signal_handler)


def configurar_navegador():
    """Configura e retorna instância do Chrome com opções anti-detecção."""
    opts = Options()
    if HEADLESS:
        opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--window-size=1920,1080")
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_argument(
        "--user-agent=Mozilla/5.0 (X11; Linux x86_64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    opts.add_experimental_option("prefs", {
        "profile.default_content_setting_values.notifications": 2
    })

    if CHROMEDRIVER_PATH:
        svc = Service(CHROMEDRIVER_PATH)
    elif ChromeDriverManager:
        svc = Service(ChromeDriverManager().install())
    else:
        svc = Service()

    driver = webdriver.Chrome(service=svc, options=opts)
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    })
    return driver


def mapear_cor(elemento):
    """Identifica a cor do resultado pelas classes CSS ou texto."""
    classes = elemento.get_attribute("class").lower()
    texto = elemento.text.strip()

    # Identifica pela classe CSS
    if "red" in classes:
        return "vermelho"
    elif "black" in classes:
        return "preto"
    elif "white" in classes:
        return "branco"

    # Fallback: identifica pelo número (0=branco, 1-7=vermelho, 8-14=preto)
    try:
        n = int(texto)
        if n == 0:
            return "branco"
        elif 1 <= n <= 7:
            return "vermelho"
        elif 8 <= n <= 14:
            return "preto"
    except (ValueError, TypeError):
        pass

    return "desconhecido"


def extrair_numero(elemento):
    """Extrai o número sorteado do texto do elemento."""
    try:
        return int(elemento.text.strip())
    except (ValueError, TypeError):
        return None


# Seletores CSS em ordem de prioridade
SELETORES = [
    "div.entries div.entry",
    "div.entries > div",
    "div.roulette-previous div.entry",
    "[class*='recent'] [class*='entry']",
]


def capturar_resultados(driver):
    """Captura resultados visíveis na página usando múltiplos seletores."""
    for seletor in SELETORES:
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, seletor))
            )
            elementos = driver.find_elements(By.CSS_SELECTOR, seletor)
            resultados = []
            for elem in elementos:
                cor = mapear_cor(elem)
                if cor != "desconhecido":
                    resultados.append({"cor": cor, "numero": extrair_numero(elem)})
            if resultados:
                return resultados
        except (TimeoutException, NoSuchElementException):
            continue
    return []


def iniciar_coleta():
    """Loop principal de coleta de dados da roleta."""
    global executando

    print("=" * 60)
    print("📊 COLETOR DE DADOS — ROLETA (BLAZE DOUBLE)")
    print(f"🌐 URL: {ROLETA_URL}")
    print(f"⏱️  Intervalo: {INTERVALO_COLETA}s | Headless: {HEADLESS}")
    print("=" * 60)

    criar_tabelas()
    rodadas = 0
    erros = 0
    driver = None

    try:
        print("🚀 Iniciando navegador...")
        driver = configurar_navegador()
        driver.get(ROLETA_URL)
        time.sleep(5)
        print("✅ Página carregada.\n")

        ultimo = None

        while executando:
            if MAX_RODADAS > 0 and rodadas >= MAX_RODADAS:
                print(f"\n🏁 Limite de {MAX_RODADAS} rodadas atingido.")
                break

            try:
                resultados = capturar_resultados(driver)

                if not resultados:
                    erros += 1
                    if erros >= 5:
                        print("🔄 Recarregando página...")
                        driver.refresh()
                        time.sleep(5)
                        erros = 0
                    time.sleep(INTERVALO_COLETA)
                    continue

                erros = 0
                atual = resultados[0]

                if atual != ultimo:
                    reg_id = inserir_resultado(atual["cor"], atual["numero"])
                    rodadas += 1
                    ultimo = atual
                    emoji = {"vermelho": "🔴", "preto": "⚫", "branco": "⚪"}.get(atual["cor"], "❓")
                    agora = datetime.now().strftime("%H:%M:%S")
                    num = f" ({atual['numero']})" if atual["numero"] is not None else ""
                    print(f"[{agora}] {emoji} {atual['cor'].upper()}{num} — #{reg_id} | Total: {rodadas}")

                time.sleep(INTERVALO_COLETA)

            except WebDriverException as e:
                erros += 1
                print(f"❌ Erro: {e}")
                if erros >= 5:
                    driver.quit()
                    time.sleep(5)
                    driver = configurar_navegador()
                    driver.get(ROLETA_URL)
                    time.sleep(5)
                    erros = 0
                time.sleep(INTERVALO_COLETA)

    except Exception as e:
        print(f"\n💀 Erro fatal: {e}")
    finally:
        if driver:
            try:
                driver.quit()
            except Exception:
                pass
        print(f"\n📊 Sessão encerrada. Rodadas coletadas: {rodadas}")


if __name__ == "__main__":
    iniciar_coleta()
