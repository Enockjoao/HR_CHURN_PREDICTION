# src/ingest.py
import pandas as pd
import sqlite3
import os
from anonimize import anonimize_dataframe

# --- Configurações ---
DB_NAME = 'data/hr_analytics.db' # Nosso arquivo de banco de dados SQLite
RAW_DATA_PATH = 'data/raw/HR-Employee-Attrition.csv' # Assumindo o nome padrão do CSV
STAGING_TABLE_NAME = 'bronze_hr_data'
# Colunas sensíveis (ou que seriam identificáveis em um cenário real)
SENSITIVE_COLUMNS = ['EmployeeNumber'] 
# Em datasets reais, teríamos 'EmployeeName', 'ID', etc.

def create_db_connection(db_name: str) -> sqlite3.Connection:
    """Cria uma conexão com o banco de dados SQLite."""
    conn = sqlite3.connect(db_name)
    print(f"Conexão com o banco de dados '{db_name}' estabelecida.")
    return conn

def run_ingestion():
    """Executa o pipeline de Extração, Anonimização e Carregamento (E/L)."""
    if not os.path.exists(RAW_DATA_PATH):
        print(f"ERRO: Arquivo de dados não encontrado em {RAW_DATA_PATH}. Por favor, verifique o nome do CSV.")
        return

    # 1. EXTRAÇÃO (E)
    df_bruto = pd.read_csv(RAW_DATA_PATH)
    print(f"Dados brutos extraídos. Linhas: {len(df_bruto)}")

    # 2. GOVERNANÇA (LGPD Simulação)
    df_anonimizado = anonimize_dataframe(df_bruto, SENSITIVE_COLUMNS)

    # 3. CARREGAMENTO (L) - Camada BRONZE
    conn = None
    try:
        conn = create_db_connection(DB_NAME)
        
        # Carrega o DataFrame no SQLite. 
        # if_exists='replace' para facilitar o desenvolvimento inicial. 
        # Para produção, usar 'append' ou 'fail'.
        df_anonimizado.to_sql(
            STAGING_TABLE_NAME, 
            conn, 
            if_exists='replace', 
            index=False
        )
        print(f"Dados carregados com sucesso na tabela '{STAGING_TABLE_NAME}' (Camada BRONZE).")
        
        # Ponto de checagem: Qualidade de Dados Mínima
        count = pd.read_sql(f"SELECT COUNT(*) FROM {STAGING_TABLE_NAME}", conn).iloc[0, 0]
        print(f"Confirmação: {count} registros na tabela BRONZE.")

    except Exception as e:
        print(f"Erro durante o carregamento dos dados: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    run_ingestion()