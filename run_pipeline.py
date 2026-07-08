"""
run_pipeline.py
---------------
Script Orquestrador para acionar todas as etapas do Pipeline de Dados.
"""

import subprocess
import sys
import time
import os

PASTA_RAIZ = os.path.dirname(os.path.abspath(__file__))

def rodar_script(nome_script):
    """Executa um script python usando subprocess garantindo o diretorio correto."""
    print(f"\n{'='*50}")
    print(f"🚀 INICIANDO: {nome_script}")
    print(f"{'='*50}")
    
    inicio = time.time()
    caminho_script = os.path.join(PASTA_RAIZ, nome_script)
    try:
        # Usa o mesmo executavel python que chamou este orquestrador
        # cwd=PASTA_RAIZ garante que o script sera executado dentro da pasta do projeto
        resultado = subprocess.run(
            [sys.executable, caminho_script],
            check=True,
            text=True,
            cwd=PASTA_RAIZ
        )
        duracao = time.time() - inicio
        print(f"\n✅ SUCESSO: {nome_script} concluído em {duracao:.2f} segundos.")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ ERRO CRÍTICO: Falha na execução de {nome_script}.")
        sys.exit(1)

if __name__ == "__main__":
    print("🌟 INICIANDO ORQUESTRAÇÃO DO PIPELINE DE DADOS 🌟")
    print("OBS: Certifique-se de que o banco de dados e as tabelas já foram criados pelo '0_criar_banco.sql'.\n")
    
    # 1. Extração para Camada Raw
    rodar_script("1_extrair.py")
    
    # 2. Limpeza e Transformação para Camada Silver
    rodar_script("2_transformar.py")
    
    print(f"\n{'='*50}")
    print("🎉 PIPELINE EXECUTADO COM SUCESSO! 🎉")
    print("Abra o '3_analise.ipynb' no Jupyter para executar a camada Gold e gerar os gráficos.")
    print(f"{'='*50}")
