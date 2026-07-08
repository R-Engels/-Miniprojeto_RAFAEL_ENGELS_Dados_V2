# Análise de Viagens a Serviço (Governo Federal)
**Autor:** Rafael Engels
**Projeto Avaliativo** — Módulo 1 · Análise de Dados com Python [T2]

---

## 📌 1. Sobre o Projeto

Este projeto implementa um **pipeline de dados ETL ponta a ponta** que extrai, limpa, transforma e analisa dados públicos de **Viagens a Serviço do Portal da Transparência do Governo Federal**, cobrindo os 6 primeiros meses de 2025.

### O problema que resolve
O Portal da Transparência disponibiliza dados valiosos sobre gastos públicos em viagens, porém eles chegam **brutos, desorganizados e fragmentados** em múltiplos CSVs pesados (encoding Latin-1, casas decimais com vírgula, datas em formato DD/MM/AAAA). Este projeto cria um fluxo de dados **resiliente, idempotente e auditável** que transforma essa massa de dados em informação confiável para tomada de decisão gerencial.

---

## ⚙️ 2. Arquitetura Medallion e Tecnologias

O pipeline segue a **Arquitetura Medallion** com 3 camadas incrementais de confiabilidade:

| Camada | Descrição | Tabelas |
|--------|-----------|---------|
| **Raw** | Cópia fiel dos CSVs — 100% VARCHAR, sem constraints, sem perda | `raw_viagem`, `raw_pagamento`, `raw_passagem`, `raw_trecho` |
| **Silver** | Dados limpos e tipados (DECIMAL, DATE), com PK, FK e constraints de qualidade | `silver_viagem`, `silver_pagamento`, `silver_passagem`, `silver_trecho` |
| **Gold** | Métricas de negócio, agregações e gráficos para tomada de decisão | `gold_resumo_orgao`, `vw_gold_resumo_orgao` (View) |

### Tecnologias Utilizadas
- **Python 3** — pandas, gdown, mysql-connector-python
- **MySQL** — modelagem relacional com PK, FK e constraints (NOT NULL, CHECK, UNIQUE)
- **Jupyter Notebook** — Seaborn e Matplotlib para visualizações
- **Git & GitHub** — versionamento com branches por funcionalidade e commits padronizados (Conventional Commits)

---

## 🚀 3. Como Executar

### Pré-requisitos
- Python 3.x instalado
- MySQL ativo localmente na porta 3306

### Passo a Passo

**1. Clone o repositório:**
```bash
git clone https://github.com/R-Engels/-Miniprojeto_RAFAEL_ENGELS_Dados_V2.git
cd -Miniprojeto_RAFAEL_ENGELS_Dados_V2
```

**2. Configure as credenciais:**
```bash
cp .env.example .env
# Edite o .env com sua senha do MySQL
```

**3. Instale as dependências:**
```bash
pip install -r requirements.txt
```

**4. Execute as fases em ordem:**

| Fase | Arquivo | Como executar | O que faz |
|------|---------|---------------|-----------|
| 0 | `0_criar_banco.sql` | MySQL Workbench / linha de comando | Cria o banco e as 8 tabelas (4 Raw + 4 Silver) com PK, FK e constraints |
| 1 | `1_extrair.py` | `python 1_extrair.py` | Baixa o `.zip` do Google Drive, lê os 4 CSVs em blocos e carrega nas tabelas Raw (idempotente via TRUNCATE) |
| 2 | `2_transformar.py` | `python 2_transformar.py` | Converte tipos (texto → DECIMAL e DATE), calcula `valor_total` e `duracao_dias`, respeita integridade referencial |
| 3 | `3_analise.ipynb` | `jupyter notebook 3_analise.ipynb` | Responde 7 perguntas de negócio com SQL + gráficos e cria a camada Gold agregada |

> **Obs.:** A pasta `data/` é criada automaticamente pelo `1_extrair.py` — não é necessário criá-la manualmente.

---

## 📊 4. Perguntas de Negócio e Insights Reais

As análises abaixo foram extraídas diretamente da base de **341.860 viagens** registradas no 1º semestre de 2025, com gasto total de **R$ 1.188.144.731,13**.

### 1 — Os 5 órgãos com maior custo total?

| Órgão | Custo Total |
|-------|------------|
| Ministério da Justiça e Segurança Pública | R$ 486.933.121,65 |
| Ministério da Defesa | R$ 156.070.304,49 |
| Ministério da Educação | R$ 111.291.349,34 |
| Ministério do Meio Ambiente e Mudança do Clima | R$ 49.697.710,16 |
| Ministério da Previdência Social | R$ 40.417.309,06 |

> 💡 **Insight:** Apenas o Ministério da Justiça e Segurança Pública concentrou **41%** de todo o gasto federal com viagens no período — fortemente impulsionado pelas operações da Polícia Federal.

### 2 — Os 3 destinos com maior custo médio por viagem?

| Destino | Custo Médio |
|---------|------------|
| Tejupá / São Paulo | R$ 115.175,00 |
| Chavantes / São Paulo | R$ 114.557,01 |
| Teolândia / Bahia | R$ 109.322,50 |

> 💡 **Insight:** Cidades do interior de SP e BA apresentam custo médio elevado, sugerindo viagens longas ou de grande porte operacional.

### 3 — A viagem de maior duração e seu custo total?

- **Destino:** Mogi Mirim / SP
- **Duração:** 383 dias
- **Custo:** R$ 0,00 (viagem registrada sem custo financeiro — possível cessão ou custeio por outro órgão)

### 4 — Qual o tipo de pagamento com maior valor médio?

| Tipo | Valor Médio |
|------|------------|
| Diárias | R$ 2.078,28 |
| Passagem | R$ 1.878,34 |
| Serviço correlato: seguro | R$ 447,51 |

### 5 — Qual o meio de transporte mais usado nos trechos?

| Meio de Transporte | Trechos |
|--------------------|---------|
| Veículo Oficial | 386.424 |
| Aéreo | 232.666 |
| Rodoviário | 64.970 |

> 💡 **Insight:** O veículo oficial domina os deslocamentos, representando mais da metade de todos os trechos registrados.

### 6 — Qual UF de destino aparece em mais trechos?

| UF | Trechos |
|----|---------|
| São Paulo | 82.722 |
| Distrito Federal | 79.962 |
| Minas Gerais | 50.965 |
| Rio de Janeiro | 44.197 |
| Paraná | 42.603 |

> 💡 **Insight:** SP e DF concentram o maior fluxo de servidores em deslocamento, refletindo a densidade econômica e administrativa dessas localidades.

### 7 — Qual órgão pagou mais no total?

| Órgão Pagador | Total Pago |
|---------------|-----------|
| Fundo Nacional de Segurança Pública | R$ 278.481.047,89 |
| Sigiloso | R$ 200.484.801,68 |
| Comando da Aeronáutica | R$ 81.769.144,77 |

> 💡 **Insight:** A segunda posição "Sigiloso" evidencia que uma parcela significativa dos gastos é de natureza confidencial, possivelmente ligada a operações de inteligência ou defesa nacional.

---

## 🔮 5. Possíveis Melhorias

- **Orquestração:** Implementar **Apache Airflow** para agendamento diário da ingestão automatizada.
- **Escalabilidade:** Substituir o processamento Pandas por **PySpark** para bases acima de dezenas de GBs.
- **Visualização:** Construir **dashboards no Power BI ou Metabase** conectados diretamente à View `vw_gold_resumo_orgao`, democratizando o acesso para equipes não-técnicas.
- **Qualidade de Dados:** Adicionar camada de **Data Quality** com Great Expectations para validação automática entre fases.
