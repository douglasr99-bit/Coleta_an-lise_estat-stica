"""
db_manager.py — Gerenciador do Banco de Dados SQLite

Responsável por criar, inserir e consultar dados no banco local.
Usado por todos os outros módulos do projeto.
"""

import sqlite3
import os
from datetime import datetime
from dotenv import load_dotenv

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()

# Caminho padrão do banco de dados
DB_PATH = os.getenv("DB_PATH", "database/dados.sqlite")


def _get_project_root():
    """Retorna o caminho raiz do projeto (diretório pai de execution/)."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _get_db_path():
    """Retorna o caminho absoluto do banco de dados."""
    root = _get_project_root()
    db_path = os.path.join(root, DB_PATH)
    # Garante que o diretório existe
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    return db_path


def criar_tabelas():
    """
    Cria as tabelas necessárias no banco de dados, se não existirem.
    
    Tabela 'resultados':
        - id: chave primária autoincrementada
        - timestamp: data/hora do resultado (texto ISO 8601)
        - resultado: cor do resultado ('vermelho', 'preto', 'branco')
        - numero: número sorteado (0-14, opcional)
    """
    conn = sqlite3.connect(_get_db_path())
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resultados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            resultado TEXT NOT NULL,
            numero INTEGER
        )
    """)

    # Índice para consultas por timestamp
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_timestamp 
        ON resultados(timestamp)
    """)

    # Índice para consultas por resultado (cor)
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_resultado 
        ON resultados(resultado)
    """)

    conn.commit()
    conn.close()
    print("✅ Tabelas criadas/verificadas com sucesso.")


def inserir_resultado(resultado, numero=None, timestamp=None):
    """
    Insere um novo resultado no banco de dados.
    
    Args:
        resultado (str): Cor do resultado ('vermelho', 'preto', 'branco')
        numero (int, optional): Número sorteado
        timestamp (str, optional): Timestamp ISO 8601. Se None, usa o momento atual.
    
    Returns:
        int: ID do registro inserido
    """
    if timestamp is None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(_get_db_path())
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO resultados (timestamp, resultado, numero) VALUES (?, ?, ?)",
        (timestamp, resultado.lower(), numero)
    )

    registro_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return registro_id


def buscar_ultimo_resultado():
    """
    Retorna o último resultado registrado no banco.
    
    Returns:
        dict ou None: Dicionário com id, timestamp, resultado e numero.
    """
    conn = sqlite3.connect(_get_db_path())
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, timestamp, resultado, numero FROM resultados ORDER BY id DESC LIMIT 1"
    )
    row = cursor.fetchone()
    conn.close()

    if row:
        return {
            "id": row[0],
            "timestamp": row[1],
            "resultado": row[2],
            "numero": row[3]
        }
    return None


def buscar_todos_resultados(limite=None):
    """
    Retorna todos os resultados registrados, ordenados cronologicamente.
    
    Args:
        limite (int, optional): Limita a quantidade de resultados retornados.
    
    Returns:
        list[dict]: Lista de dicionários com os resultados.
    """
    conn = sqlite3.connect(_get_db_path())
    cursor = conn.cursor()

    query = "SELECT id, timestamp, resultado, numero FROM resultados ORDER BY id ASC"
    if limite:
        query += f" LIMIT {int(limite)}"

    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()

    return [
        {"id": r[0], "timestamp": r[1], "resultado": r[2], "numero": r[3]}
        for r in rows
    ]


def contar_resultados():
    """
    Retorna o total de resultados registrados no banco.
    
    Returns:
        int: Quantidade total de registros.
    """
    conn = sqlite3.connect(_get_db_path())
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM resultados")
    total = cursor.fetchone()[0]
    conn.close()
    return total


def buscar_por_periodo(data_inicio, data_fim):
    """
    Retorna resultados filtrados por período de datas.
    
    Args:
        data_inicio (str): Data/hora de início (formato ISO 8601)
        data_fim (str): Data/hora de fim (formato ISO 8601)
    
    Returns:
        list[dict]: Lista de resultados no período.
    """
    conn = sqlite3.connect(_get_db_path())
    cursor = conn.cursor()

    cursor.execute(
        """SELECT id, timestamp, resultado, numero 
           FROM resultados 
           WHERE timestamp BETWEEN ? AND ?
           ORDER BY id ASC""",
        (data_inicio, data_fim)
    )
    rows = cursor.fetchall()
    conn.close()

    return [
        {"id": r[0], "timestamp": r[1], "resultado": r[2], "numero": r[3]}
        for r in rows
    ]


def limpar_banco():
    """
    Remove todos os registros do banco de dados.
    ⚠️ Ação irreversível — usar com cautela.
    """
    conn = sqlite3.connect(_get_db_path())
    cursor = conn.cursor()
    cursor.execute("DELETE FROM resultados")
    conn.commit()
    conn.close()
    print("⚠️ Banco de dados limpo.")


# Inicialização automática — cria tabelas ao importar o módulo
if __name__ == "__main__":
    criar_tabelas()
    print(f"📁 Banco de dados em: {_get_db_path()}")
    print(f"📊 Total de registros: {contar_resultados()}")
