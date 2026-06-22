"""
analise_estatistica.py — Módulo de Análise Estatística

Calcula métricas estatísticas sobre os dados coletados da roleta:
frequências, probabilidades, sequências, teste qui-quadrado e mais.
"""

import os
import sys
import json
from collections import Counter
from datetime import datetime

# Adiciona o diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from scipy import stats

from execution.db_manager import buscar_todos_resultados, contar_resultados


# ─── Probabilidades Teóricas da Roleta Blaze Double ──────────────────────────
# Total: 15 números (0 a 14)
# Branco: 1 número (0) → 1/15 ≈ 6.67%
# Vermelho: 7 números (1-7) → 7/15 ≈ 46.67%
# Preto: 7 números (8-14) → 7/15 ≈ 46.67%
PROB_TEORICA = {
    "branco": 1 / 15,
    "vermelho": 7 / 15,
    "preto": 7 / 15
}


def calcular_frequencias(resultados):
    """
    Calcula frequência absoluta e relativa de cada cor.

    Args:
        resultados (list[dict]): Lista de resultados do banco.

    Returns:
        dict: Frequências absolutas e relativas por cor.
    """
    cores = [r["resultado"] for r in resultados]
    total = len(cores)
    contagem = Counter(cores)

    freq = {}
    for cor in ["vermelho", "preto", "branco"]:
        abs_count = contagem.get(cor, 0)
        freq[cor] = {
            "absoluta": abs_count,
            "relativa": round(abs_count / total * 100, 2) if total > 0 else 0,
            "probabilidade_empirica": round(abs_count / total, 4) if total > 0 else 0,
            "probabilidade_teorica": round(PROB_TEORICA.get(cor, 0), 4)
        }

    return freq


def calcular_sequencias(resultados):
    """
    Calcula as sequências (streaks) de cores consecutivas.

    Args:
        resultados (list[dict]): Lista de resultados do banco.

    Returns:
        dict: Informações sobre streaks por cor.
    """
    cores = [r["resultado"] for r in resultados]
    if not cores:
        return {}

    # Rastreia todas as sequências por cor
    streaks = {"vermelho": [], "preto": [], "branco": []}
    streak_atual = 1

    for i in range(1, len(cores)):
        if cores[i] == cores[i - 1]:
            streak_atual += 1
        else:
            cor_anterior = cores[i - 1]
            if cor_anterior in streaks:
                streaks[cor_anterior].append(streak_atual)
            streak_atual = 1

    # Adiciona a última sequência
    if cores:
        ultima_cor = cores[-1]
        if ultima_cor in streaks:
            streaks[ultima_cor].append(streak_atual)

    # Calcula estatísticas das sequências
    resultado = {}
    for cor, lista in streaks.items():
        if lista:
            resultado[cor] = {
                "maior_sequencia": max(lista),
                "media_sequencia": round(np.mean(lista), 2),
                "total_sequencias": len(lista),
                "distribuicao": dict(Counter(lista))
            }
        else:
            resultado[cor] = {
                "maior_sequencia": 0,
                "media_sequencia": 0,
                "total_sequencias": 0,
                "distribuicao": {}
            }

    return resultado


def teste_qui_quadrado(resultados):
    """
    Realiza o teste qui-quadrado para verificar aleatoriedade.

    Compara frequências observadas com as esperadas (teóricas).

    Args:
        resultados (list[dict]): Lista de resultados do banco.

    Returns:
        dict: Estatística χ², p-valor e interpretação.
    """
    cores = [r["resultado"] for r in resultados]
    total = len(cores)
    contagem = Counter(cores)

    # Frequências observadas e esperadas
    observado = []
    esperado = []
    categorias = ["vermelho", "preto", "branco"]

    for cor in categorias:
        observado.append(contagem.get(cor, 0))
        esperado.append(total * PROB_TEORICA[cor])

    # Teste qui-quadrado
    chi2, p_valor = stats.chisquare(observado, esperado)

    # Interpretação
    if p_valor > 0.05:
        interpretacao = "✅ Resultados CONSISTENTES com aleatoriedade (p > 0.05)"
    else:
        interpretacao = "⚠️ Possível VIÉS detectado (p ≤ 0.05) — investigar mais"

    return {
        "chi_quadrado": round(chi2, 4),
        "p_valor": round(p_valor, 6),
        "graus_liberdade": len(categorias) - 1,
        "interpretacao": interpretacao,
        "observado": dict(zip(categorias, observado)),
        "esperado": {c: round(e, 2) for c, e in zip(categorias, esperado)}
    }


def calcular_metricas_dispersao(resultados):
    """
    Calcula métricas de dispersão dos resultados.

    Converte cores para valores numéricos para análise:
    branco=0, vermelho=1, preto=2

    Args:
        resultados (list[dict]): Lista de resultados do banco.

    Returns:
        dict: Variância, desvio padrão e coeficiente de variação.
    """
    mapa = {"branco": 0, "vermelho": 1, "preto": 2}
    valores = [mapa.get(r["resultado"], -1) for r in resultados]
    valores = [v for v in valores if v >= 0]

    if not valores:
        return {"variancia": 0, "desvio_padrao": 0, "coeficiente_variacao": 0}

    arr = np.array(valores)
    media = np.mean(arr)

    return {
        "variancia": round(np.var(arr), 4),
        "desvio_padrao": round(np.std(arr), 4),
        "coeficiente_variacao": round(np.std(arr) / media * 100, 2) if media != 0 else 0
    }


def gerar_relatorio_completo():
    """
    Gera relatório estatístico completo com todas as métricas.

    Returns:
        dict: Relatório completo ou None se não houver dados.
    """
    total = contar_resultados()
    if total == 0:
        print("❌ Nenhum dado no banco. Execute o coletor primeiro.")
        return None

    resultados = buscar_todos_resultados()

    print("=" * 60)
    print("📊 RELATÓRIO ESTATÍSTICO — ROLETA")
    print(f"📅 Gerado em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📋 Total de registros: {total}")
    print("=" * 60)

    # 1. Frequências
    freq = calcular_frequencias(resultados)
    print("\n🎯 FREQUÊNCIAS E PROBABILIDADES:")
    print("-" * 50)
    for cor, dados in freq.items():
        emoji = {"vermelho": "🔴", "preto": "⚫", "branco": "⚪"}.get(cor, "")
        print(f"  {emoji} {cor.upper():<12} "
              f"| Freq: {dados['absoluta']:>5} ({dados['relativa']:>6.2f}%) "
              f"| P(emp): {dados['probabilidade_empirica']:.4f} "
              f"| P(teor): {dados['probabilidade_teorica']:.4f}")

    # 2. Sequências
    seq = calcular_sequencias(resultados)
    print("\n🔗 SEQUÊNCIAS (STREAKS):")
    print("-" * 50)
    for cor, dados in seq.items():
        emoji = {"vermelho": "🔴", "preto": "⚫", "branco": "⚪"}.get(cor, "")
        print(f"  {emoji} {cor.upper():<12} "
              f"| Maior: {dados['maior_sequencia']:>3} "
              f"| Média: {dados['media_sequencia']:>5.2f} "
              f"| Total: {dados['total_sequencias']:>4}")

    # 3. Teste qui-quadrado
    chi2 = teste_qui_quadrado(resultados)
    print("\n📐 TESTE QUI-QUADRADO (χ²):")
    print("-" * 50)
    print(f"  χ² = {chi2['chi_quadrado']}")
    print(f"  p-valor = {chi2['p_valor']}")
    print(f"  Graus de liberdade = {chi2['graus_liberdade']}")
    print(f"  {chi2['interpretacao']}")

    # 4. Dispersão
    disp = calcular_metricas_dispersao(resultados)
    print("\n📉 MÉTRICAS DE DISPERSÃO:")
    print("-" * 50)
    print(f"  Variância: {disp['variancia']}")
    print(f"  Desvio Padrão: {disp['desvio_padrao']}")
    print(f"  Coef. Variação: {disp['coeficiente_variacao']}%")

    print("\n" + "=" * 60)

    # Monta relatório para exportação
    relatorio = {
        "gerado_em": datetime.now().isoformat(),
        "total_registros": total,
        "frequencias": freq,
        "sequencias": seq,
        "qui_quadrado": chi2,
        "dispersao": disp
    }

    # Salva JSON
    tmp_dir = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".tmp"
    )
    os.makedirs(tmp_dir, exist_ok=True)
    caminho_json = os.path.join(tmp_dir, "relatorio_estatistico.json")

    with open(caminho_json, "w", encoding="utf-8") as f:
        json.dump(relatorio, f, ensure_ascii=False, indent=2)

    print(f"\n💾 Relatório salvo em: {caminho_json}")
    return relatorio


if __name__ == "__main__":
    gerar_relatorio_completo()
