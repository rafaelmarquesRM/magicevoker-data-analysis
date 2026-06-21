# =============================================================================
# PROJETO DE EXTENSÃO - TÓPICOS DE BIG DATA EM PYTHON
# Universidade Estácio de Sá | Aluno: Rafael Renan Marques da Silva
# Orientador: Prof. Marcelo Perantoni
#
# ANÁLISE DE DADOS DE AUDIÊNCIA DO JOGO MAGIC EVOKER
# Cliente: Davi dos Santos
# Fontes: Google Analytics 4 + Base interna do jogo
# =============================================================================

import pandas as pd
import os
import io

# ─── CONFIGURAÇÃO DE CAMINHOS ────────────────────────────────────────────────
CAMINHO_DEMOGRAFICO   = "Detalhes_demográficos_País.xlsx"
CAMINHO_DATA_EVOKER   = "DATA_MAGIC_EVOKER.xlsx"
CAMINHO_COMPORTAMENTO = "Comportamento_do_usuário.csv"
CAMINHO_USERS         = "Users.csv"

PASTA_SAIDA = "powerbi_csvs"
os.makedirs(PASTA_SAIDA, exist_ok=True)

# Função auxiliar para corrigir encoding latin-1/utf-8 dos arquivos Excel do GA4
def fix_str(s):
    try:
        return str(s).encode("latin-1").decode("utf-8")
    except Exception:
        return str(s)

print("=" * 65)
print("  ANÁLISE DE DADOS - MAGIC EVOKER")
print("  Tópicos de Big Data em Python | Estácio de Sá")
print("=" * 65)


# =============================================================================
# BLOCO 1 — DADOS DEMOGRÁFICOS POR PAÍS (Google Analytics)
# Arquivo: Detalhes_demográficos_País.xlsx
# =============================================================================
print("\n[1/4] Carregando dados demográficos por país...")

raw_demo = pd.read_excel(CAMINHO_DEMOGRAFICO, header=None, engine="openpyxl")

# Localizar linha de cabeçalho real (corrigindo encoding)
header_row = None
for i, row in raw_demo.iterrows():
    valores = [fix_str(v) for v in row.values]
    if "País" in valores or "Country" in valores:
        header_row = i
        break

# Extrair e renomear colunas com encoding corrigido
df_paises = raw_demo.iloc[header_row:].copy()
df_paises.columns = [fix_str(v) for v in raw_demo.iloc[header_row].values]
df_paises = df_paises.iloc[1:].reset_index(drop=True)

# Corrigir encoding em todas as células de texto
for col in df_paises.select_dtypes(include="object").columns:
    df_paises[col] = df_paises[col].apply(lambda x: fix_str(x) if pd.notna(x) else x)

# Renomear colunas para nomes curtos sem acentos
df_paises = df_paises.rename(columns={
    "País":                                              "pais",
    "Usuários ativos":                                   "usuarios_ativos",
    "Novos usuários":                                    "novos_usuarios",
    "Sessões engajadas":                                 "sessoes_engajadas",
    "Taxa de engajamento":                               "taxa_engajamento",
    "Sessões engajadas por usuário ativo":               "sessoes_por_usuario",
    "Tempo médio de engajamento por usuário ativo":      "tempo_medio_engaj_s",
    "Contagem de eventos":                               "contagem_eventos",
    "Receita total":                                     "receita_total",
})

# Remover linhas inválidas
df_paises = df_paises[df_paises["pais"].notna()]
df_paises = df_paises[~df_paises["pais"].astype(str).str.startswith("#")]
df_paises = df_paises[~df_paises["pais"].astype(str).str.startswith("Pa")]

# Converter colunas numéricas
for col in ["usuarios_ativos", "novos_usuarios", "sessoes_engajadas",
            "taxa_engajamento", "sessoes_por_usuario",
            "tempo_medio_engaj_s", "contagem_eventos"]:
    if col in df_paises.columns:
        df_paises[col] = pd.to_numeric(df_paises[col], errors="coerce")

df_paises = df_paises.dropna(subset=["usuarios_ativos"]).reset_index(drop=True)

# Colunas derivadas
df_paises["usuarios_recorrentes"]   = (df_paises["usuarios_ativos"] - df_paises["novos_usuarios"]).clip(lower=0)
df_paises["taxa_engajamento_pct"]   = (df_paises["taxa_engajamento"] * 100).round(1)
df_paises["tempo_medio_engaj_min"]  = (df_paises["tempo_medio_engaj_s"] / 60).round(2)

print(f"    ✓ {len(df_paises)} países carregados")
print(f"    ✓ Total usuários ativos: {df_paises['usuarios_ativos'].sum():.0f}")

df_top10 = df_paises.sort_values("usuarios_ativos", ascending=False).head(10).reset_index(drop=True)
print("\n    TOP 10 PAÍSES POR USUÁRIOS ATIVOS:")
print(df_top10[["pais", "usuarios_ativos", "taxa_engajamento_pct", "tempo_medio_engaj_min"]].to_string(index=False))


# =============================================================================
# BLOCO 2 — SÉRIES TEMPORAIS DIÁRIAS (Google Analytics)
# Arquivo: DATA_MAGIC_EVOKER.xlsx
# =============================================================================
print("\n[2/4] Carregando séries temporais diárias...")

raw_evoker = pd.read_excel(CAMINHO_DATA_EVOKER, header=None, engine="openpyxl")

def extrair_bloco(df_raw, linha_header, n_linhas=30):
    bloco = df_raw.iloc[linha_header:linha_header + n_linhas, :2].copy()
    bloco.columns = ["dia", "valor"]
    bloco = bloco.iloc[1:]
    bloco["dia"]   = pd.to_numeric(bloco["dia"],   errors="coerce")
    bloco["valor"] = pd.to_numeric(bloco["valor"], errors="coerce")
    return bloco.dropna(subset=["dia", "valor"]).reset_index(drop=True)

usuarios_ativos = extrair_bloco(raw_evoker,  8).rename(columns={"valor": "usuarios_ativos"})
novos_usuarios  = extrair_bloco(raw_evoker, 40).rename(columns={"valor": "novos_usuarios"})
receita_total   = extrair_bloco(raw_evoker,104).rename(columns={"valor": "receita_total"})

# Tempo de engajamento — normalizar formatação especial
bloco_tempo = raw_evoker.iloc[72:102, :2].copy()
bloco_tempo.columns = ["dia", "tempo_s"]
bloco_tempo = bloco_tempo.iloc[1:]
bloco_tempo["dia"] = pd.to_numeric(bloco_tempo["dia"], errors="coerce")
bloco_tempo["tempo_s"] = (bloco_tempo["tempo_s"].astype(str)
                          .str.replace(".", "", regex=False)
                          .str.replace(",", ".", regex=False))
bloco_tempo["tempo_s"] = pd.to_numeric(bloco_tempo["tempo_s"], errors="coerce")
bloco_tempo = bloco_tempo.dropna().reset_index(drop=True)
# Corrigir valores com excesso de casas (artefato de formatação)
bloco_tempo.loc[bloco_tempo["tempo_s"] > 100_000, "tempo_s"] /= 1_000_000

df_diario = (usuarios_ativos
    .merge(novos_usuarios, on="dia", how="outer")
    .merge(bloco_tempo.rename(columns={"tempo_s": "tempo_engaj_s"}), on="dia", how="outer")
    .merge(receita_total, on="dia", how="outer")
    .sort_values("dia").reset_index(drop=True))

df_diario["usuarios_recorrentes"] = (df_diario["usuarios_ativos"] - df_diario["novos_usuarios"]).clip(lower=0)
df_diario["tempo_engaj_min"]      = (df_diario["tempo_engaj_s"] / 60).round(2)
df_diario["taxa_novos_pct"] = (df_diario["novos_usuarios"] / df_diario["usuarios_ativos"].replace(0, float("nan")) * 100).round(1)

print(f"    ✓ {len(df_diario)} dias de série temporal")
print(f"    ✓ Pico: dia {df_diario.loc[df_diario['usuarios_ativos'].idxmax(), 'dia']:.0f} ({df_diario['usuarios_ativos'].max():.0f} usuários)")
print(f"    ✓ Total novos usuários no período: {df_diario['novos_usuarios'].sum():.0f}")


# =============================================================================
# BLOCO 3 — COMPORTAMENTO DO USUÁRIO (mai-jun/2026)
# Arquivo: Comportamento_do_usuário.csv
# =============================================================================
print("\n[3/4] Carregando dados de comportamento (mai-jun/2026)...")

with open(CAMINHO_COMPORTAMENTO, "r", encoding="utf-8") as f:
    conteudo = f.read()

def ler_bloco_csv(texto, marcador):
    linhas = texto.split("\n")
    inicio = None
    for i, linha in enumerate(linhas):
        if marcador in linha and not linha.startswith("#"):
            inicio = i
            break
        if marcador in linha:
            # Próxima linha não-comentário é o header
            for j in range(i + 1, len(linhas)):
                if not linhas[j].startswith("#") and linhas[j].strip():
                    inicio = j
                    break
            break
    if inicio is None:
        return pd.DataFrame()
    bloco = []
    for linha in linhas[inicio:]:
        if linha.startswith("#") or linha.strip() == "":
            if bloco:
                break
            continue
        bloco.append(linha)
    if not bloco:
        return pd.DataFrame()
    try:
        return pd.read_csv(io.StringIO("\n".join(bloco)))
    except Exception:
        return pd.DataFrame()

df_paginas       = ler_bloco_csv(conteudo, "Título da página e classe da tela")
df_origem        = ler_bloco_csv(conteudo, "Primeira origem / mídia do usuário")
df_sessoes_orig  = ler_bloco_csv(conteudo, "Origem / mídia da sessão")
df_cidades       = ler_bloco_csv(conteudo, "Cidade,Usuários ativos")

# Retenção por dia (returning vs new)
df_retorno = ler_bloco_csv(conteudo, "Nº dia,returning,new")
if df_retorno.empty:
    # Tentar pelo conteúdo bruto
    idx = conteudo.find("Nº dia,returning,new")
    if idx == -1:
        idx = conteudo.find("dia,returning,new")
    if idx != -1:
        trecho = conteudo[idx:]
        linhas = trecho.split("\n")
        bloco = [linhas[0]]
        for l in linhas[1:]:
            if l.startswith("#") or l.strip() == "":
                break
            bloco.append(l)
        try:
            df_retorno = pd.read_csv(io.StringIO("\n".join(bloco)))
        except Exception:
            df_retorno = pd.DataFrame()

if not df_retorno.empty:
    df_retorno.columns = ["dia", "recorrentes", "novos"]
    for c in ["dia", "recorrentes", "novos"]:
        df_retorno[c] = pd.to_numeric(df_retorno[c], errors="coerce")
    df_retorno = df_retorno.dropna().reset_index(drop=True)
    df_retorno["total"]      = df_retorno["recorrentes"] + df_retorno["novos"]
    df_retorno["pct_novos"]  = (df_retorno["novos"] / df_retorno["total"] * 100).round(1)

if not df_cidades.empty:
    df_cidades.columns = ["cidade", "usuarios_ativos"]
    df_cidades["usuarios_ativos"] = pd.to_numeric(df_cidades["usuarios_ativos"], errors="coerce")
    df_cidades = df_cidades.dropna().sort_values("usuarios_ativos", ascending=False).reset_index(drop=True)

print(f"    ✓ {len(df_paginas)} páginas analisadas")
print(f"    ✓ {len(df_cidades)} cidades identificadas")
print(f"    ✓ {len(df_retorno)} dias de dados de retenção")


# =============================================================================
# BLOCO 4 — BASE INTERNA DE USUÁRIOS DO JOGO
# Arquivo: Users.csv
# =============================================================================
print("\n[4/4] Carregando base interna de usuários...")

df_users = pd.read_csv(CAMINHO_USERS, encoding="utf-8", on_bad_lines="skip")

for col_data in ["CreatedAt", "UpdatedAt", "LastSeenAt", "LastLoginXpAt"]:
    if col_data in df_users.columns:
        df_users[col_data] = pd.to_datetime(df_users[col_data], errors="coerce", utc=True)

colunas_analise = [
    "Username", "Xp", "Level", "TierName", "CreatedAt", "LastSeenAt",
    "CurrentStreak", "LongestStreak", "Ouros", "Trophies", "DeckPower",
    "TutorialComplete", "PvpEnabled", "IsSupporter", "IsBanned",
    "InLeague", "LeaguePoints", "LeagueTier",
    "BronzeWins", "PrataWins", "OuroWins", "DiamanteWins",
    "EpicTokens", "LegendaryTokens", "NormalTokens",
    "Energy", "MaxEnergy", "CurrentMana", "MaxMana", "MaxPlayerHp",
    "ECoins", "ChestFragments", "WelcomeCodeRedeemed",
]
colunas_presentes = [c for c in colunas_analise if c in df_users.columns]
df_users_limpo = df_users[colunas_presentes].copy()

for col in ["TutorialComplete", "PvpEnabled", "IsSupporter", "IsBanned",
            "InLeague", "WelcomeCodeRedeemed"]:
    if col in df_users_limpo.columns:
        df_users_limpo[col] = df_users_limpo[col].map({"t": True, "f": False})

df_users_limpo["total_vitorias"] = (
    df_users_limpo[["BronzeWins", "PrataWins", "OuroWins", "DiamanteWins"]]
    .fillna(0).sum(axis=1).astype(int)
)
df_users_limpo["mes_cadastro"] = df_users_limpo["CreatedAt"].dt.to_period("M").astype(str)

def segmentar(xp):
    if xp == 0:        return "Inativo"
    elif xp < 500:     return "Casual"
    elif xp < 5000:    return "Intermediário"
    elif xp < 20000:   return "Avançado"
    else:              return "Hardcore"

df_users_limpo["segmento"] = df_users_limpo["Xp"].apply(segmentar)

print(f"    ✓ {len(df_users_limpo)} usuários ({len(colunas_presentes)} atributos)")
print(f"    ✓ Distribuição por tier:")
print(df_users_limpo["TierName"].value_counts().to_string())


# =============================================================================
# ANÁLISES EXPLORATÓRIAS
# =============================================================================
print("\n" + "=" * 65)
print("  ANÁLISES EXPLORATÓRIAS")
print("=" * 65)

total_visitantes = int(df_paises["usuarios_ativos"].sum())
total_cadastros  = len(df_users_limpo)
completou_tutor  = int(df_users_limpo["TutorialComplete"].sum()) if "TutorialComplete" in df_users_limpo else 0
na_liga          = int(df_users_limpo["InLeague"].sum()) if "InLeague" in df_users_limpo else 0
supporters       = int(df_users_limpo["IsSupporter"].sum()) if "IsSupporter" in df_users_limpo else 0

print("\n📊 FUNIL DE CONVERSÃO:")
print(f"   Visitantes (Google Analytics):  {total_visitantes:>6}")
print(f"   Cadastros na plataforma:        {total_cadastros:>6}  ({total_cadastros/total_visitantes*100:.1f}%)")
print(f"   Completaram tutorial:           {completou_tutor:>6}  ({completou_tutor/total_cadastros*100:.1f}%)")
print(f"   Jogadores na liga:              {na_liga:>6}  ({na_liga/total_cadastros*100:.1f}%)")
print(f"   Supporters (pagantes):          {supporters:>6}  ({supporters/total_cadastros*100:.1f}%)")

print("\n📊 RETENÇÃO:")
print(f"   Usuários com streak > 0:  {(df_users_limpo['CurrentStreak'] > 0).sum()}")
print(f"   Streak médio:             {df_users_limpo['CurrentStreak'].mean():.2f} dias")
print(f"   Maior streak registrado:  {df_users_limpo['LongestStreak'].max():.0f} dias")

print("\n📊 CRESCIMENTO DE CADASTROS:")
print(df_users_limpo["mes_cadastro"].value_counts().sort_index().to_string())

print("\n📊 TOP 10 JOGADORES POR XP:")
cols_top = ["Username", "Level", "TierName", "Xp", "Ouros", "total_vitorias", "segmento"]
print(df_users_limpo.sort_values("Xp", ascending=False).head(10)[cols_top].to_string(index=False))


# =============================================================================
# EXPORTAÇÃO PARA POWER BI
# =============================================================================
print("\n" + "=" * 65)
print("  EXPORTANDO ARQUIVOS PARA O POWER BI")
print("=" * 65)

ENC = "utf-8-sig"

df_paises.to_csv(f"{PASTA_SAIDA}/01_paises.csv", index=False, encoding=ENC)
print(f"  ✓ 01_paises.csv ({len(df_paises)} linhas)")

df_top10.to_csv(f"{PASTA_SAIDA}/02_top10_paises.csv", index=False, encoding=ENC)
print(f"  ✓ 02_top10_paises.csv ({len(df_top10)} linhas)")

df_diario.to_csv(f"{PASTA_SAIDA}/03_serie_diaria_marabr.csv", index=False, encoding=ENC)
print(f"  ✓ 03_serie_diaria_marabr.csv ({len(df_diario)} linhas)")

if not df_retorno.empty:
    df_retorno.to_csv(f"{PASTA_SAIDA}/04_retencao_diaria_maijun.csv", index=False, encoding=ENC)
    print(f"  ✓ 04_retencao_diaria_maijun.csv ({len(df_retorno)} linhas)")

if not df_origem.empty:
    df_origem.to_csv(f"{PASTA_SAIDA}/05_canais_aquisicao.csv", index=False, encoding=ENC)
    print(f"  ✓ 05_canais_aquisicao.csv ({len(df_origem)} linhas)")

if not df_paginas.empty:
    df_paginas.to_csv(f"{PASTA_SAIDA}/06_paginas_visitadas.csv", index=False, encoding=ENC)
    print(f"  ✓ 06_paginas_visitadas.csv ({len(df_paginas)} linhas)")

if not df_cidades.empty:
    df_cidades.to_csv(f"{PASTA_SAIDA}/07_cidades.csv", index=False, encoding=ENC)
    print(f"  ✓ 07_cidades.csv ({len(df_cidades)} linhas)")

df_users_limpo.to_csv(f"{PASTA_SAIDA}/08_usuarios_internos.csv", index=False, encoding=ENC)
print(f"  ✓ 08_usuarios_internos.csv ({len(df_users_limpo)} linhas)")

df_seg = df_users_limpo["segmento"].value_counts().reset_index()
df_seg.columns = ["segmento", "quantidade"]
df_seg.to_csv(f"{PASTA_SAIDA}/09_segmentos_jogadores.csv", index=False, encoding=ENC)
print(f"  ✓ 09_segmentos_jogadores.csv ({len(df_seg)} linhas)")

df_tiers = df_users_limpo["TierName"].value_counts().reset_index()
df_tiers.columns = ["tier", "quantidade"]
df_tiers.to_csv(f"{PASTA_SAIDA}/10_distribuicao_tiers.csv", index=False, encoding=ENC)
print(f"  ✓ 10_distribuicao_tiers.csv ({len(df_tiers)} linhas)")

df_funil = pd.DataFrame([
    {"etapa": "1. Visitantes (GA4)",         "usuarios": total_visitantes},
    {"etapa": "2. Cadastros",                "usuarios": total_cadastros},
    {"etapa": "3. Tutorial completo",        "usuarios": completou_tutor},
    {"etapa": "4. Jogadores na liga (PvP)",  "usuarios": na_liga},
    {"etapa": "5. Supporters (pagantes)",    "usuarios": supporters},
])
df_funil.to_csv(f"{PASTA_SAIDA}/11_funil_conversao.csv", index=False, encoding=ENC)
print(f"  ✓ 11_funil_conversao.csv ({len(df_funil)} linhas)")

df_mes = df_users_limpo["mes_cadastro"].value_counts().sort_index().reset_index()
df_mes.columns = ["mes", "novos_cadastros"]
df_mes.to_csv(f"{PASTA_SAIDA}/12_cadastros_por_mes.csv", index=False, encoding=ENC)
print(f"  ✓ 12_cadastros_por_mes.csv ({len(df_mes)} linhas)")

print("\n" + "=" * 65)
print(f"  CONCLUÍDO! 12 arquivos CSV exportados para '{PASTA_SAIDA}/'")
print("  Importe todos no Power BI para montar o dashboard.")
print("=" * 65)
