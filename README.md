# Análise de Viagens a Serviço (Governo Federal)
**Autor:** Rafael Engels  
**Projeto Avaliativo** - Módulo 1 (Análise de Dados com Python)

---

## 📌 1. Sobre o Projeto
Este projeto implementa um pipeline de dados ponta a ponta que extrai, limpa, transforma e analisa dados de Viagens a Serviço do Portal da Transparência do Governo Federal. O projeto aborda a construção de um pipeline ETL seguindo a **Arquitetura Medallion** utilizando Python e MySQL.

### O problema que resolve:
O Portal da Transparência fornece dados valiosos sobre gastos públicos, porém, os dados são brutos, frequentemente inconsistentes e fragmentados em múltiplos arquivos CSV pesados. Este projeto cria um fluxo de dados resiliente e idempotente que estrutura a informação em camadas prontas para geração de insights e tomada de decisões gerenciais, garantindo a governança, integridade e clareza das informações.

---

## ⚙️ 2. Arquitetura Medallion e Tecnologias
O fluxo de dados foi construído baseando-se em três camadas incrementais de confiabilidade de dados:

1. **Camada Raw**: Ingestão do dado "como ele é" vindo dos CSVs. Tabelas no MySQL com 100% de tipos textuais (VARCHAR). Sem perdas.
2. **Camada Silver**: Dados purificados, padronizados, com integridade referencial validada (PK, FK), tipagem forte (DATE e DECIMAL) e regras de negócios aplicadas via Constraints. Além disso, foram incluídas colunas calculadas de métricas centrais (`valor_total` e `duracao_dias`).
3. **Camada Gold**: Representa os modelos prontos para consumo por áreas de negócio. Agrega os dados em formato de `View` no MySQL e explora resultados analíticos em um *Jupyter Notebook*.

### Tecnologias Utilizadas
- **Linguagem Principal:** Python 3 (pandas, gdown)
- **Banco de Dados:** MySQL (mysql-connector-python)
- **Análise Visual:** Jupyter Notebook, Seaborn, Matplotlib
- **Versionamento de Código:** Git e GitHub

---

## 🚀 3. Como Executar

### Pré-requisitos
- Python instalado na sua máquina
- MySQL (ou servidor equivalente como MariaDB) ativo localmente na porta 3306

### Passo a Passo
1. **Clone o repositório:**
```bash
git clone https://github.com/R-Engels/-Miniprojeto_RAFAEL_ENGELS_Dados_V2.git
cd -Miniprojeto_RAFAEL_ENGELS_Dados_V2
```

2. **Configure o banco de dados:**
- Copie o arquivo `*.env.example*` para `*.env*` (este arquivo é ignorado pelo `.gitignore`).
- Edite o `*.env*` preenchendo sua senha de acesso ao MySQL no campo `MYSQL_PASSWORD` e o database desejado (`transparencia` por padrão).

3. **Instale as dependências do Python:**
```bash
pip install -r requirements.txt
```

4. **Execute as fases na seguinte ordem:**

* **Fase 0 (Preparação do Banco):** Abra o seu MySQL (Workbench ou linha de comando) e execute o script `0_criar_banco.sql`. Isso vai criar o banco e as 8 tabelas necessárias (4 para RAW, 4 para SILVER) de forma robusta e com constraints de qualidade.
* **Fase 1 (Download e Extrato para Camada RAW):** Execute `python 1_extrair.py`. Este arquivo irá buscar remotamente os arquivos no formato `.zip`, extrair as bases e injetar cerca de centenas de milhares de linhas no banco, com blocos menores para poupar memória RAM (chunking).
* **Fase 2 (Limpeza e tipagem para Camada SILVER):** Execute `python 2_transformar.py`. Este passo cruza chaves estrangeiras, remove valores ilegais, transforma strings para `DECIMAL` ou `DATE` e computa o `valor_total`.
* **Fase 3 (Análise GOLD):** Abra o arquivo `3_analise.ipynb` no Jupyter Notebook (`jupyter notebook 3_analise.ipynb`) e execute suas células. 

---

## 📊 4. Conclusões e Insights
A exploração da camada Gold levanta respostas gerenciais importantes para monitoramento e auditoria:
- **Órgãos que mais gastam:** Com os relatórios consolidados, pudemos visualizar facilmente qual Ministério está puxando o maior gasto público e validar contra orçamentos esperados.
- **Eficiência de Processamento:** Notou-se que a conversão estrutural realizada na camada Silver removeu perdas gigantescas de tempo que seriam gastas formatando planilhas Excel manualmente para relatórios.
- **Anomalias de Diárias:** Aplicando constraints na camada Silver, barramos o recebimento de taxas negativas, purificando nossa visão macro.

---

## 🔮 5. Possíveis Melhorias
Para levar este projeto ao status de "Production-Ready" para Big Data, recomendações futuras seriam:
- Implementar **Apache Airflow** (ou outro orquestrador) para agendamento diário desta ingestão.
- Substituir a extração Pandas local por ferramentas de processamento distribuído (ex. **PySpark**) se a base saltar de centenas de MBs para Gigabytes.
- Construção de **Dashboards no Power BI / Metabase** conectados na View final, invés de apenas focar as explorações num Jupyter Notebook, democratizando acesso para equipes não técnicas.
