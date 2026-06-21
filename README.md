# 🎮 Magic Evoker — Análise de Dados de Audiência

> Projeto de Extensão | Tópicos de Big Data em Python  
> Universidade Estácio de Sá — Campus Recreio | 2026  
> Aluno: **Rafael Renan Marques da Silva**  
> Orientador: Prof. Marcelo Perantoni  
> Cliente: **Davi dos Santos** (desenvolvedor do jogo [Magic Evoker](https://www.magicevoker.com/))

---

## 📋 Sobre o projeto

O Magic Evoker é um jogo de cartas estratégico online, desenvolvido de forma independente por Davi dos Santos. O jogo conta com mais de **272 usuários cadastrados**, presença em **36 países** e dados monitorados via **Google Analytics 4**.

O cliente possuía os dados mas não conseguia transformá-los em informação. Este projeto resolve esse problema: transforma os dados brutos do Google Analytics e da base interna do jogo em **análises claras e visuais**, usando Python, Pandas e Plotly.

---

## 🗂️ Estrutura do repositório

```
magicevoker-data-analysis/
│
├── 📁 dados/                          # Arquivos de dados originais (não versionados)
│   ├── Detalhes_demograficos_Pais.xlsx
│   ├── DATA_MAGIC_EVOKER.xlsx
│   ├── Comportamento_do_usuario.csv
│   └── Users.csv
│
├── 📁 powerbi_csvs/                   # CSVs limpos exportados para o Power BI
│   ├── 01_paises.csv
│   ├── 02_top10_paises.csv
│   ├── 03_serie_diaria_marabr.csv
│   ├── 04_retencao_diaria_maijun.csv
│   ├── 05_canais_aquisicao.csv
│   ├── 06_paginas_visitadas.csv
│   ├── 07_cidades.csv
│   ├── 08_usuarios_internos.csv
│   ├── 09_segmentos_jogadores.csv
│   ├── 10_distribuicao_tiers.csv
│   ├── 11_funil_conversao.csv
│   └── 12_cadastros_por_mes.csv
│
├── 📁 graficos/                       # Gráficos interativos em HTML (Plotly)
│   ├── 00_dashboard_completo.html
│   ├── 01_top10_paises.html
│   ├── 02_engajamento_por_pais.html
│   ├── 03_evolucao_diaria.html
│   ├── 04_retencao_diaria.html
│   ├── 05_funil_conversao.html
│   ├── 06_distribuicao_tiers.html
│   ├── 07_segmentacao_jogadores.html
│   └── 08_cadastros_por_mes.html
│
├── 📁 graficos_png/                   # Gráficos em PNG (alta resolução)
│   ├── dashboard_magic_evoker.png
│   └── ...
│
├── analise_magic_evoker.py            # Script 1 — ETL e análise com Pandas
├── visualizacoes_magic_evoker.py      # Script 2 — Gráficos com Plotly
├── requirements.txt                   # Dependências do projeto
└── README.md
```

---

## 🔧 Ferramentas utilizadas

| Ferramenta | Finalidade |
|---|---|
| **Python 3.12** | Linguagem principal |
| **Pandas** | Limpeza, tratamento e análise dos dados |
| **Plotly** | Geração de gráficos interativos |
| **Kaleido** | Exportação dos gráficos em PNG |
| **Power BI Desktop** | Dashboard final com os CSVs exportados |
| **Discord** | Comunicação com o cliente |
| **GitHub** | Versionamento e entrega do projeto |

---

## 📊 Fontes de dados

| Arquivo | Origem | Conteúdo |
|---|---|---|
| `Detalhes_demograficos_Pais.xlsx` | Google Analytics 4 | Audiência por país — mar/abr 2026 |
| `DATA_MAGIC_EVOKER.xlsx` | Google Analytics 4 | Série temporal diária — 28 dias |
| `Comportamento_do_usuario.csv` | Google Analytics 4 | Comportamento por página e cidade — mai/jun 2026 |
| `Users.csv` | Base interna do jogo | 272 usuários com 84 atributos cada |

---

## 🚀 Como executar

### 1. Clone o repositório
```bash
git clone https://github.com/rafaelmarquesRM/magicevoker-data-analysis.git
cd magicevoker-data-analysis
```

### 2. Instale as dependências
```bash
pip install -r requirements.txt
```

### 3. Coloque os arquivos de dados na pasta `dados/`

### 4. Execute o script de análise
```bash
python analise_magic_evoker.py
```
Isso vai gerar a pasta `powerbi_csvs/` com os 12 CSVs limpos.

### 5. Execute o script de visualizações
```bash
python visualizacoes_magic_evoker.py
```
Isso vai gerar as pastas `graficos/` (HTML interativo) e `graficos_png/` (PNG).

---

## 🧹 O que o script de análise faz (Pandas)

### Problemas encontrados nos dados brutos

Os arquivos do Google Analytics 4 apresentaram 3 tipos de problemas:

1. **Cabeçalhos comentados** — linhas iniciadas com `#` que precisam ser ignoradas
2. **Encoding incorreto** — strings com acentos exportadas em latin-1 mas lidas como UTF-8
3. **Formatação numérica corrompida** — coluna de tempo com pontos como separadores de milhar no padrão brasileiro

### Fluxo do script

```
[Leitura dos 4 arquivos]
        ↓
[Limpeza com Pandas]
  - Remover linhas de comentário (#)
  - Corrigir encoding latin-1 → UTF-8
  - Converter colunas numéricas
  - Tratar valores ausentes
        ↓
[Criação de colunas derivadas]
  - usuarios_recorrentes = ativos - novos
  - taxa_engajamento_pct = taxa * 100
  - tempo_engaj_min = tempo_s / 60
  - segmento = classificação por XP (Inativo/Casual/Intermediário/Avançado/Hardcore)
  - total_vitorias = soma das vitórias por categoria
        ↓
[Análises exploratórias]
  - Top 10 países
  - Funil de conversão (5 etapas)
  - Distribuição por tier
  - Retenção e streak
        ↓
[Exportação de 12 CSVs para o Power BI]
```

### Trecho principal — leitura e limpeza

```python
import pandas as pd

# Corrigir encoding dos arquivos Excel do GA4
def fix_str(s):
    try:
        return str(s).encode("latin-1").decode("utf-8")
    except Exception:
        return str(s)

# Ler o arquivo e localizar o cabeçalho real
raw = pd.read_excel("Detalhes_demograficos_Pais.xlsx", header=None, engine="openpyxl")

# Localizar a linha que contém o header (ignorando comentários do GA4)
for i, row in raw.iterrows():
    if "País" in [fix_str(v) for v in row.values]:
        header_row = i
        break

# Extrair os dados a partir do header
df = raw.iloc[header_row:].copy()
df.columns = [fix_str(v) for v in raw.iloc[header_row].values]
df = df.iloc[1:].reset_index(drop=True)

# Converter colunas numéricas e criar derivadas
df["usuarios_recorrentes"] = (df["usuarios_ativos"] - df["novos_usuarios"]).clip(lower=0)
df["taxa_engajamento_pct"] = (df["taxa_engajamento"] * 100).round(1)
```

---

## 📈 O que o script de visualizações faz (Plotly)

### Gráficos gerados

| Arquivo | Tipo | O que mostra |
|---|---|---|
| `00_dashboard_completo` | Dashboard 2×3 | Visão geral de todos os gráficos |
| `01_top10_paises` | Barras horizontais | Top 10 países por usuários ativos |
| `02_engajamento_por_pais` | Barras horizontais | Taxa de engajamento % por país |
| `03_evolucao_diaria` | Linha tripla | Ativos vs Novos vs Recorrentes (mar–abr) |
| `04_retencao_diaria` | Barras empilhadas | Novos vs Recorrentes (mai–jun) |
| `05_funil_conversao` | Funil | Visitantes → Cadastros → Tutorial → Liga → Supporters |
| `06_distribuicao_tiers` | Donut | Distribuição por tier de progressão |
| `07_segmentacao_jogadores` | Barras | Segmentação por XP (Casual → Hardcore) |
| `08_cadastros_por_mes` | Barras + linha | Crescimento mensal de novos cadastros |

### Trecho principal — leitura dos CSVs e geração do gráfico

```python
import pandas as pd
import plotly.graph_objects as go

# Pandas lê o CSV tratado
df_top10 = pd.read_csv("powerbi_csvs/02_top10_paises.csv")
df_top10 = df_top10.sort_values("usuarios_ativos", ascending=True)

# Plotly gera o gráfico interativo
fig = go.Figure(go.Bar(
    x=df_top10["usuarios_ativos"],
    y=df_top10["pais"],
    orientation="h",
    marker_color=["#06B6D4" if p == "Brazil" else "#2563EB" for p in df_top10["pais"]],
    text=df_top10["usuarios_ativos"],
    textposition="outside",
))

fig.update_layout(
    title="🌍 Top 10 Países por Usuários Ativos",
    paper_bgcolor="#0F172A",
    plot_bgcolor="#1E293B",
    font=dict(color="#F1F5F9", family="Arial"),
    height=450,
)

# Salvar como HTML interativo e PNG
fig.write_html("graficos/01_top10_paises.html")
fig.write_image("graficos_png/01_top10_paises.png", scale=2)
```

---

## 🔑 Principais números encontrados

| Métrica | Valor |
|---|---|
| Usuários ativos (GA4) | 456 |
| Países na base | 36 |
| Usuários cadastrados (base interna) | 272 |
| Taxa de conversão visitante → cadastro | 59,6% |
| Taxa de engajamento — Brasil | 84,1% |
| Jogadores que completaram o tutorial | 187 (68,8%) |
| Jogadores na liga PvP | 67 (24,6%) |
| Supporters pagantes | 6 (2,2%) |
| Pico de usuários ativos (dia 21) | 51 usuários |
| Pico de cadastros (mai/2026) | 123 novos usuários |

---

## 🔗 Links

- 🎮 **Jogo:** [magicevoker.com](https://www.magicevoker.com/)
- 📁 **Repositório:** [github.com/rafaelmarquesRM/magicevoker-data-analysis](https://github.com/rafaelmarquesRM/magicevoker-data-analysis)

---

*Projeto desenvolvido como atividade de extensão da disciplina Tópicos de Big Data em Python — Estácio de Sá, 2026.*
