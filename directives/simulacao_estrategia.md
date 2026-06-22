# Diretiva: Simulação de Estratégia de Banca

## Objetivo
Simular estratégias de gestão de banca usando dados históricos reais para avaliar viabilidade estatística.

## Entrada
- Dados históricos do banco SQLite
- Parâmetros da estratégia (configuráveis):
  - `banca_inicial`: R$ 10,00
  - `meta_diaria`: R$ 12,00 ou R$ 13,00
  - `stop_loss`: R$ 8,00
  - `max_operacoes`: 5
  - `valor_aposta`: definido pela estratégia
  - `cor_aposta`: "vermelho" (padrão)
  - `tipo_estrategia`: "fixa" ou "martingale"

## Script de Execução
- `execution/simulador_estrategia.py`

## Estratégias Disponíveis

### 1. Aposta Fixa
- Aposta o mesmo valor em todas as rodadas
- Para quando atinge meta ou stop_loss

### 2. Martingale
- Dobra a aposta após perda
- Volta ao valor base após ganho
- Para quando atinge meta, stop_loss ou max_operacoes

## Simulação Monte Carlo
- Roda N simulações (padrão: 1.000)
- Usa distribuição empírica dos dados reais
- Calcula:
  - Taxa de sucesso (atingiu meta)
  - Taxa de quebra de banca (atingiu stop_loss)
  - Lucro médio por sessão
  - Drawdown máximo
  - Desvio padrão do resultado

## Saída
- Relatório no terminal com métricas
- Exportação para `.tmp/simulacao_resultado.json`
- Histograma de resultados (opcional, Matplotlib)

## Interpretação
- Taxa de sucesso > 50% → estratégia tem algum mérito (investigar mais)
- Taxa de sucesso < 50% → estratégia é desfavorável
- Drawdown máximo alto → risco elevado de ruína

## Aprendizados
- _Atualizar conforme simulações forem refinadas_
