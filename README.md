# 📊 Aposta Controlada — Análise Estatística de Roleta

## Sobre o Projeto

Sistema de **coleta e análise estatística** de resultados de roleta online (Blaze Double).

⚠️ **Este projeto NÃO realiza apostas automáticas.** Foco exclusivo em dados e estatística.

## Arquitetura DOE

O projeto segue o framework **Diretiva → Orquestração → Execução**:

- **Diretivas** (`directives/`): SOPs que definem o que fazer
- **Orquestração** (`main.py`): Menu interativo que conecta tudo
- **Execução** (`execution/`): Scripts determinísticos

## Módulos

| Módulo | Arquivo | Função |
|--------|---------|--------|
| Banco de Dados | `execution/db_manager.py` | CRUD SQLite |
| Coletor | `execution/coletor_selenium.py` | Scraping via Selenium |
| Análise | `execution/analise_estatistica.py` | Métricas estatísticas |
| Simulador | `execution/simulador_estrategia.py` | Monte Carlo |

## Instalação

```bash
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

O menu interativo oferece:
1. Coleta de dados (Selenium)
2. Relatório estatístico
3. Simulação Monte Carlo
4. Configuração personalizada
5. Dados de teste para demonstração

## Métricas Calculadas

- Frequência absoluta/relativa por cor
- Probabilidade empírica vs teórica
- Sequências consecutivas (streaks)
- Teste qui-quadrado (χ²)
- Simulação Monte Carlo (estratégia fixa e martingale)
