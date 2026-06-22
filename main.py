"""
main.py — Orquestrador Principal (Layer 2 - DOE Framework)

Menu interativo que conecta todos os módulos do projeto:
- Coletor Selenium (coleta de dados)
- Análise Estatística (métricas e testes)
- Simulador de Estratégia (Monte Carlo)

⚠️ Este projeto é exclusivamente para coleta e análise estatística.
"""

import sys
import os

# Garante que o diretório raiz está no path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from execution.db_manager import criar_tabelas, contar_resultados, limpar_banco


def exibir_menu():
    """Exibe o menu principal do sistema."""
    print("\n" + "=" * 60)
    print("📊 APOSTA CONTROLADA — Análise Estatística de Roleta")
    print("=" * 60)

    total = contar_resultados()
    print(f"📋 Registros no banco: {total}")
    print("-" * 60)
    print("  [1] 🔍 Iniciar coleta de dados (Selenium)")
    print("  [2] 📊 Gerar relatório estatístico")
    print("  [3] 🎰 Simular estratégia (Monte Carlo)")
    print("  [4] ⚙️  Configurar simulação personalizada")
    print("  [5] 🗑️  Limpar banco de dados")
    print("  [6] 📦 Inserir dados de teste (demonstração)")
    print("  [0] ❌ Sair")
    print("-" * 60)


def opcao_coleta():
    """Inicia o coletor Selenium."""
    print("\n🔍 Iniciando coletor Selenium...")
    print("⚠️  Certifique-se de ter o Chrome e ChromeDriver instalados.")
    print("   Pressione Ctrl+C para encerrar a coleta.\n")

    from execution.coletor_selenium import iniciar_coleta
    iniciar_coleta()


def opcao_analise():
    """Gera o relatório estatístico."""
    from execution.analise_estatistica import gerar_relatorio_completo
    gerar_relatorio_completo()


def opcao_simulacao():
    """Executa simulação Monte Carlo com configuração padrão."""
    from execution.simulador_estrategia import executar_simulacao_monte_carlo
    executar_simulacao_monte_carlo()


def opcao_simulacao_personalizada():
    """Permite configurar parâmetros personalizados para a simulação."""
    from execution.simulador_estrategia import executar_simulacao_monte_carlo, CONFIG_PADRAO

    print("\n⚙️  CONFIGURAÇÃO PERSONALIZADA")
    print("Pressione Enter para usar o valor padrão.\n")

    config = CONFIG_PADRAO.copy()

    try:
        # Banca inicial
        val = input(f"  💰 Banca inicial [R$ {config['banca_inicial']:.2f}]: ").strip()
        if val:
            config["banca_inicial"] = float(val)

        # Meta diária
        val = input(f"  🎯 Meta diária [R$ {config['meta_diaria']:.2f}]: ").strip()
        if val:
            config["meta_diaria"] = float(val)

        # Stop-loss
        val = input(f"  🛑 Stop-loss [R$ {config['stop_loss']:.2f}]: ").strip()
        if val:
            config["stop_loss"] = float(val)

        # Máximo de operações
        val = input(f"  🔄 Máx. operações [{config['max_operacoes']}]: ").strip()
        if val:
            config["max_operacoes"] = int(val)

        # Valor da aposta base
        val = input(f"  💵 Aposta base [R$ {config['valor_aposta_base']:.2f}]: ").strip()
        if val:
            config["valor_aposta_base"] = float(val)

        # Cor da aposta
        val = input(f"  🎨 Cor (vermelho/preto) [{config['cor_aposta']}]: ").strip()
        if val in ["vermelho", "preto"]:
            config["cor_aposta"] = val

        # Tipo de estratégia
        val = input(f"  🎲 Estratégia (fixa/martingale) [{config['tipo_estrategia']}]: ").strip()
        if val in ["fixa", "martingale"]:
            config["tipo_estrategia"] = val

        # Número de simulações
        val = input(f"  📊 Nº de simulações [{config['num_simulacoes']}]: ").strip()
        if val:
            config["num_simulacoes"] = int(val)

    except ValueError:
        print("⚠️  Valor inválido. Usando configuração padrão.")
        config = CONFIG_PADRAO.copy()

    executar_simulacao_monte_carlo(config)


def opcao_limpar_banco():
    """Limpa todos os dados do banco após confirmação."""
    confirmacao = input("\n⚠️  Tem certeza que deseja APAGAR todos os dados? (sim/nao): ").strip().lower()
    if confirmacao == "sim":
        limpar_banco()
        print("✅ Banco de dados limpo com sucesso.")
    else:
        print("❌ Operação cancelada.")


def opcao_dados_teste():
    """Insere dados de teste para demonstração do sistema."""
    import random
    from execution.db_manager import inserir_resultado
    from datetime import datetime, timedelta

    qtd = input("\n📦 Quantos registros de teste? [500]: ").strip()
    qtd = int(qtd) if qtd else 500

    print(f"📦 Inserindo {qtd} registros de teste...")

    # Distribuição teórica: 7/15 vermelho, 7/15 preto, 1/15 branco
    cores = ["vermelho"] * 7 + ["preto"] * 7 + ["branco"] * 1
    agora = datetime.now()

    for i in range(qtd):
        cor = random.choice(cores)

        # Gera número correspondente à cor
        if cor == "branco":
            numero = 0
        elif cor == "vermelho":
            numero = random.randint(1, 7)
        else:
            numero = random.randint(8, 14)

        # Timestamp sequencial (a cada ~30 segundos)
        ts = (agora - timedelta(seconds=30 * (qtd - i))).strftime("%Y-%m-%d %H:%M:%S")
        inserir_resultado(cor, numero, ts)

    print(f"✅ {qtd} registros inseridos com sucesso!")
    print("   Agora você pode rodar a análise ou simulação.")


def main():
    """Função principal — loop do menu interativo."""
    # Inicializa o banco de dados
    criar_tabelas()

    while True:
        exibir_menu()

        try:
            escolha = input("  Escolha uma opção: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n👋 Encerrando...")
            break

        if escolha == "1":
            opcao_coleta()
        elif escolha == "2":
            opcao_analise()
        elif escolha == "3":
            opcao_simulacao()
        elif escolha == "4":
            opcao_simulacao_personalizada()
        elif escolha == "5":
            opcao_limpar_banco()
        elif escolha == "6":
            opcao_dados_teste()
        elif escolha == "0":
            print("\n👋 Até logo!")
            break
        else:
            print("❌ Opção inválida. Tente novamente.")


if __name__ == "__main__":
    main()
