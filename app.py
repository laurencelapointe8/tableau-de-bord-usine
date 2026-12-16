# -*- coding: utf-8 -*-
"""
Created on Tue Dec 15 18:14:15 2026

@author: laure
"""
import math
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Production Performance", layout="wide")

# --- CSS COMPLET : FOND BLEU NUIT + TEXTES BLANCS PARTOUT ---
st.markdown("""
<style>
    /* 1. Fond général bleu nuit */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #162238 !important;
        color: #FFFFFF !important;
    }

    /* 2. Barre latérale gauche gris-bleu */
    [data-testid="stSidebar"] {
        background-color: #3D455C !important;
    }

    /* 3. Forcer tous les titres et textes standards en blanc */
    h1, h2, h3, h4, h5, h6, p, label, span {
        color: #FFFFFF !important;
    }

    /* 4. Cartes des heures : fond bleu carte + chiffres blancs */
    div[data-testid="stMetric"] {
        background-color: #1F2E4D !important;
        border: 1px solid #2E4066 !important;
        padding: 15px !important;
        border-radius: 8px !important;
    }
    div[data-testid="stMetricLabel"] p {
        color: #B0C4DE !important;
    }
    div[data-testid="stMetricValue"] div {
        color: #FFFFFF !important;
    }
    div[data-testid="stMetricDelta"] {
        background-color: #243454 !important;
        padding: 2px 8px !important;
        border-radius: 12px !important;
    }

    /* 5. Menus déroulants à gauche : fond sombre + texte blanc */
    div[data-baseweb="select"] > div {
        background-color: #1F2E4D !important;
        border-color: #5A6B8C !important;
        color: #FFFFFF !important;
    }
</style>
""", unsafe_allow_html=True)

# Chargement des données
df = pd.read_csv('donnees_usine.csv')

# --- BARRE LATÉRALE (Filtres) ---
st.sidebar.title("Production performance")
st.sidebar.markdown("---")

liste_machines = ["Toutes"] + sorted(df['Machine'].dropna().unique().tolist())
liste_quarts = ["Tous"] + sorted(df['Quart_Travail'].dropna().unique().tolist())

machine_choisie = st.sidebar.selectbox("Machine :", liste_machines)
quart_choisi = st.sidebar.selectbox("Quart de travail :", liste_quarts)

df_filtre = df.copy()
if machine_choisie != "Toutes":
    df_filtre = df_filtre[df_filtre['Machine'] == machine_choisie]
if quart_choisi != "Tous":
    df_filtre = df_filtre[df_filtre['Quart_Travail'] == quart_choisi]

# --- CALCULS DES INDICATEURS ---
h_prod = float(df_filtre['Heures_Production'].sum())
h_maint = float(df_filtre['Heures_Maintenance'].sum())
h_arret = float(df_filtre['Heures_Arret'].sum())
h_totales = h_prod + h_maint + h_arret

disponibilite = (h_prod / h_totales * 100) if h_totales > 0 else 0.0
cadence_theorique = h_prod * 120
total_pieces = float(df_filtre['Pieces_Produites'].sum())
performance = (total_pieces / cadence_theorique * 100) if cadence_theorique > 0 else 0.0
bonnes_pieces = total_pieces - float(df_filtre['Pieces_Rejetees'].sum())
qualite = (bonnes_pieces / total_pieces * 100) if total_pieces > 0 else 0.0
trs_oee = (disponibilite / 100) * (performance / 100) * (qualite / 100) * 100
taux_rejet = (float(df_filtre['Pieces_Rejetees'].sum()) / total_pieces * 100) if total_pieces > 0 else 0.0

# --- FONCTION JAUGE STYLE COMPTEUR AVEC CIBLE ---
def creer_jauge(titre, valeur, cible=85, inverser=False):
    val_clamp = max(0, min(100, valeur))
    
    angle_debut = 220
    angle_fin = -40
    etendue = angle_debut - angle_fin  # 260 degrés
    
    def arc_points(pct_debut, pct_fin, rayon=0.82):
        a1 = math.radians(angle_debut - (pct_debut / 100.0) * etendue)
        a2 = math.radians(angle_debut - (pct_fin / 100.0) * etendue)
        angles = [a1 + (a2 - a1) * i / 40 for i in range(41)]
        return [rayon * math.cos(a) for a in angles], [rayon * math.sin(a) for a in angles]

    if not inverser:
        seg1, seg2, seg3 = "#E84A5F", "#18A0FB", "#7BC043"
    else:
        seg1, seg2, seg3 = "#7BC043", "#18A0FB", "#E84A5F"

    fig = go.Figure()

    # 1. Trois zones colorées
    for pct_d, pct_f, col in [(0, 35, seg1), (35, 75, seg2), (75, 100, seg3)]:
        x, y = arc_points(pct_d, pct_f)
        fig.add_trace(go.Scatter(
            x=x, y=y, mode="lines",
            line=dict(color=col, width=11),
            hoverinfo="skip", showlegend=False
        ))

    # 2. Aiguille blanche + moyeu violet
    ang_val = math.radians(angle_debut - (val_clamp / 100.0) * etendue)
    longueur_aiguille = 0.65
    largeur_base = 0.055
    x_tip, y_tip = longueur_aiguille * math.cos(ang_val), longueur_aiguille * math.sin(ang_val)
    x_b1, y_b1 = largeur_base * math.cos(ang_val + math.pi/2), largeur_base * math.sin(ang_val + math.pi/2)
    x_b2, y_b2 = largeur_base * math.cos(ang_val - math.pi/2), largeur_base * math.sin(ang_val - math.pi/2)

    fig.add_trace(go.Scatter(
        x=[x_b1, x_tip, x_b2, x_b1],
        y=[y_b1, y_tip, y_b2, y_b1],
        fill="toself", fillcolor="#FFFFFF",
        line=dict(color="#FFFFFF", width=1),
        hoverinfo="skip", showlegend=False
    ))
    fig.add_trace(go.Scatter(
        x=[0], y=[0], mode="markers",
        marker=dict(size=18, color="#8A79D6"),
        hoverinfo="skip", showlegend=False
    ))

       # 3. Triangle blanc extérieur pointant vers l'intérieur du compteur
    ang_cible = math.radians(angle_debut - (cible / 100.0) * etendue)
    r_cible = 0.94
    fig.add_trace(go.Scatter(
        x=[r_cible * math.cos(ang_cible)],
        y=[r_cible * math.sin(ang_cible)],
        mode="markers",
        marker=dict(
            symbol="triangle-down", size=11, color="#FFFFFF",
            angle=90 - math.degrees(ang_cible)
        ),
        hoverinfo="skip", showlegend=False
    ))

    # 4. Valeur en pourcentage sous l'aiguille
    fig.add_annotation(
        x=0, y=-0.42, text=f"<b>{valeur:.0f}%</b>",
        showarrow=False, font=dict(size=26, color="#FFFFFF")
    )

    # 5. Texte du pourcentage cible sous la valeur
    fig.add_annotation(
        x=0, y=-0.75, text=f"▲ Cible : {cible}%",
        showarrow=False, font=dict(size=13, color="#B0C4DE")
    )

    fig.update_layout(
        title=dict(text=f"<b>{titre}</b>", x=0.5, y=0.95, font=dict(size=16, color="#FFFFFF")),
        xaxis=dict(range=list((-1.15, 1.15)), visible=False, fixedrange=True),
        yaxis=dict(range=list((-0.95, 1.15)), visible=False, fixedrange=True, scaleanchor="x", scaleratio=1),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=245,
        margin=dict(l=10, r=10, t=40, b=10)
    )
    return fig

# --- RANGÉE 1 : JAUGES KPI (Fixes avec staticPlot=True) ---
j1, j2, j3, j4 = st.columns(4)
with j1:
    st.plotly_chart(creer_jauge("Disponibilité", disponibilite, cible=85), use_container_width=True, theme=None, config={'staticPlot': True})
with j2:
    st.plotly_chart(creer_jauge("Performance", performance, cible=90), use_container_width=True, theme=None, config={'staticPlot': True})
with j3:
    st.plotly_chart(creer_jauge("OEE / TRS", trs_oee, cible=85), use_container_width=True, theme=None, config={'staticPlot': True})
with j4:
    st.plotly_chart(creer_jauge("Taux de rejet", taux_rejet, cible=5, inverser=True), use_container_width=True, theme=None, config={'staticPlot': True})

# --- RANGÉE 2 : HEURES OPÉRATIONNELLES (Grille compacte 2x2) ---
st.subheader("⏱️ Répartition des heures")

# On crée une colonne centrale/gauche limitée en largeur pour que le 2x2 soit bien compact
col_grille, _ = st.columns([2, 1])

with col_grille:
    r1_c1, r1_c2 = st.columns(2)
    r2_c1, r2_c2 = st.columns(2)

    pct_prod = (h_prod / h_totales * 100) if h_totales > 0 else 0
    pct_maint = (h_maint / h_totales * 100) if h_totales > 0 else 0
    pct_arret = (h_arret / h_totales * 100) if h_totales > 0 else 0

    def carte_heure(colonne, titre, heures, sous_texte, couleur_bordure):
        colonne.markdown(f"""
        <div style="
            background-color: #1F2E4D;
            border-left: 5px solid {couleur_bordure};
            border-top: 1px solid #2E4066;
            border-right: 1px solid #2E4066;
            border-bottom: 1px solid #2E4066;
            padding: 12px 16px;
            border-radius: 8px;
            margin-bottom: 10px;
        ">
            <div style="color: #B0C4DE; font-size: 13px; margin-bottom: 2px;">{titre}</div>
            <div style="display: flex; justify-content: space-between; align-items: baseline;">
                <span style="color: #FFFFFF; font-size: 22px; font-weight: bold;">{heures:,.1f} h</span>
                <span style="color: {couleur_bordure}; font-size: 13px; font-weight: bold;">{sous_texte}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    carte_heure(r1_c1, "Heures Totales", h_totales, "100 % du temps", "#2A9DF4")
    carte_heure(r1_c2, "Production", h_prod, f"{pct_prod:.1f} %", "#7BC043")
    carte_heure(r2_c1, "Maintenance", h_maint, f"{pct_maint:.1f} %", "#F39C12")
    carte_heure(r2_c2, "Arrêt (Pannes)", h_arret, f"{pct_arret:.1f} %", "#E84A5F")


# --- RANGÉE 3 : GRAPHIQUES TEMPS & PANNES ---
col_gauche, col_droite = st.columns(2)

with col_gauche:
    st.subheader("Répartition du temps")
    df_temps = pd.DataFrame({
        'Catégorie': ['Production', 'Maintenance', 'Arrêt'],
        'Heures': [h_prod, h_maint, h_arret]
    })
    pct_prod = (h_prod / h_totales * 100) if h_totales > 0 else 0.0

    fig_pie = px.pie(
        df_temps, 
        values='Heures', 
        names='Catégorie',
        color='Catégorie',
        color_discrete_map={
            'Production': '#7BC043',
            'Maintenance': '#F39C12',
            'Arrêt': '#E84A5F'
        },
        hole=0.55
    )
    fig_pie.update_traces(textfont_color="#FFFFFF", textfont_size=14)
    fig_pie.update_layout(
        paper_bgcolor="#1F2E4D",
        plot_bgcolor="#1F2E4D",
        font=dict(color="#FFFFFF"),
        legend=dict(font=dict(color="#FFFFFF", size=14)),
        annotations=[dict(
            text=f"<b>{pct_prod:.1f}%</b><br><span style='font-size:13px; color:#B0C4DE'>Production</span>",
            x=0.5, y=0.5,
            font=dict(size=24, color="#FFFFFF"),
            showarrow=False
        )]
    )
    st.plotly_chart(fig_pie, use_container_width=True, theme=None)

with col_droite:
    st.subheader("Causes d'arrêt (Heures perdues)")
    df_pannes = df_filtre[df_filtre['Heures_Arret'] > 0].groupby('Cause_Arret')['Heures_Arret'].sum().reset_index()
    df_pannes = df_pannes.sort_values(by='Heures_Arret', ascending=False)
    fig_bar = px.bar(
        df_pannes, 
        x='Cause_Arret', 
        y='Heures_Arret',
        color='Cause_Arret',
        color_discrete_sequence=['#E84A5F', '#2A9DF4', '#F39C12', '#9B59B6'],
        labels={'Cause_Arret': '', 'Heures_Arret': 'Heures'}
    )
    fig_bar.update_layout(
        paper_bgcolor="#1F2E4D",
        plot_bgcolor="#1F2E4D",
        font=dict(color="#FFFFFF"),
        showlegend=False,
        xaxis=dict(showgrid=False, tickfont=dict(color="#FFFFFF")),
        yaxis=dict(gridcolor="#2E4066", tickfont=dict(color="#FFFFFF"), title_font=dict(color="#FFFFFF"))
    )
    st.plotly_chart(fig_bar, use_container_width=True, theme=None)

st.markdown("<br>", unsafe_allow_html=True)

# --- RANGÉE 4 : PRODUCTION VS TARGET ---
st.subheader("📊 Production vs Target (Quotidien)")

df_filtre['Jour'] = pd.to_datetime(df_filtre['Date_Heure']).dt.strftime('%d %b')
df_jour = df_filtre.groupby('Jour', sort=False).agg(
    Production=('Pieces_Produites', 'sum'),
    Heures_Totales=('Heures_Production', 'count')
).reset_index()

df_jour['Target'] = (df_jour['Heures_Totales'] * 120 * 0.90).round(0)

fig_prod = go.Figure()

# 1. Barres vertes avec chiffres centrés à la verticale à l'intérieur
fig_prod.add_trace(go.Bar(
    x=df_jour['Jour'],
    y=df_jour['Production'],
    name='Production',
    marker_color='#7BC043',
    text=df_jour['Production'].apply(lambda x: f"{x:,.0f}".replace(",", " ")),
    textposition='inside',
    insidetextanchor='middle',
    textangle=-90,
    textfont=dict(color='#FFFFFF', size=12, weight='bold')
))

# 2. Ligne d'objectif en vert foncé (bien distinct des barres)
fig_prod.add_trace(go.Scatter(
    x=df_jour['Jour'],
    y=df_jour['Target'],
    name='Production Target',
    mode='lines',
    line=dict(color='#145A32', width=3.5)
))

fig_prod.update_layout(
    paper_bgcolor="#1F2E4D",
    plot_bgcolor="#1F2E4D",
    font=dict(color="#FFFFFF"),
    height=380,
    margin=dict(l=20, r=20, t=40, b=40),
    xaxis=dict(showgrid=False, tickangle=-45, tickfont=dict(color="#FFFFFF")),
    yaxis=dict(showgrid=False, showticklabels=False, range=list((0, df_jour['Production'].max() * 1.15))),
    legend=dict(
        orientation="h",
        yanchor="bottom", y=-0.28,
        xanchor="center", x=0.5,
        font=dict(color="#FFFFFF", size=13)
    )
)

st.plotly_chart(fig_prod, use_container_width=True, theme=None)
