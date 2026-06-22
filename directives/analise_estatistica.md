# Diretiva: Análise Estatística dos Resultados

## Objetivo
Analisar os dados coletados da roleta para calcular métricas estatísticas e identificar padrões (ou confirmar aleatoriedade).

## Entrada
- Banco de dados SQLite: `database/dados.sqlite`
- Filtros opcionais: período de datas, quantidade mínima de registros

## Script de Execução
- `execution/analise_estatistica.py`

## Métricas Calculadas

### 1. Frequência e Probabilidade
- Frequência absoluta de cada cor (vermelho, preto, branco)
- Frequência relativa (%)
- Probabilidade empírica vs probabilidade teórica

### 2. Sequências (Streaks)
- Maior sequência consecutiva de cada cor
- Distribuição do tamanho das sequências
- Média de tamanho de streak

### 3. Testes Estatísticos
- Teste qui-quadrado (χ²) para aleatoriedade
- P-valor para significância estatística
- Intervalo de confiança para probabilidades

### 4. Métricas de Dispersão
- Variância dos resultados
- Desvio padrão
- Coeficiente de variação

## Saída
- Relatório em texto no terminal
- Dados exportáveis para `.tmp/relatorio_estatistico.json`
- Gráficos opcionais via Matplotlib salvos em `.tmp/`

## Interpretação
- P-valor do χ² > 0.05 → resultados consistentes com aleatoriedade
- P-valor do χ² < 0.05 → possível viés (investigar mais)
- Probabilidade empírica muito diferente da teórica → coletar mais dados

## Mínimo de Dados
- Recomendado: ≥ 1.000 resultados para análise confiável
- Mínimo aceitável: 200 resultados (com ressalvas)

## Aprendizados
- _Atualizar conforme análises forem refinadas_
