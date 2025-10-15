# src/anonimize.py
import hashlib
import pandas as pd

def hash_value(value: str) -> str:
    """Aplica hash SHA-256 a um valor de string para pseudonimização."""
    # Garante que o valor seja string e codifica para bytes antes do hashing
    return hashlib.sha256(str(value).encode('utf-8')).hexdigest()

def anonimize_dataframe(df: pd.DataFrame, columns_to_hash: list) -> pd.DataFrame:
    """
    Pseudonimiza colunas sensíveis (simulando LGPD) aplicando hashing.
    Em People Analytics, colunas como 'EmployeeNumber' são sensíveis.
    """
    df_anon = df.copy()
    for col in columns_to_hash:
        if col in df_anon.columns:
            # Aplica a função hash_value a todos os valores da coluna
            df_anon[col] = df_anon[col].apply(hash_value)
            print(f"Coluna '{col}' anonimizada com sucesso.")
        else:
            print(f"Aviso: Coluna '{col}' não encontrada no DataFrame.")
            
    return df_anon

# Exemplo de uso
# df_anonimizado = anonimize_dataframe(df_bruto, ['EmployeeNumber', 'EmployeeName', 'SSN'])