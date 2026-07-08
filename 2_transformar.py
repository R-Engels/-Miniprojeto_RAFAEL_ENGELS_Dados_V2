"""
2_transformar.py
----------------
Fase 2: Limpeza, Tipagem e Colunas Calculadas (Raw -> Silver)
"""

import sys
from datetime import datetime
import banco
from config import carregar_env, TAMANHO_BLOCO

def tratar_decimal(valor_str):
    """Converte '1272,97' para 1272.97 float."""
    if not valor_str or str(valor_str).strip() == '':
        return 0.0
    try:
        return float(str(valor_str).replace('.', '').replace(',', '.'))
    except ValueError:
        return 0.0

def tratar_data(data_str):
    """Converte 'DD/MM/AAAA' para 'YYYY-MM-DD'."""
    if not data_str or str(data_str).strip() == '' or str(data_str) == 'Sem informação':
        return None
    try:
        return datetime.strptime(str(data_str).strip(), "%d/%m/%Y").strftime("%Y-%m-%d")
    except ValueError:
        return None

def calcular_duracao_dias(dt_inicio, dt_fim):
    """Calcula a diferenca em dias entre duas datas YYYY-MM-DD."""
    if not dt_inicio or not dt_fim:
        return 0
    try:
        d1 = datetime.strptime(dt_inicio, "%Y-%m-%d")
        d2 = datetime.strptime(dt_fim, "%Y-%m-%d")
        return max((d2 - d1).days, 0)
    except Exception:
        return 0

def transformar_viagem(conexao):
    print("[*] Transformando raw_viagem -> silver_viagem...")
    banco.executar(conexao, "TRUNCATE TABLE silver_viagem;")
    
    # Busca da raw e processa em blocos manuais (fetchall por simplicidade aqui, mas em producao seria cursor(buffered=False))
    cursor = conexao.cursor(dictionary=True)
    cursor.execute("SELECT * FROM raw_viagem;")
    linhas = cursor.fetchall()
    
    dados_silver = []
    ids_inseridos = set() # Evitar duplicidade de PK
    
    for row in linhas:
        id_viagem = row.get("identificador_processo_viagem")
        if not id_viagem or id_viagem in ids_inseridos:
            continue
            
        nome_orgao_superior = row.get("nome_orgao_superior")
        if not nome_orgao_superior or nome_orgao_superior == 'Sem informação':
            nome_orgao_superior = "NAO INFORMADO" # Restricao NOT NULL
            
        diarias = tratar_decimal(row.get("valor_diarias"))
        passagens = tratar_decimal(row.get("valor_passagens"))
        outros = tratar_decimal(row.get("valor_outros_gastos"))
        devolucao = tratar_decimal(row.get("valor_devolucao"))
        valor_total = (diarias + passagens + outros) - devolucao
        
        dt_inicio = tratar_data(row.get("periodo_data_inicio"))
        dt_fim = tratar_data(row.get("periodo_data_fim"))
        duracao = calcular_duracao_dias(dt_inicio, dt_fim)
        
        dados_silver.append((
            id_viagem,
            row.get("numero_proposta_pcdp"),
            row.get("situacao"),
            row.get("viagem_urgente"),
            row.get("codigo_orgao_superior"),
            nome_orgao_superior,
            row.get("nome"),
            row.get("cargo"),
            dt_inicio,
            dt_fim,
            row.get("destinos"),
            row.get("motivo"),
            diarias,
            passagens,
            devolucao,
            outros,
            valor_total,
            duracao
        ))
        ids_inseridos.add(id_viagem)
        
    sql_insert = """
        INSERT INTO silver_viagem (
            id_viagem, num_proposta, situacao, viagem_urgente, 
            cod_orgao_superior, nome_orgao_superior, nome_viajante, cargo, 
            data_inicio, data_fim, destinos, motivo, 
            valor_diarias, valor_passagens, valor_devolucao, valor_outros_gastos, 
            valor_total, duracao_dias
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    banco.inserir_em_lote(conexao, sql_insert, dados_silver)
    print(f"[+] silver_viagem carregada! Total: {len(dados_silver)} linhas.")
    cursor.close()

def transformar_pagamento(conexao):
    print("[*] Transformando raw_pagamento -> silver_pagamento...")
    banco.executar(conexao, "TRUNCATE TABLE silver_pagamento;")
    
    cursor = conexao.cursor(dictionary=True)
    cursor.execute("SELECT * FROM raw_pagamento;")
    linhas = cursor.fetchall()
    
    # Pega os IDs de viagem validos para FK
    cursor.execute("SELECT id_viagem FROM silver_viagem;")
    viagens_validas = {row['id_viagem'] for row in cursor.fetchall()}
    
    dados_silver = []
    
    for row in linhas:
        id_viagem = row.get("identificador_processo_viagem")
        if id_viagem not in viagens_validas:
            continue
            
        tipo_pgto = row.get("tipo_pagamento")
        if not tipo_pgto:
            tipo_pgto = "NAO INFORMADO"
            
        dados_silver.append((
            id_viagem,
            row.get("numero_proposta_pcdp"),
            row.get("nome_orgao_pagador"),
            row.get("nome_unidade_gestora_pagadora"),
            tipo_pgto,
            tratar_decimal(row.get("valor"))
        ))
        
    sql_insert = """
        INSERT INTO silver_pagamento (
            id_viagem, num_proposta, nome_orgao_pagador, nome_ug_pagadora, 
            tipo_pagamento, valor
        ) VALUES (%s, %s, %s, %s, %s, %s)
    """
    banco.inserir_em_lote(conexao, sql_insert, dados_silver)
    print(f"[+] silver_pagamento carregada! Total: {len(dados_silver)} linhas.")
    cursor.close()

def transformar_passagem(conexao):
    print("[*] Transformando raw_passagem -> silver_passagem...")
    banco.executar(conexao, "TRUNCATE TABLE silver_passagem;")
    
    cursor = conexao.cursor(dictionary=True)
    cursor.execute("SELECT * FROM raw_passagem;")
    linhas = cursor.fetchall()
    
    cursor.execute("SELECT id_viagem FROM silver_viagem;")
    viagens_validas = {row['id_viagem'] for row in cursor.fetchall()}
    
    dados_silver = []
    
    for row in linhas:
        id_viagem = row.get("identificador_processo_viagem")
        if id_viagem not in viagens_validas:
            continue
            
        dados_silver.append((
            id_viagem,
            row.get("meio_transporte"),
            row.get("pais_origem_ida"),
            row.get("uf_origem_ida"),
            row.get("cidade_origem_ida"),
            row.get("pais_destino_ida"),
            row.get("uf_destino_ida"),
            row.get("cidade_destino_ida"),
            tratar_decimal(row.get("valor_passagem")),
            tratar_decimal(row.get("taxa_servico")),
            tratar_data(row.get("data_emissao_compra"))
        ))
        
    sql_insert = """
        INSERT INTO silver_passagem (
            id_viagem, meio_transporte, pais_origem_ida, uf_origem_ida, cidade_origem_ida, 
            pais_destino_ida, uf_destino_ida, cidade_destino_ida, 
            valor_passagem, taxa_servico, data_emissao
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    banco.inserir_em_lote(conexao, sql_insert, dados_silver)
    print(f"[+] silver_passagem carregada! Total: {len(dados_silver)} linhas.")
    cursor.close()

def transformar_trecho(conexao):
    print("[*] Transformando raw_trecho -> silver_trecho...")
    banco.executar(conexao, "TRUNCATE TABLE silver_trecho;")
    
    cursor = conexao.cursor(dictionary=True)
    cursor.execute("SELECT * FROM raw_trecho;")
    linhas = cursor.fetchall()
    
    cursor.execute("SELECT id_viagem FROM silver_viagem;")
    viagens_validas = {row['id_viagem'] for row in cursor.fetchall()}
    
    dados_silver = []
    chaves_unicas = set() # (id_viagem, sequencia)
    
    for row in linhas:
        id_viagem = row.get("identificador_processo_viagem")
        if id_viagem not in viagens_validas:
            continue
            
        seq_str = row.get("sequencia_trecho")
        try:
            seq = int(seq_str)
        except (ValueError, TypeError):
            continue
            
        chave = (id_viagem, seq)
        if chave in chaves_unicas:
            continue
        chaves_unicas.add(chave)
            
        dados_silver.append((
            id_viagem,
            seq,
            tratar_data(row.get("origem_data")),
            row.get("origem_uf"),
            row.get("origem_cidade"),
            tratar_data(row.get("destino_data")),
            row.get("destino_uf"),
            row.get("destino_cidade"),
            row.get("meio_transporte"),
            tratar_decimal(row.get("numero_diarias"))
        ))
        
    sql_insert = """
        INSERT INTO silver_trecho (
            id_viagem, sequencia_trecho, origem_data, origem_uf, origem_cidade, 
            destino_data, destino_uf, destino_cidade, meio_transporte, numero_diarias
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    banco.inserir_em_lote(conexao, sql_insert, dados_silver)
    print(f"[+] silver_trecho carregada! Total: {len(dados_silver)} linhas.")
    cursor.close()

if __name__ == "__main__":
    print("=== FASE 2: TRANSFORMACAO (RAW -> SILVER) ===")
    carregar_env()
    
    try:
        conexao = banco.conectar()
        banco.executar(conexao, "SET FOREIGN_KEY_CHECKS = 0;")
    except Exception as e:
        print(f"[-] Falha critica de banco de dados: {e}")
        sys.exit(1)
        
    # A ordem importa por conta das FK (viagem deve ser a primeira)
    transformar_viagem(conexao)
    transformar_pagamento(conexao)
    transformar_passagem(conexao)
    transformar_trecho(conexao)
    
    banco.executar(conexao, "SET FOREIGN_KEY_CHECKS = 1;")
    conexao.close()
    print("=== FASE 2 CONCLUIDA ===")
