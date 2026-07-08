"""
1_extrair.py
------------
Fase 1: Download e Extracao para a Camada Raw
"""

import os
import zipfile
import pandas as pd
import gdown
import sys
from io import TextIOWrapper

from config import PASTA_DADOS, DRIVE_FILE_ID, TAMANHO_BLOCO, ARQUIVOS, CSV_SEPARADOR, CSV_ENCODING, carregar_env
import banco

def baixar_dados():
    """Baixa o .zip do Google Drive se ele nao existir localmente."""
    PASTA_DADOS.mkdir(parents=True, exist_ok=True)
    caminho_zip = PASTA_DADOS / "viagens_2025_6meses.zip"
    
    if caminho_zip.exists():
        print(f"[!] Arquivo {caminho_zip.name} ja existe. Pulando download.")
        return caminho_zip

    print(f"[*] Baixando arquivo do Google Drive...")
    url = f"https://drive.google.com/uc?id={DRIVE_FILE_ID}"
    try:
        gdown.download(url, str(caminho_zip), quiet=False)
        print("[+] Download concluido com sucesso!")
    except Exception as e:
        print(f"[-] Erro ao baixar arquivo: {e}")
        sys.exit(1)
        
    return caminho_zip

def truncate_raw(conexao, tabela_raw):
    """Limpa a tabela raw antes de inserir (idempotencia)."""
    print(f"[*] Limpando tabela {tabela_raw} (TRUNCATE)...")
    banco.executar(conexao, f"TRUNCATE TABLE {tabela_raw};")

def extrair_e_carregar(conexao, caminho_zip):
    """Le os CSVs dentro do ZIP em blocos e os insere nas tabelas Raw."""
    try:
        z = zipfile.ZipFile(caminho_zip)
    except Exception as e:
        print(f"[-] Erro ao abrir o ZIP: {e}")
        sys.exit(1)

    for chave, info in ARQUIVOS.items():
        csv_nome = info["csv"]
        tabela_raw = info["tabela_raw"]
        
        if csv_nome not in z.namelist():
            print(f"[-] Arquivo {csv_nome} nao encontrado no zip. Pulando...")
            continue
            
        # Garante idempotencia
        truncate_raw(conexao, tabela_raw)
        
        print(f"[*] Lendo {csv_nome} e carregando em {tabela_raw}...")
        
        try:
            with z.open(csv_nome) as f:
                # O pandas precisa de um text stream quando o encoding e especificado
                f_text = TextIOWrapper(f, encoding=CSV_ENCODING)
                
                # Le em blocos para evitar estourar a memoria
                leitor = pd.read_csv(
                    f_text,
                    sep=CSV_SEPARADOR,
                    chunksize=TAMANHO_BLOCO,
                    dtype=str,  # Le tudo como string para a camada RAW
                    keep_default_na=False # Previne transformar campo vazio em NaN float
                )
                
                total_linhas = 0
                for bloco in leitor:
                    # Cria a instrucao INSERT dinamicamente baseada no numero de colunas
                    num_colunas = len(bloco.columns)
                    placeholders = ", ".join(["%s"] * num_colunas)
                    sql_insert = f"INSERT INTO {tabela_raw} VALUES ({placeholders})"
                    
                    # Converte o DataFrame para uma lista de tuplas
                    # Trata strings vazias ou NaN explicitly
                    linhas = [tuple(None if pd.isna(x) else x for x in row) for row in bloco.values]
                    
                    banco.inserir_em_lote(conexao, sql_insert, linhas)
                    total_linhas += len(linhas)
                    print(f"    - Inseridas {total_linhas} linhas ate agora...")
                    
            print(f"[+] Finalizado {csv_nome}. Total: {total_linhas} linhas.\n")
            
        except Exception as e:
            print(f"[-] Erro ao processar {csv_nome}: {e}")

if __name__ == "__main__":
    print("=== FASE 1: EXTRACAO E CAMADA RAW ===")
    carregar_env()
    
    # 1. Download do .zip
    caminho_zip = baixar_dados()
    
    # 2. Conexao ao banco
    try:
        conexao = banco.conectar()
    except Exception as e:
        print(f"[-] Falha critica de banco de dados: {e}")
        sys.exit(1)
        
    # 3. Processamento
    extrair_e_carregar(conexao, caminho_zip)
    
    conexao.close()
    print("=== FASE 1 CONCLUIDA ===")
