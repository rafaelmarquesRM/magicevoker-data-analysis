# =============================================================================
# PROJETO DE EXTENSÃO - TÓPICOS DE BIG DATA EM PYTHON
# Universidade Estácio de Sá | Aluno: Rafael Renan Marques da Silva
# Orientador: Prof. Marcelo Perantoni
#
# VISUALIZAÇÕES DE DADOS - MAGIC EVOKER
# Biblioteca: Plotly
# =============================================================================

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import os

# ─── CONFIGURAÇÃO ─────────────────────────────────────────────────────────────
PASTA_CSV    = "powerbi_csvs"
PASTA_GRAFICOS = "graficos"
os.makedirs(PASTA_GRAFICOS, exist_ok=True)

# Paleta de cores do projeto
AZUL       = "#2563EB"
CIANO      = "#06B6D4"
VERDE      = "#10B981"
LARANJA    = "#F59E0B"
VERMELHO   = "#EF4444"
ROXO       = "#8B5CF6"
FUNDO      = "#0F172A"
FUNDO_CARD = "#1E293B"
TEXTO      = "#F1F5F9"
GRID       = "#334155"

CORES_TIERS = {
    "Aprendiz":       "#64748B",
    "Recruta":        "#22C55E",
    "Cavaleiro":      "#3B82F6",
    "Campeão":        "#F59E0B",
    "Evoker Arcano":  "#A855F7",
    "Lendário":       "#EF4444",
    "Lenda":          "#EF4444",
}

def estilo_base(fig, titulo, altura=500):
    """Aplica o estilo dark padrão em todos os gráficos."""
    fig.update_layout(
        title=dict(text=titulo, font=dict(size=18, color=TEXTO, family="Arial"), x=0.5),
        paper_bgcolor=FUNDO,
        plot_bgcolor=FUNDO_CARD,
        font=dict(color=TEXTO, family="Arial"),
        height=altura,
        margin=dict(l=60, r=40, t=70, b=60),
        xaxis=dict(gridcolor=GRID, zerolinecolor=GRID),
        yaxis=dict(gridcolor=GRID, zerolinecolor=GRID),
    )
    return fig

def salvar(fig, nome):
    caminho_html = f"{PASTA_GRAFICOS}/{nome}.html"
    fig.write_html(caminho_html)
    print(f"  ✓ {nome}.html")

print("=" * 60)
print("  GERANDO VISUALIZAÇÕES - MAGIC EVOKER")
print("  Plotly | Tópicos de Big Data em Python")
print("=" * 60)

# ─── CARREGAR DADOS ───────────────────────────────────────────────────────────
df_paises   = pd.read_csv(f"{PASTA_CSV}/01_paises.csv")
df_top10    = pd.read_csv(f"{PASTA_CSV}/02_top10_paises.csv")
df_diario   = pd.read_csv(f"{PASTA_CSV}/03_serie_diaria_marabr.csv")
df_retencao = pd.read_csv(f"{PASTA_CSV}/04_retencao_diaria_maijun.csv")
df_segmentos= pd.read_csv(f"{PASTA_CSV}/09_segmentos_jogadores.csv")
df_tiers    = pd.read_csv(f"{PASTA_CSV}/10_distribuicao_tiers.csv")
df_funil    = pd.read_csv(f"{PASTA_CSV}/11_funil_conversao.csv")
df_meses    = pd.read_csv(f"{PASTA_CSV}/12_cadastros_por_mes.csv")

# Corrigir série diária (remover tempo corrompido, manter só usuarios)
df_diario = df_diario[["dia", "usuarios_ativos", "novos_usuarios", "usuarios_recorrentes"]].copy()
df_diario = df_diario[df_diario["dia"] > 0].reset_index(drop=True)
df_diario["dia"] = df_diario["dia"].astype(int)


# =============================================================================
# GRÁFICO 1 — Top 10 Países por Usuários Ativos (Barras horizontais)
# =============================================================================
print("\n[1/8] Top 10 países por usuários ativos...")

df_top10_sorted = df_top10.sort_values("usuarios_ativos", ascending=True)
cores_barras = [CIANO if p == "Brazil" else AZUL for p in df_top10_sorted["pais"]]

fig1 = go.Figure(go.Bar(
    x=df_top10_sorted["usuarios_ativos"],
    y=df_top10_sorted["pais"],
    orientation="h",
    marker=dict(color=cores_barras, line=dict(width=0)),
    text=df_top10_sorted["usuarios_ativos"],
    textposition="outside",
    textfont=dict(color=TEXTO, size=12),
    hovertemplate="<b>%{y}</b><br>Usuários ativos: %{x}<extra></extra>",
))
fig1 = estilo_base(fig1, "🌍 Top 10 Países por Usuários Ativos — Magic Evoker (mar–abr 2026)")
fig1.update_layout(xaxis_title="Usuários ativos", yaxis_title="")
fig1.add_annotation(
    text="🇧🇷 Brasil lidera com 251 usuários (55% do total)",
    x=180, y="Brazil", showarrow=False,
    font=dict(color=CIANO, size=11), xanchor="left"
)
salvar(fig1, "01_top10_paises")


# =============================================================================
# GRÁFICO 2 — Taxa de Engajamento por País (Top 10)
# =============================================================================
print("[2/8] Taxa de engajamento por país...")

df_eng = df_top10.sort_values("taxa_engajamento_pct", ascending=True)
cores_eng = [VERDE if p == "Brazil" else AZUL for p in df_eng["pais"]]

fig2 = go.Figure(go.Bar(
    x=df_eng["taxa_engajamento_pct"],
    y=df_eng["pais"],
    orientation="h",
    marker=dict(color=cores_eng, line=dict(width=0)),
    text=[f"{v:.1f}%" for v in df_eng["taxa_engajamento_pct"]],
    textposition="outside",
    textfont=dict(color=TEXTO, size=12),
    hovertemplate="<b>%{y}</b><br>Taxa de engajamento: %{x:.1f}%<extra></extra>",
))
fig2 = estilo_base(fig2, "📊 Taxa de Engajamento por País (%) — Top 10")
fig2.update_layout(xaxis_title="Taxa de engajamento (%)", xaxis_range=[0, 105])
fig2.add_vline(x=70, line_dash="dash", line_color=LARANJA,
               annotation_text="Meta 70%", annotation_font_color=LARANJA)
salvar(fig2, "02_engajamento_por_pais")


# =============================================================================
# GRÁFICO 3 — Evolução Diária: Usuários Ativos vs Novos (Linha dupla)
# =============================================================================
print("[3/8] Evolução diária de usuários...")

fig3 = go.Figure()
fig3.add_trace(go.Scatter(
    x=df_diario["dia"], y=df_diario["usuarios_ativos"],
    name="Usuários ativos", mode="lines+markers",
    line=dict(color=CIANO, width=2.5),
    marker=dict(size=6, color=CIANO),
    hovertemplate="Dia %{x}<br>Usuários ativos: %{y}<extra></extra>",
))
fig3.add_trace(go.Scatter(
    x=df_diario["dia"], y=df_diario["novos_usuarios"],
    name="Novos usuários", mode="lines+markers",
    line=dict(color=VERDE, width=2.5, dash="dot"),
    marker=dict(size=6, color=VERDE),
    hovertemplate="Dia %{x}<br>Novos usuários: %{y}<extra></extra>",
))
fig3.add_trace(go.Scatter(
    x=df_diario["dia"], y=df_diario["usuarios_recorrentes"],
    name="Usuários recorrentes", mode="lines",
    line=dict(color=LARANJA, width=1.5, dash="dash"),
    hovertemplate="Dia %{x}<br>Recorrentes: %{y}<extra></extra>",
))

# Marcar pico
pico_idx = df_diario["usuarios_ativos"].idxmax()
pico_dia = df_diario.loc[pico_idx, "dia"]
pico_val = df_diario.loc[pico_idx, "usuarios_ativos"]
fig3.add_annotation(
    x=pico_dia, y=pico_val,
    text=f"🔝 Pico: {int(pico_val)} usuários",
    showarrow=True, arrowhead=2, arrowcolor=CIANO,
    font=dict(color=CIANO, size=11),
    bgcolor=FUNDO_CARD, bordercolor=CIANO,
)

fig3 = estilo_base(fig3, "📈 Evolução Diária de Usuários — mar–abr 2026", altura=480)
fig3.update_layout(
    xaxis_title="Dia",
    yaxis_title="Número de usuários",
    legend=dict(bgcolor=FUNDO_CARD, bordercolor=GRID, borderwidth=1),
)
salvar(fig3, "03_evolucao_diaria")


# =============================================================================
# GRÁFICO 4 — Retenção diária: Novos vs Recorrentes (Barras empilhadas)
# =============================================================================
print("[4/8] Retenção diária (mai–jun 2026)...")

fig4 = go.Figure()
fig4.add_trace(go.Bar(
    x=df_retencao["dia"], y=df_retencao["recorrentes"],
    name="Recorrentes", marker_color=AZUL,
    hovertemplate="Dia %{x}<br>Recorrentes: %{y}<extra></extra>",
))
fig4.add_trace(go.Bar(
    x=df_retencao["dia"], y=df_retencao["novos"],
    name="Novos", marker_color=VERDE,
    hovertemplate="Dia %{x}<br>Novos: %{y}<extra></extra>",
))
fig4 = estilo_base(fig4, "🔄 Retenção Diária: Novos vs Recorrentes — mai–jun 2026", altura=460)
fig4.update_layout(
    barmode="stack",
    xaxis_title="Dia",
    yaxis_title="Usuários",
    legend=dict(bgcolor=FUNDO_CARD, bordercolor=GRID, borderwidth=1),
)
salvar(fig4, "04_retencao_diaria")


# =============================================================================
# GRÁFICO 5 — Funil de Conversão
# =============================================================================
print("[5/8] Funil de conversão...")

fig5 = go.Figure(go.Funnel(
    y=df_funil["etapa"],
    x=df_funil["usuarios"],
    textinfo="value+percent initial",
    textfont=dict(size=14, color=TEXTO),
    marker=dict(color=[AZUL, CIANO, VERDE, LARANJA, ROXO]),
    connector=dict(line=dict(color=GRID, width=2)),
    hovertemplate="<b>%{y}</b><br>Usuários: %{x}<br>%{percentInitial} do topo<extra></extra>",
))
fig5 = estilo_base(fig5, "🎯 Funil de Conversão — Magic Evoker", altura=480)
fig5.update_layout(plot_bgcolor=FUNDO, paper_bgcolor=FUNDO)
salvar(fig5, "05_funil_conversao")


# =============================================================================
# GRÁFICO 6 — Distribuição por Tier (Donut)
# =============================================================================
print("[6/8] Distribuição por tier...")

cores_tier = [CORES_TIERS.get(t, AZUL) for t in df_tiers["tier"]]

fig6 = go.Figure(go.Pie(
    labels=df_tiers["tier"],
    values=df_tiers["quantidade"],
    hole=0.5,
    marker=dict(colors=cores_tier, line=dict(color=FUNDO, width=2)),
    textfont=dict(size=13, color=TEXTO),
    hovertemplate="<b>%{label}</b><br>Jogadores: %{value}<br>%{percent}<extra></extra>",
))
fig6 = estilo_base(fig6, "🏅 Distribuição de Jogadores por Tier", altura=480)
fig6.update_layout(
    paper_bgcolor=FUNDO,
    legend=dict(bgcolor=FUNDO_CARD, bordercolor=GRID, borderwidth=1),
    annotations=[dict(
        text=f"<b>{df_tiers['quantidade'].sum()}</b><br>jogadores",
        x=0.5, y=0.5, font_size=16, font_color=TEXTO,
        showarrow=False
    )]
)
salvar(fig6, "06_distribuicao_tiers")


# =============================================================================
# GRÁFICO 7 — Segmentação por Engajamento (Barras com ícones)
# =============================================================================
print("[7/8] Segmentação por engajamento...")

ORDEM_SEG = ["Inativo", "Casual", "Intermediário", "Avançado", "Hardcore"]
CORES_SEG  = [GRID, CIANO, AZUL, LARANJA, VERMELHO]
df_seg_ord = df_segmentos.set_index("segmento").reindex(ORDEM_SEG).reset_index().dropna()

fig7 = go.Figure(go.Bar(
    x=df_seg_ord["segmento"],
    y=df_seg_ord["quantidade"],
    marker=dict(color=CORES_SEG[:len(df_seg_ord)], line=dict(width=0)),
    text=df_seg_ord["quantidade"],
    textposition="outside",
    textfont=dict(color=TEXTO, size=13),
    hovertemplate="<b>%{x}</b><br>Jogadores: %{y}<extra></extra>",
))
fig7 = estilo_base(fig7, "🎮 Segmentação de Jogadores por Nível de Engajamento (XP)", altura=460)
fig7.update_layout(
    xaxis_title="Segmento",
    yaxis_title="Número de jogadores",
)
fig7.add_annotation(
    text="Baseado em XP acumulado: Casual <500 | Intermediário <5k | Avançado <20k | Hardcore 20k+",
    xref="paper", yref="paper", x=0.5, y=-0.14,
    showarrow=False, font=dict(size=10, color=GRID), xanchor="center"
)
salvar(fig7, "07_segmentacao_jogadores")


# =============================================================================
# GRÁFICO 8 — Crescimento de Cadastros por Mês
# =============================================================================
print("[8/8] Crescimento de cadastros por mês...")

meses_labels = {
    "2026-03": "Mar/26",
    "2026-04": "Abr/26",
    "2026-05": "Mai/26",
    "2026-06": "Jun/26",
}
df_meses["mes_label"] = df_meses["mes"].map(meses_labels).fillna(df_meses["mes"])

fig8 = go.Figure()
fig8.add_trace(go.Bar(
    x=df_meses["mes_label"],
    y=df_meses["novos_cadastros"],
    marker=dict(
        color=df_meses["novos_cadastros"],
        colorscale=[[0, AZUL], [0.5, CIANO], [1, VERDE]],
        showscale=False,
        line=dict(width=0),
    ),
    text=df_meses["novos_cadastros"],
    textposition="outside",
    textfont=dict(color=TEXTO, size=14),
    hovertemplate="<b>%{x}</b><br>Novos cadastros: %{y}<extra></extra>",
))
fig8.add_trace(go.Scatter(
    x=df_meses["mes_label"],
    y=df_meses["novos_cadastros"],
    mode="lines+markers",
    line=dict(color=LARANJA, width=2, dash="dot"),
    marker=dict(size=8, color=LARANJA),
    name="Tendência",
    hoverinfo="skip",
))
fig8 = estilo_base(fig8, "📅 Crescimento de Novos Cadastros por Mês", altura=460)
fig8.update_layout(
    xaxis_title="Mês",
    yaxis_title="Novos cadastros",
    showlegend=False,
)
# Destacar pico
pico_mes = df_meses.loc[df_meses["novos_cadastros"].idxmax()]
fig8.add_annotation(
    x=pico_mes["mes_label"], y=pico_mes["novos_cadastros"],
    text=f"📈 Pico: {int(pico_mes['novos_cadastros'])} cadastros",
    showarrow=True, arrowhead=2, arrowcolor=VERDE,
    font=dict(color=VERDE, size=11),
    bgcolor=FUNDO_CARD, bordercolor=VERDE,
    ay=-45,
)
salvar(fig8, "08_cadastros_por_mes")


# =============================================================================
# DASHBOARD COMBINADO — Visão geral em um único HTML
# =============================================================================
print("\n[+] Gerando dashboard completo...")

fig_dash = make_subplots(
    rows=3, cols=2,
    subplot_titles=(
        "Top 10 Países — Usuários Ativos",
        "Funil de Conversão",
        "Evolução Diária (mar–abr 2026)",
        "Retenção Diária (mai–jun 2026)",
        "Distribuição por Tier",
        "Cadastros por Mês",
    ),
    specs=[
        [{"type": "bar"}, {"type": "funnel"}],
        [{"type": "scatter"}, {"type": "bar"}],
        [{"type": "pie"}, {"type": "bar"}],
    ],
    vertical_spacing=0.12,
    horizontal_spacing=0.08,
)

# Linha 1 esq — Top 10 países
df_top10_s = df_top10.sort_values("usuarios_ativos", ascending=True)
fig_dash.add_trace(go.Bar(
    x=df_top10_s["usuarios_ativos"], y=df_top10_s["pais"],
    orientation="h",
    marker_color=[CIANO if p == "Brazil" else AZUL for p in df_top10_s["pais"]],
    showlegend=False, text=df_top10_s["usuarios_ativos"], textposition="outside",
), row=1, col=1)

# Linha 1 dir — Funil
fig_dash.add_trace(go.Funnel(
    y=df_funil["etapa"], x=df_funil["usuarios"],
    textinfo="value+percent initial",
    marker_color=[AZUL, CIANO, VERDE, LARANJA, ROXO],
    showlegend=False,
), row=1, col=2)

# Linha 2 esq — Evolução diária
fig_dash.add_trace(go.Scatter(
    x=df_diario["dia"], y=df_diario["usuarios_ativos"],
    name="Ativos", mode="lines+markers",
    line=dict(color=CIANO, width=2),
    showlegend=True,
), row=2, col=1)
fig_dash.add_trace(go.Scatter(
    x=df_diario["dia"], y=df_diario["novos_usuarios"],
    name="Novos", mode="lines+markers",
    line=dict(color=VERDE, width=2, dash="dot"),
    showlegend=True,
), row=2, col=1)

# Linha 2 dir — Retenção
fig_dash.add_trace(go.Bar(
    x=df_retencao["dia"], y=df_retencao["recorrentes"],
    name="Recorrentes", marker_color=AZUL, showlegend=True,
), row=2, col=2)
fig_dash.add_trace(go.Bar(
    x=df_retencao["dia"], y=df_retencao["novos"],
    name="Novos (mai-jun)", marker_color=VERDE, showlegend=True,
), row=2, col=2)

# Linha 3 esq — Tiers (donut)
fig_dash.add_trace(go.Pie(
    labels=df_tiers["tier"], values=df_tiers["quantidade"],
    hole=0.45, marker_colors=cores_tier,
    textfont_size=10, showlegend=True,
), row=3, col=1)

# Linha 3 dir — Cadastros por mês
fig_dash.add_trace(go.Bar(
    x=df_meses["mes_label"], y=df_meses["novos_cadastros"],
    marker_color=[AZUL, CIANO, VERDE, LARANJA][:len(df_meses)],
    text=df_meses["novos_cadastros"], textposition="outside",
    showlegend=False,
), row=3, col=2)

fig_dash.update_layout(
    title=dict(
        text="🎮 Dashboard Magic Evoker — Análise Completa de Audiência",
        font=dict(size=20, color=TEXTO, family="Arial"), x=0.5,
    ),
    paper_bgcolor=FUNDO,
    plot_bgcolor=FUNDO_CARD,
    font=dict(color=TEXTO, family="Arial", size=11),
    height=1200,
    barmode="stack",
    legend=dict(bgcolor=FUNDO_CARD, bordercolor=GRID, borderwidth=1, x=1.02),
    margin=dict(l=60, r=120, t=80, b=60),
)
fig_dash.update_annotations(font=dict(color=TEXTO, size=13))
for ax in fig_dash.layout:
    if ax.startswith("xaxis") or ax.startswith("yaxis"):
        fig_dash.layout[ax].update(gridcolor=GRID, zerolinecolor=GRID)

fig_dash.write_html(f"{PASTA_GRAFICOS}/00_dashboard_completo.html")
print("  ✓ 00_dashboard_completo.html")

print("\n" + "=" * 60)
print(f"  CONCLUÍDO! 9 arquivos HTML gerados em '{PASTA_GRAFICOS}/'")
print()
print("  Arquivos gerados:")
print("  00_dashboard_completo.html  ← Abrir primeiro (visão geral)")
print("  01_top10_paises.html")
print("  02_engajamento_por_pais.html")
print("  03_evolucao_diaria.html")
print("  04_retencao_diaria.html")
print("  05_funil_conversao.html")
print("  06_distribuicao_tiers.html")
print("  07_segmentacao_jogadores.html")
print("  08_cadastros_por_mes.html")
print("=" * 60)
