"""
simulador_estrategia.py — Simulador de Estratégias de Banca

Simula estratégias de gestão de banca (fixa e martingale) usando
dados históricos reais via simulação Monte Carlo.

⚠️ Este módulo é apenas para análise. NÃO realiza apostas.
"""

import os
import sys
import json
import random
from datetime import datetime
from collections import Counter

# Adiciona o diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from execution.db_manager import buscar_todos_resultados, contar_resultados


# ─── Configuração Padrão da Estratégia ───────────────────────────────────────
CONFIG_PADRAO = {
    "banca_inicial": 10.0,
    "meta_diaria": 12.0,
    "stop_loss": 8.0,
    "max_operacoes": 5,
    "valor_aposta_base": 1.0,
    "cor_aposta": "vermelho",
    "tipo_estrategia": "fixa",  # "fixa" ou "martingale"
    "multiplicador_ganho": 2.0,  # Retorno ao ganhar (paga 2x na Blaze)
    "num_simulacoes": 1000
}


def obter_distribuicao_empirica(resultados):
    """
    Calcula a distribuição empírica das cores a partir dos dados reais.

    Args:
        resultados (list[dict]): Dados históricos do banco.

    Returns:
        dict: Probabilidades empíricas por cor.
    """
    cores = [r["resultado"] for r in resultados]
    total = len(cores)
    contagem = Counter(cores)

    return {
        cor: contagem.get(cor, 0) / total
        for cor in ["vermelho", "preto", "branco"]
    }


def simular_rodada(dist_empirica):
    """
    Simula uma rodada da roleta baseada na distribuição empírica.

    Args:
        dist_empirica (dict): Probabilidades por cor.

    Returns:
        str: Cor sorteada ('vermelho', 'preto' ou 'branco').
    """
    cores = list(dist_empirica.keys())
    probs = list(dist_empirica.values())
    return random.choices(cores, weights=probs, k=1)[0]


def simular_sessao_fixa(config, dist_empirica):
    """
    Simula uma sessão com estratégia de aposta fixa.

    A cada rodada aposta o mesmo valor na cor escolhida.
    Para quando atinge a meta, stop_loss ou max_operacoes.

    Returns:
        dict: Resultado da sessão (banca_final, operacoes, atingiu_meta, etc).
    """
    banca = config["banca_inicial"]
    aposta = config["valor_aposta_base"]
    operacoes = 0
    historico = [banca]
    max_banca = banca
    min_banca = banca

    while operacoes < config["max_operacoes"]:
        # Verifica condições de parada
        if banca >= config["meta_diaria"]:
            break
        if banca <= config["stop_loss"]:
            break
        if banca < aposta:
            break

        # Simula a rodada
        cor_saiu = simular_rodada(dist_empirica)
        operacoes += 1

        # Verifica resultado
        if cor_saiu == config["cor_aposta"]:
            # Ganhou: recebe aposta * multiplicador (lucro líquido)
            banca += aposta * (config["multiplicador_ganho"] - 1)
        else:
            # Perdeu: perde o valor da aposta
            banca -= aposta

        banca = round(banca, 2)
        historico.append(banca)
        max_banca = max(max_banca, banca)
        min_banca = min(min_banca, banca)

    return {
        "banca_final": banca,
        "operacoes": operacoes,
        "lucro": round(banca - config["banca_inicial"], 2),
        "atingiu_meta": banca >= config["meta_diaria"],
        "atingiu_stop": banca <= config["stop_loss"],
        "drawdown_max": round(max_banca - min_banca, 2),
        "historico": historico
    }


def simular_sessao_martingale(config, dist_empirica):
    """
    Simula uma sessão com estratégia Martingale.

    Dobra a aposta após cada perda, volta ao base após ganho.
    Para quando atinge a meta, stop_loss ou max_operacoes.

    Returns:
        dict: Resultado da sessão.
    """
    banca = config["banca_inicial"]
    aposta = config["valor_aposta_base"]
    operacoes = 0
    historico = [banca]
    max_banca = banca
    min_banca = banca

    while operacoes < config["max_operacoes"]:
        if banca >= config["meta_diaria"]:
            break
        if banca <= config["stop_loss"]:
            break
        if banca < aposta:
            break

        cor_saiu = simular_rodada(dist_empirica)
        operacoes += 1

        if cor_saiu == config["cor_aposta"]:
            # Ganhou: lucro líquido e volta ao valor base
            banca += aposta * (config["multiplicador_ganho"] - 1)
            aposta = config["valor_aposta_base"]
        else:
            # Perdeu: perde aposta e dobra para próxima
            banca -= aposta
            aposta = min(aposta * 2, banca)  # Não aposta mais do que tem

        banca = round(banca, 2)
        historico.append(banca)
        max_banca = max(max_banca, banca)
        min_banca = min(min_banca, banca)

    return {
        "banca_final": banca,
        "operacoes": operacoes,
        "lucro": round(banca - config["banca_inicial"], 2),
        "atingiu_meta": banca >= config["meta_diaria"],
        "atingiu_stop": banca <= config["stop_loss"],
        "drawdown_max": round(max_banca - min_banca, 2),
        "historico": historico
    }


def executar_simulacao_monte_carlo(config=None):
    """
    Executa N simulações Monte Carlo e calcula métricas agregadas.

    Args:
        config (dict, optional): Configurações da estratégia. Usa padrão se None.

    Returns:
        dict: Métricas agregadas da simulação ou None se sem dados.
    """
    if config is None:
        config = CONFIG_PADRAO.copy()

    # Verifica se há dados no banco
    total = contar_resultados()
    if total == 0:
        print("❌ Nenhum dado no banco. Execute o coletor primeiro.")
        return None

    resultados = buscar_todos_resultados()
    dist = obter_distribuicao_empirica(resultados)

    print("=" * 60)
    print("🎰 SIMULADOR DE ESTRATÉGIA — MONTE CARLO")
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    print(f"  💰 Banca inicial: R$ {config['banca_inicial']:.2f}")
    print(f"  🎯 Meta diária:   R$ {config['meta_diaria']:.2f}")
    print(f"  🛑 Stop-loss:     R$ {config['stop_loss']:.2f}")
    print(f"  🔄 Máx operações: {config['max_operacoes']}")
    print(f"  🎲 Estratégia:    {config['tipo_estrategia'].upper()}")
    print(f"  🎨 Cor apostada:  {config['cor_aposta']}")
    print(f"  📊 Simulações:    {config['num_simulacoes']}")
    print(f"\n  📈 Distribuição empírica:")
    for cor, prob in dist.items():
        emoji = {"vermelho": "🔴", "preto": "⚫", "branco": "⚪"}.get(cor, "")
        print(f"      {emoji} {cor}: {prob:.4f} ({prob*100:.2f}%)")
    print("-" * 60)

    # Seleciona função de simulação
    if config["tipo_estrategia"] == "martingale":
        simular = simular_sessao_martingale
    else:
        simular = simular_sessao_fixa

    # Executa as simulações
    resultados_sim = []
    for _ in range(config["num_simulacoes"]):
        resultado = simular(config, dist)
        resultados_sim.append(resultado)

    # Calcula métricas agregadas
    lucros = [r["lucro"] for r in resultados_sim]
    metas = sum(1 for r in resultados_sim if r["atingiu_meta"])
    stops = sum(1 for r in resultados_sim if r["atingiu_stop"])
    drawdowns = [r["drawdown_max"] for r in resultados_sim]
    operacoes = [r["operacoes"] for r in resultados_sim]
    n = config["num_simulacoes"]

    metricas = {
        "taxa_sucesso": round(metas / n * 100, 2),
        "taxa_quebra": round(stops / n * 100, 2),
        "lucro_medio": round(np.mean(lucros), 2),
        "lucro_mediano": round(np.median(lucros), 2),
        "desvio_padrao_lucro": round(np.std(lucros), 2),
        "drawdown_maximo": round(max(drawdowns), 2),
        "drawdown_medio": round(np.mean(drawdowns), 2),
        "operacoes_media": round(np.mean(operacoes), 1),
        "melhor_resultado": round(max(lucros), 2),
        "pior_resultado": round(min(lucros), 2)
    }

    # Exibe resultados
    print("\n📊 RESULTADOS DA SIMULAÇÃO:")
    print("-" * 50)
    print(f"  ✅ Taxa de sucesso (atingiu meta): {metricas['taxa_sucesso']}%")
    print(f"  ❌ Taxa de quebra (atingiu stop):  {metricas['taxa_quebra']}%")
    print(f"  💰 Lucro médio por sessão:         R$ {metricas['lucro_medio']:.2f}")
    print(f"  📊 Lucro mediano:                  R$ {metricas['lucro_mediano']:.2f}")
    print(f"  📉 Desvio padrão do lucro:         R$ {metricas['desvio_padrao_lucro']:.2f}")
    print(f"  📈 Melhor resultado:               R$ {metricas['melhor_resultado']:.2f}")
    print(f"  📉 Pior resultado:                 R$ {metricas['pior_resultado']:.2f}")
    print(f"  🔻 Drawdown máximo:                R$ {metricas['drawdown_maximo']:.2f}")
    print(f"  🔻 Drawdown médio:                 R$ {metricas['drawdown_medio']:.2f}")
    print(f"  🔄 Média de operações/sessão:      {metricas['operacoes_media']}")

    # Veredicto
    print("\n" + "=" * 60)
    if metricas["taxa_sucesso"] > 55:
        print("🟢 VEREDICTO: Estratégia com potencial (taxa > 55%)")
    elif metricas["taxa_sucesso"] > 45:
        print("🟡 VEREDICTO: Estratégia neutra (taxa entre 45-55%)")
    else:
        print("🔴 VEREDICTO: Estratégia desfavorável (taxa < 45%)")
    print("=" * 60)

    # Salva resultado em JSON
    tmp_dir = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".tmp"
    )
    os.makedirs(tmp_dir, exist_ok=True)
    caminho = os.path.join(tmp_dir, "simulacao_resultado.json")

    saida = {
        "gerado_em": datetime.now().isoformat(),
        "configuracao": {k: v for k, v in config.items() if k != "num_simulacoes"},
        "num_simulacoes": config["num_simulacoes"],
        "distribuicao_empirica": dist,
        "metricas": metricas
    }

    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, indent=2)

    print(f"\n💾 Resultado salvo em: {caminho}")
    return metricas


if __name__ == "__main__":
    executar_simulacao_monte_carlo()
