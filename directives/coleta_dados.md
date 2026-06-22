# Diretiva: Coleta de Dados da Roleta (Selenium)

## Objetivo
Coletar resultados da roleta online (Blaze) de forma automatizada, registrando cor e timestamp de cada rodada.

## Entrada
- URL do site: definida em `.env` como `ROLETA_URL`
- Credenciais (se necessário): `ROLETA_USER`, `ROLETA_PASS`

## Script de Execução
- `execution/coletor_selenium.py`

## Fluxo
1. Abrir navegador headless (Chrome)
2. Acessar a URL da roleta
3. Aguardar carregamento dos elementos de resultado
4. Capturar o resultado mais recente
5. Comparar com último resultado salvo para evitar duplicatas
6. Salvar novo resultado no banco SQLite via `db_manager.py`
7. Repetir a cada `INTERVALO_COLETA` segundos
8. Encerrar após `MAX_RODADAS` ou interrupção manual (Ctrl+C)

## Seletores CSS (Blaze Double)
- Container de resultados recentes: `div.entries` ou similar
- Cada resultado individual: elemento filho com classe de cor
- Cores mapeadas por classe CSS:
  - `red` → vermelho
  - `black` → preto  
  - `white` → branco (número 0)

> **NOTA:** Os seletores CSS podem mudar. Ao detectar falha de captura,
> atualizar esta diretiva com os novos seletores.

## Saída
Registro no banco SQLite com:
```json
{
  "timestamp": "2026-06-21 18:00:00",
  "resultado": "vermelho",
  "numero": 7
}
```

## Tratamento de Erros
- **Elemento não encontrado:** Aguardar 5s e tentar novamente (max 3 tentativas)
- **Timeout de página:** Recarregar e tentar novamente
- **Sessão expirada:** Refazer login se necessário
- **Desconexão:** Log do erro e tentativa de reconexão

## Aprendizados
- _Atualizar conforme erros forem descobertos_
