"""Tableau de bord interactif Streamlit pour la détection de mouvement sur CDNet.

Affiche UNIQUEMENT les résultats déjà générés, masques sauvegardés, figures,
fichiers CSV et captures d'alerte. Aucun algorithme n'est réexécuté.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import dashboard_utils as du

# ---------------------------------------------------------------------------
# Configuration de la page & style académique
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Détection de mouvement CDNet — Tableau de bord",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    /* Espacement principal */
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2.5rem;
        max-width: 1420px;
    }

    /* Barre latérale */
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.2rem;
    }

    /* Bannière d'en-tête académique */
    .hero-card {
        background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 68%, #0D9488 100%);
        color: #FFFFFF;
        padding: 1.65rem 2rem;
        border-radius: 14px;
        margin-bottom: 1.25rem;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.12);
    }
    .hero-eyebrow {
        font-size: 0.74rem;
        font-weight: 600;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #CBD5E1;
        margin-bottom: 0.35rem;
    }
    .hero-title {
        font-size: 1.85rem;
        font-weight: 700;
        line-height: 1.2;
        margin: 0 0 0.45rem 0;
        color: #FFFFFF;
    }
    .hero-subtitle {
        font-size: 0.96rem;
        color: #E2E8F0;
        margin: 0 0 0.85rem 0;
        max-width: 940px;
    }
    .hero-meta {
        display: flex;
        flex-wrap: wrap;
        gap: 0.55rem 1.25rem;
        font-size: 0.8rem;
        color: #CBD5E1;
        border-top: 1px solid rgba(255, 255, 255, 0.16);
        padding-top: 0.7rem;
    }

    /* Titres de section */
    .section-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #0F172A;
        margin: 1.1rem 0 0.25rem 0;
    }
    .section-caption {
        font-size: 0.86rem;
        color: #64748B;
        margin: 0 0 0.85rem 0;
    }

    /* Cartes KPI */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1rem 1.15rem;
        height: 100%;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
    .kpi-accent-navy   { border-top: 3px solid #1E3A8A; }
    .kpi-accent-teal   { border-top: 3px solid #0D9488; }
    .kpi-accent-amber  { border-top: 3px solid #D97706; }
    .kpi-accent-slate  { border-top: 3px solid #64748B; }
    .kpi-accent-rose   { border-top: 3px solid #E11D48; }
    .kpi-label {
        font-size: 0.74rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        color: #64748B;
        margin-bottom: 0.35rem;
    }
    .kpi-value {
        font-size: 1.62rem;
        font-weight: 700;
        color: #0F172A;
        line-height: 1.15;
        font-variant-numeric: tabular-nums;
    }
    .kpi-sub {
        font-size: 0.8rem;
        color: #475569;
        margin-top: 0.3rem;
    }

    /* Panneaux et badges */
    .panel-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.9rem;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
    }
    .badge {
        display: inline-block;
        padding: 0.18rem 0.58rem;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 600;
        background: #EFF6FF;
        color: #1E3A8A;
        border: 1px solid #BFDBFE;
        margin-right: 0.35rem;
    }
    .badge-teal {
        background: #F0FDFA;
        color: #0F766E;
        border-color: #99F6E4;
    }
    .badge-amber {
        background: #FFFBEB;
        color: #B45309;
        border-color: #FDE68A;
    }
    .readonly-pill {
        background: #F0FDF4;
        border: 1px solid #BBF7D0;
        color: #166534;
        border-radius: 8px;
        padding: 0.45rem 0.7rem;
        font-size: 0.76rem;
        font-weight: 600;
        margin-top: 0.6rem;
    }
    .legend-dot {
        display: inline-block;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        margin-right: 5px;
        vertical-align: middle;
    }
    .sidebar-brand {
        font-size: 1.05rem;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 0.15rem;
    }
    .sidebar-sub {
        font-size: 0.76rem;
        color: #64748B;
        margin-bottom: 0.8rem;
    }
    .finding-item {
        background: #F8FAFC;
        border-left: 3px solid #1E3A8A;
        padding: 0.55rem 0.85rem;
        border-radius: 0 8px 8px 0;
        margin-bottom: 0.45rem;
        font-size: 0.88rem;
        color: #1E293B;
    }
    .step-box {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 3px solid #1E3A8A;
        border-radius: 10px;
        padding: 0.8rem 0.9rem;
        text-align: center;
        height: 100%;
    }
    .step-num {
        font-size: 0.7rem;
        font-weight: 700;
        color: #1E3A8A;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }
    .step-name {
        font-size: 0.92rem;
        font-weight: 700;
        color: #0F172A;
        margin: 0.2rem 0;
    }
    .step-desc {
        font-size: 0.76rem;
        color: #64748B;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Composants réutilisables & mise en forme Plotly
# ---------------------------------------------------------------------------
def kpi_card(label: str, value: str, sub: str = "", accent: str = "navy") -> None:
    st.markdown(
        f"""
        <div class="kpi-card kpi-accent-{accent}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(title: str, caption: str = "") -> None:
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if caption:
        st.markdown(f'<div class="section-caption">{caption}</div>', unsafe_allow_html=True)


def style_plotly(fig: go.Figure, height: int = 380, legend_top: bool = True) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#1E293B"),
        margin=dict(l=42, r=20, t=42, b=42),
        hoverlabel=dict(bgcolor="#0F172A", font_color="#FFFFFF", font_size=12),
    )
    if legend_top:
        fig.update_layout(
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1,
                title_text="",
            )
        )
    fig.update_xaxes(showgrid=False, linecolor="#CBD5E1")
    fig.update_yaxes(gridcolor="#E2E8F0", linecolor="#CBD5E1", zerolinecolor="#CBD5E1")
    return fig


def color_map_labels() -> dict[str, str]:
    return {du.METHOD_LABELS[m]: du.METHOD_COLORS[m] for m in du.METHOD_ORDER}


def method_order_labels() -> list[str]:
    return [du.METHOD_LABELS[m] for m in du.METHOD_ORDER]


# ---------------------------------------------------------------------------
# Chargement des résultats sauvegardés
# ---------------------------------------------------------------------------
df_seq = du.load_sequence_results()
df_cat = du.load_category_results()
df_alerts = du.load_alert_screenshots()
seq_order = du.get_sequence_order(df_seq)
seq_index_map = {pair: idx for idx, pair in enumerate(seq_order)}

if df_seq.empty:
    st.error(
        "Le fichier `results/resultats_par_sequence.csv` est introuvable ou vide. "
        "Veuillez vérifier que le dossier `results/` pré-calculé est présent à la racine du projet."
    )
    st.stop()

all_categories = sorted(df_seq["Categorie"].unique().tolist())

# ---------------------------------------------------------------------------
# Barre latérale : navigation & filtres interactifs
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="sidebar-brand">Analyse de mouvement CDNet</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sidebar-sub">Université Mohammed V · Rabat<br>Master IT–IA · Traitement de la vidéo</div>',
        unsafe_allow_html=True,
    )

    page = st.radio(
        "Navigation",
        [
            "Vue d'ensemble",
            "Résultats visuels",
            "Comparaison des méthodes",
            "Analyse des alertes",
            "Méthodologie & limites",
        ],
        index=0,
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown("**Filtres interactifs**")

    selected_category = st.selectbox(
        "Catégorie CDNet",
        options=all_categories,
        format_func=du.category_label,
        index=0,
        help="Choisir une catégorie du jeu de données CDNet.",
    )

    cat_sequences = sorted(df_seq.loc[df_seq["Categorie"] == selected_category, "sequence"].unique().tolist())
    selected_sequence = st.selectbox(
        "Séquence vidéo",
        options=cat_sequences,
        index=0,
        help="Séquences appartenant à la catégorie sélectionnée.",
    )

    available_methods = [m for m in du.METHOD_ORDER if m in df_seq["methode"].unique()]
    default_method_idx = available_methods.index("knn") if "knn" in available_methods else 0
    selected_method = st.selectbox(
        "Méthode de détection",
        options=available_methods,
        format_func=du.method_label,
        index=default_method_idx,
        help="Sélectionner la méthode de détection à inspecter.",
    )

    st.divider()
    st.markdown(
        f"""
        <div style="font-size:0.78rem;color:#475569;line-height:1.55;">
            <b>Jeu de données :</b> CDNet (31 séquences · 6 catégories)<br>
            <b>Protocole :</b> {du.WARMUP} images d'init. + {du.MAX_EVAL_FRAMES} évaluées/séquence<br>
            <b>Règle d'alerte :</b> &gt; {du.SEUIL_RATIO*100:.1f} % pixels sur {du.N_CONSECUTIF} images<br>
            <b>Captures d'alerte :</b> {du.method_label(du.METHODE_ALERTE)} ({len(df_alerts)} enregistrées)
        </div>
        <div class="readonly-pill">✓ Résultats enregistrés uniquement — aucun recalcul</div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# PAGE 1 : VUE D'ENSEMBLE
# ---------------------------------------------------------------------------
if page == "Vue d'ensemble":
    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-eyebrow">Université Mohammed V · Faculté des sciences Rabat · Master Informatique &amp; IA appliquée</div>
            <div class="hero-title">Détection de mouvement par soustraction de fond sur CDNet</div>
            <div class="hero-subtitle">
                Étude comparative interactive de quatre méthodes : <b>Différence d'images</b>, <b>Moyenne glissante</b>,
                <b>MOG2</b> et <b>KNN</b>, évaluées sur 31 séquences réparties en 6 catégories CDNet,
                avec post-traitement morphologique et système d'alerte par persistance temporelle.
            </div>
            <div class="hero-meta">
                <span><b>Présenté par :</b> OUAMI Jamila · EL HOUARI Imane · IBNOUDOUKKALI Fatima Zahra</span>
                <span><b>Encadré par :</b> Pr. MEKOUAR Soufiana</span>
                <span><b>Année universitaire :</b> 2026–2027</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    method_means = df_seq.groupby("methode")[["precision", "rappel", "F1", "FPR", "ms_par_image"]].mean()
    best_method_code = method_means["F1"].idxmax()
    fastest_method_code = method_means["ms_par_image"].idxmin()
    n_categories = df_seq["Categorie"].nunique()
    n_sequences = df_seq["seq_id"].nunique()
    cat_winners = (
        df_seq.groupby(["Categorie", "methode"])["F1"].mean().unstack().idxmax(axis=1).value_counts().to_dict()
    )
    best_wins = cat_winners.get(best_method_code, 0)

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        kpi_card(
            "Meilleure méthode globale",
            du.method_label(best_method_code),
            f"1re dans {best_wins}/{n_categories} catégories",
            accent="navy",
        )
    with c2:
        kpi_card(
            "Meilleure F-mesure moyenne",
            f"{method_means.loc[best_method_code, 'F1']:.3f}",
            f"P : {method_means.loc[best_method_code, 'precision']:.3f} · R : {method_means.loc[best_method_code, 'rappel']:.3f}",
            accent="navy",
        )
    with c3:
        kpi_card(
            "Méthode la plus rapide",
            du.method_label(fastest_method_code),
            f"{method_means.loc[fastest_method_code, 'ms_par_image']:.1f} ms/img (~{1000/method_means.loc[fastest_method_code, 'ms_par_image']:.0f} FPS)",
            accent="amber",
        )
    with c4:
        kpi_card(
            "Couverture du dataset",
            f"{n_sequences} séq.",
            f"{n_categories} catégories · {n_sequences * len(available_methods)} évaluations",
            accent="teal",
        )
    with c5:
        kpi_card(
            "Captures d'alerte",
            f"{len(df_alerts)}",
            f"Déclenchements {du.method_label(du.METHODE_ALERTE)} ({df_alerts['seq_id'].nunique()} séq.)",
            accent="rose",
        )

    st.write("")
    left, right = st.columns([1.45, 1])

    with left:
        section_header(
            "F-mesure (F1) par catégorie et par méthode",
            "Moyenne des séquences pour chaque catégorie CDNet (survolez pour les valeurs exactes).",
        )
        cat_plot_df = df_seq.groupby(["Categorie", "category_label", "methode", "method_label"], as_index=False)["F1"].mean()
        fig_f1 = px.bar(
            cat_plot_df,
            x="category_label",
            y="F1",
            color="method_label",
            barmode="group",
            color_discrete_map=color_map_labels(),
            category_orders={"method_label": method_order_labels()},
            labels={"category_label": "", "F1": "F-mesure moyenne", "method_label": "Méthode"},
            text_auto=".2f",
        )
        fig_f1.update_traces(textposition="outside", textfont_size=10, cliponaxis=False)
        fig_f1.update_yaxes(range=[0, 1.04])
        style_plotly(fig_f1, height=390)
        st.plotly_chart(fig_f1, width="stretch")

    with right:
        section_header(
            "Classement global des méthodes",
            "Moyennes calculées sur l'ensemble des 31 séquences évaluées.",
        )
        rank_df = method_means.reindex(du.METHOD_ORDER).reset_index()
        rank_df["Méthode"] = rank_df["methode"].map(du.METHOD_LABELS)
        rank_df = rank_df.sort_values("F1", ascending=True)
        fig_rank = px.bar(
            rank_df,
            x="F1",
            y="Méthode",
            orientation="h",
            color="Méthode",
            color_discrete_map=color_map_labels(),
            text=rank_df["F1"].map(lambda v: f"{v:.3f}"),
            labels={"F1": "F-mesure moyenne", "Méthode": ""},
        )
        fig_rank.update_traces(textposition="outside", showlegend=False)
        fig_rank.update_xaxes(range=[0, 0.78])
        style_plotly(fig_rank, height=235, legend_top=False)
        st.plotly_chart(fig_rank, width="stretch")

        display_rank = rank_df.sort_values("F1", ascending=False)[
            ["Méthode", "precision", "rappel", "F1", "FPR", "ms_par_image"]
        ].rename(
            columns={
                "precision": "Précision",
                "rappel": "Rappel",
                "FPR": "FPR",
                "ms_par_image": "ms/img",
            }
        )
        st.dataframe(
            display_rank.style.format(
                {"Précision": "{:.3f}", "Rappel": "{:.3f}", "F1": "{:.3f}", "FPR": "{:.4f}", "ms/img": "{:.1f}"}
            ),
            hide_index=True,
            width="stretch",
        )

    f_col, s_col = st.columns([1.45, 1])
    with f_col:
        section_header(
            "Principaux enseignements des résultats sauvegardés",
            "Synthèse calculée directement à partir de `resultats_par_sequence.csv`.",
        )
        for finding in du.compute_key_findings(df_seq):
            st.markdown(f'<div class="finding-item">{finding}</div>', unsafe_allow_html=True)

    with s_col:
        section_header(
            "Compromis précision / rapidité",
            "L'idéal se situe en haut à gauche (F1 élevé et temps faible).",
        )
        trade_df = method_means.reindex(du.METHOD_ORDER).reset_index()
        trade_df["Méthode"] = trade_df["methode"].map(du.METHOD_LABELS)
        fig_trade = px.scatter(
            trade_df,
            x="ms_par_image",
            y="F1",
            color="Méthode",
            size="rappel",
            size_max=28,
            color_discrete_map=color_map_labels(),
            text="Méthode",
            labels={"ms_par_image": "Temps de traitement (ms/image)", "F1": "F-mesure moyenne", "rappel": "Rappel"},
        )
        fig_trade.update_traces(textposition="top center", showlegend=False)
        fig_trade.update_xaxes(range=[10, 56])
        fig_trade.update_yaxes(range=[0.05, 0.72])
        style_plotly(fig_trade, height=280, legend_top=False)
        st.plotly_chart(fig_trade, width="stretch")

    section_header(
        "Synthèse par catégorie (F-mesure moyenne)",
        "Les meilleurs scores de chaque catégorie ressortent en bleu soutenu.",
    )
    pivot_f1 = df_seq.pivot_table(index="category_label", columns="method_label", values="F1")[method_order_labels()]
    pivot_f1.index.name = "Catégorie"
    pivot_f1["Meilleure méthode"] = pivot_f1.idxmax(axis=1)
    pivot_f1["Meilleur F1"] = pivot_f1[method_order_labels()].max(axis=1)
    st.dataframe(
        pivot_f1.style.format({m: "{:.3f}" for m in method_order_labels()} | {"Meilleur F1": "{:.3f}"})
        .background_gradient(subset=method_order_labels(), cmap="Blues", vmin=0.0, vmax=0.9),
        width="stretch",
    )


# ---------------------------------------------------------------------------
# PAGE 2 : RÉSULTATS VISUELS
# ---------------------------------------------------------------------------
elif page == "Résultats visuels":
    seq_key = (selected_category, selected_sequence)
    seq_idx = seq_index_map.get(seq_key, -1)
    frame_info = du.get_sequence_frame_info(selected_category, selected_sequence)
    mid_frame = frame_info.get("mid_frame")

    seq_df = df_seq[(df_seq["Categorie"] == selected_category) & (df_seq["sequence"] == selected_sequence)].copy()
    best_row = seq_df.loc[seq_df["F1"].idxmax()]
    best_method_code = best_row["methode"]
    sel_row = seq_df[seq_df["methode"] == selected_method].iloc[0]

    st.markdown(
        f"""
        <div class="panel-card">
            <span class="badge">{du.category_label(selected_category)}</span>
            <span class="badge badge-teal">{selected_sequence}</span>
            <span class="badge badge-amber">Image évaluée n° {mid_frame if mid_frame is not None else 'N/D'}</span>
            <h2 style="margin:0.45rem 0 0.2rem 0;font-size:1.45rem;color:#0F172A;">
                Inspection visuelle — {du.method_label(selected_method)}
            </h2>
            <p style="margin:0;font-size:0.86rem;color:#475569;">
                {du.CATEGORY_DESC.get(selected_category, '')}
                &nbsp;·&nbsp; Fenêtre évaluée : images <b>{frame_info.get('eval_start')}–{frame_info.get('eval_end')}</b>
                ({frame_info.get('eval_count', 0)} images après {du.WARMUP} images d'initialisation).
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    m1, m2, m3, m4, m5 = st.columns(5)
    with m1:
        delta_f1 = sel_row["F1"] - best_row["F1"]
        sub_txt = (
            "Meilleure méthode sur cette séquence"
            if selected_method == best_method_code
            else f"{delta_f1:+.3f} vs {du.method_label(best_method_code)}"
        )
        kpi_card("F-mesure (F1)", f"{sel_row['F1']:.3f}", sub_txt, accent="navy")
    with m2:
        kpi_card("Précision", f"{sel_row['precision']:.3f}", "VP / (VP + FP)", accent="teal")
    with m3:
        kpi_card("Rappel", f"{sel_row['rappel']:.3f}", "VP / (VP + FN)", accent="teal")
    with m4:
        kpi_card("Taux de faux positifs", f"{sel_row['FPR']:.4f}", "FP / (FP + VN)", accent="amber")
    with m5:
        kpi_card("Temps de traitement", f"{sel_row['ms_par_image']:.1f} ms", f"~{1000/max(sel_row['ms_par_image'], 0.1):.1f} FPS", accent="slate")

    mask_panels = du.get_saved_mask_panels(seq_idx, len(seq_order))
    overlay_img = du.get_saved_error_overlay(seq_idx, len(seq_order))
    orig_img = du.load_image_cached(frame_info["mid_input_path"]) if frame_info.get("mid_input_path") else None

    st.write("")
    section_header(
        "Comparaison visuelle principale (résultats sauvegardés)",
        f"Affichage de l'image centrale exacte (n° {mid_frame}) capturée pendant l'évaluation du notebook.",
    )

    col_orig, col_gt, col_pred, col_err = st.columns(4)
    with col_orig:
        st.markdown("**1. Image originale**")
        if orig_img is not None:
            st.image(orig_img, caption=f"Image d'entrée n° {mid_frame}", width="stretch")
        else:
            st.info("Image originale introuvable dans `dataset/`.")

    with col_gt:
        st.markdown("**2. Vérité terrain (GT)**")
        if mask_panels and "gt" in mask_panels:
            st.image(mask_panels["gt"], caption="GT sauvegardée (blanc = mouvement, gris = ombre / ROI)", width="stretch")
        elif frame_info.get("mid_gt_path"):
            gt_raw = du.load_image_cached(frame_info["mid_gt_path"])
            if gt_raw is not None:
                st.image(gt_raw, caption=f"Masque GT n° {mid_frame}", width="stretch")
        else:
            st.info("Masque de vérité terrain indisponible.")

    with col_pred:
        st.markdown(f"**3. Masque prédit — {du.method_label(selected_method)}**")
        if mask_panels and selected_method in mask_panels:
            st.image(
                mask_panels[selected_method],
                caption="Masque post-traité sauvegardé (visu_masques.png)",
                width="stretch",
            )
        else:
            st.warning("Masque prédit sauvegardé indisponible pour cette séquence.")

    with col_err:
        st.markdown(f"**4. Carte d'erreurs ({du.method_label(best_method_code)})**")
        if overlay_img is not None:
            st.image(
                overlay_img,
                caption=f"Superposition sauvegardée : {du.method_label(best_method_code)} (overlay_erreurs.png)",
                width="stretch",
            )
            st.markdown(
                """
                <div style="font-size:0.76rem;color:#475569;margin-top:-0.35rem;">
                    <span class="legend-dot" style="background:#00FF00;border:1px solid #166534;"></span><b>VP (TP)</b>&nbsp;&nbsp;
                    <span class="legend-dot" style="background:#FF0000;"></span><b>FP</b>&nbsp;&nbsp;
                    <span class="legend-dot" style="background:#0050FF;"></span><b>FN</b>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.warning("Carte d'erreurs sauvegardée indisponible pour cette séquence.")

    if selected_method != best_method_code:
        st.info(
            f"Remarque : le notebook a sauvegardé la superposition d'erreurs (TP / FP / FN) uniquement pour la "
            f"**meilleure méthode** de chaque séquence (**{du.method_label(best_method_code)}** pour `{selected_sequence}`, "
            f"F1 = {best_row['F1']:.3f}). Afin de ne rien recalculer ni inventer, le panneau 4 affiche cette image "
            f"d'origine telle quelle, tandis que le panneau 3 affiche le masque sauvegardé de **{du.method_label(selected_method)}**."
        )

    section_header(
        "Comparaison côte à côte des 4 méthodes",
        f"Masques prédits extraits de `results/figures/visu_masques.png` pour `{selected_category}/{selected_sequence}` (image n° {mid_frame}).",
    )
    if mask_panels:
        cols5 = st.columns(5)
        order_items = [("gt", "Vérité terrain")] + [(m, du.method_label(m)) for m in du.METHOD_ORDER]
        for col, (key, title) in zip(cols5, order_items):
            with col:
                if key == "gt":
                    subtitle = "Référence"
                else:
                    r = seq_df[seq_df["methode"] == key].iloc[0]
                    star = " ★" if key == best_method_code else ""
                    subtitle = f"F1 : {r['F1']:.3f}{star}"
                st.image(mask_panels[key], caption=f"{title} — {subtitle}", width="stretch")
    else:
        st.warning("Impossible de découper `results/figures/visu_masques.png`.")

    c_chart, c_tbl = st.columns([1.2, 1])
    with c_chart:
        section_header(f"Comparaison des métriques sur {selected_sequence}", "Scores sauvegardés des 4 méthodes pour cette séquence.")
        seq_melt = seq_df.melt(
            id_vars=["method_label"],
            value_vars=["precision", "rappel", "F1"],
            var_name="Métrique",
            value_name="Score",
        )
        seq_melt["Métrique"] = seq_melt["Métrique"].map({"precision": "Précision", "rappel": "Rappel", "F1": "F-mesure (F1)"})
        fig_seq = px.bar(
            seq_melt,
            x="Métrique",
            y="Score",
            color="method_label",
            barmode="group",
            color_discrete_map=color_map_labels(),
            category_orders={"method_label": method_order_labels()},
            text_auto=".2f",
            labels={"Score": "Score", "Métrique": "", "method_label": "Méthode"},
        )
        fig_seq.update_yaxes(range=[0, 1.08])
        fig_seq.update_traces(textposition="outside", textfont_size=10, cliponaxis=False)
        style_plotly(fig_seq, height=310)
        st.plotly_chart(fig_seq, width="stretch")

    with c_tbl:
        section_header("Tableau des résultats de la séquence", "Valeurs exactes de `resultats_par_sequence.csv`.")
        seq_disp = seq_df[["method_label", "precision", "rappel", "F1", "FPR", "ms_par_image"]].rename(
            columns={
                "method_label": "Méthode",
                "precision": "Précision",
                "rappel": "Rappel",
                "ms_par_image": "ms/img",
            }
        )
        st.dataframe(
            seq_disp.style.format(
                {"Précision": "{:.3f}", "Rappel": "{:.3f}", "F1": "{:.3f}", "FPR": "{:.4f}", "ms/img": "{:.1f}"}
            ),
            hide_index=True,
            width="stretch",
        )

    section_header(
        "Comparaison avant / après post-traitement",
        "Ouverture morphologique (3×3) → fermeture (7×7) → filtre d'aire (≥ 60 px) → boîtes englobantes.",
    )
    if du.FIG_PIPELINE.exists():
        if (selected_category, selected_sequence) == du.PIPELINE_SEQUENCE:
            st.image(
                str(du.FIG_PIPELINE),
                caption=f"Pipeline de post-traitement sauvegardé pour {du.PIPELINE_FRAME_INFO}",
                width="stretch",
            )
        else:
            st.info(
                f"La figure avant/après post-traitement sauvegardée (`pipeline_postraitement.png`) a été générée "
                f"uniquement pour **{du.PIPELINE_FRAME_INFO}**. Aucune figure étape par étape n'est enregistrée "
                f"pour `{selected_category}/{selected_sequence}`."
            )
            with st.expander(f"Afficher l'exemple sauvegardé du pipeline ({du.PIPELINE_FRAME_INFO})"):
                st.image(str(du.FIG_PIPELINE), caption=du.PIPELINE_FRAME_INFO, width="stretch")
    else:
        st.warning("`results/figures/pipeline_postraitement.png` est introuvable.")


# ---------------------------------------------------------------------------
# PAGE 3 : COMPARAISON DES MÉTHODES
# ---------------------------------------------------------------------------
elif page == "Comparaison des méthodes":
    st.markdown(
        """
        <div class="panel-card">
            <h2 style="margin:0 0 0.25rem 0;font-size:1.5rem;color:#0F172A;">Comparaison quantitative des méthodes</h2>
            <p style="margin:0;font-size:0.88rem;color:#475569;">
                Comparaison interactive de <b>Différence d'images</b>, <b>Moyenne glissante</b>, <b>MOG2</b> et <b>KNN</b>
                par catégorie CDNet et par séquence à partir des métriques sauvegardées.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    ctrl1, ctrl2, ctrl3 = st.columns([1.4, 1, 1])
    with ctrl1:
        scope_cats = st.multiselect(
            "Catégories à inclure",
            options=all_categories,
            default=all_categories,
            format_func=du.category_label,
        )
    with ctrl2:
        metric_choice = st.selectbox(
            "Métrique principale",
            options=["F1", "precision", "rappel", "FPR", "ms_par_image"],
            format_func=lambda k: du.METRIC_LABELS[k],
            index=0,
        )
    with ctrl3:
        agg_mode = st.radio("Niveau d'analyse", ["Par catégorie", "Par séquence"], horizontal=True)

    if not scope_cats:
        st.warning("Sélectionnez au moins une catégorie CDNet pour afficher la comparaison.")
        st.stop()

    filt = df_seq[df_seq["Categorie"].isin(scope_cats)].copy()
    means = filt.groupby("methode")[["precision", "rappel", "F1", "FPR", "ms_par_image"]].mean()

    card_cols = st.columns(4)
    accents = {"diff_images": "slate", "moyenne_glissante": "amber", "mog2": "teal", "knn": "navy"}
    for col, m in zip(card_cols, du.METHOD_ORDER):
        if m not in means.index:
            continue
        with col:
            val = means.loc[m, metric_choice]
            fmt = f"{val:.1f} ms" if metric_choice == "ms_par_image" else (f"{val:.4f}" if metric_choice == "FPR" else f"{val:.3f}")
            kpi_card(
                du.method_label(m),
                fmt,
                f"F1 : {means.loc[m, 'F1']:.3f} · P : {means.loc[m, 'precision']:.3f} · R : {means.loc[m, 'rappel']:.3f}",
                accent=accents[m],
            )

    st.write("")
    if agg_mode == "Par catégorie":
        section_header(
            f"{du.METRIC_LABELS[metric_choice]} par catégorie",
            "Moyenne des séquences pour chaque catégorie sélectionnée.",
        )
        grp = filt.groupby(["Categorie", "category_label", "methode", "method_label"], as_index=False)[metric_choice].mean()
        fig_main = px.bar(
            grp,
            x="category_label",
            y=metric_choice,
            color="method_label",
            barmode="group",
            color_discrete_map=color_map_labels(),
            category_orders={"method_label": method_order_labels()},
            labels={"category_label": "", metric_choice: du.METRIC_LABELS[metric_choice], "method_label": "Méthode"},
            text_auto=".1f" if metric_choice == "ms_par_image" else (".3f" if metric_choice == "FPR" else ".2f"),
        )
        if metric_choice in {"F1", "precision", "rappel"}:
            fig_main.update_yaxes(range=[0, 1.06])
        fig_main.update_traces(textposition="outside", textfont_size=10, cliponaxis=False)
        style_plotly(fig_main, height=400)
        st.plotly_chart(fig_main, width="stretch")
    else:
        cat_for_seq = st.selectbox(
            "Filtrer le graphique par catégorie",
            options=["Toutes"] + scope_cats,
            format_func=lambda k: "Toutes les catégories sélectionnées" if k == "Toutes" else du.category_label(k),
        )
        seq_plot = filt if cat_for_seq == "Toutes" else filt[filt["Categorie"] == cat_for_seq]
        seq_plot = seq_plot.sort_values(["Categorie", "sequence"])
        section_header(
            f"{du.METRIC_LABELS[metric_choice]} par séquence",
            f"{seq_plot['seq_id'].nunique()} séquence(s) affichée(s).",
        )
        fig_seq_all = px.bar(
            seq_plot,
            x="sequence",
            y=metric_choice,
            color="method_label",
            barmode="group",
            color_discrete_map=color_map_labels(),
            category_orders={"method_label": method_order_labels()},
            hover_data=["category_label", "F1", "precision", "rappel", "FPR", "ms_par_image"],
            labels={"sequence": "", metric_choice: du.METRIC_LABELS[metric_choice], "method_label": "Méthode"},
        )
        fig_seq_all.update_xaxes(tickangle=-35)
        if metric_choice in {"F1", "precision", "rappel"}:
            fig_seq_all.update_yaxes(range=[0, 1.06])
        style_plotly(fig_seq_all, height=430)
        st.plotly_chart(fig_seq_all, width="stretch")

    r_col, s_col = st.columns(2)
    with r_col:
        section_header(
            "Profil multi-métriques des méthodes",
            "Plus grand = meilleur sur tous les axes (Spécificité = 1 − FPR ; Rapidité normalisée).",
        )
        max_ms = max(float(means["ms_par_image"].max()), 1e-6)
        radar_cats = ["Précision", "Rappel", "F-mesure (F1)", "1 − FPR", "Indice rapidité"]
        fig_radar = go.Figure()
        for m in du.METHOD_ORDER:
            if m not in means.index:
                continue
            vals = [
                means.loc[m, "precision"],
                means.loc[m, "rappel"],
                means.loc[m, "F1"],
                1.0 - means.loc[m, "FPR"],
                1.0 - (means.loc[m, "ms_par_image"] / (max_ms * 1.15)),
            ]
            fig_radar.add_trace(
                go.Scatterpolar(
                    r=vals + [vals[0]],
                    theta=radar_cats + [radar_cats[0]],
                    fill="toself",
                    name=du.method_label(m),
                    line=dict(color=du.METHOD_COLORS[m], width=2.2),
                    opacity=0.65,
                )
            )
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 1], gridcolor="#E2E8F0")),
            height=390,
            paper_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h", yanchor="bottom", y=1.06, xanchor="center", x=0.5),
            margin=dict(l=45, r=45, t=55, b=35),
        )
        st.plotly_chart(fig_radar, width="stretch")

    with s_col:
        section_header(
            "Temps de traitement vs F-mesure (toutes les séquences)",
            "Chaque point représente une séquence évaluée par une méthode.",
        )
        fig_scat = px.scatter(
            filt,
            x="ms_par_image",
            y="F1",
            color="method_label",
            symbol="category_label",
            color_discrete_map=color_map_labels(),
            category_orders={"method_label": method_order_labels()},
            hover_name="seq_id",
            hover_data={"precision": ":.3f", "rappel": ":.3f", "FPR": ":.4f", "ms_par_image": ":.1f"},
            labels={
                "ms_par_image": "Temps de traitement (ms/image)",
                "F1": "F-mesure (F1)",
                "method_label": "Méthode",
                "category_label": "Catégorie",
            },
        )
        fig_scat.update_yaxes(range=[-0.04, 1.06])
        style_plotly(fig_scat, height=390, legend_top=False)
        fig_scat.update_layout(legend=dict(font=dict(size=10)))
        st.plotly_chart(fig_scat, width="stretch")

    section_header(
        f"Carte de chaleur — {du.METRIC_LABELS[metric_choice]} par séquence",
        "Permet d'identifier immédiatement les points forts et les cas d'échec en présentation.",
    )
    heat_df = filt.pivot_table(index="seq_id", columns="method_label", values=metric_choice)[method_order_labels()]
    color_scale = "YlOrRd" if metric_choice in {"FPR", "ms_par_image"} else "Blues"
    fig_heat = px.imshow(
        heat_df,
        color_continuous_scale=color_scale,
        aspect="auto",
        text_auto=".1f" if metric_choice == "ms_par_image" else (".3f" if metric_choice == "FPR" else ".2f"),
        labels=dict(x="Méthode", y="Séquence", color=du.METRIC_LABELS[metric_choice]),
    )
    fig_heat.update_layout(
        height=max(420, 22 * len(heat_df) + 80),
        margin=dict(l=20, r=20, t=25, b=35),
        paper_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig_heat, width="stretch")

    section_header(
        f"Distribution et variabilité ({du.METRIC_LABELS[metric_choice]})",
        "La dispersion entre séquences illustre la robustesse de chaque méthode face aux scènes difficiles.",
    )
    fig_box = px.box(
        filt,
        x="method_label",
        y=metric_choice,
        color="method_label",
        points="all",
        color_discrete_map=color_map_labels(),
        category_orders={"method_label": method_order_labels()},
        hover_name="seq_id",
        labels={"method_label": "", metric_choice: du.METRIC_LABELS[metric_choice]},
    )
    fig_box.update_layout(showlegend=False)
    style_plotly(fig_box, height=340, legend_top=False)
    st.plotly_chart(fig_box, width="stretch")

    with st.expander("Explorer le tableau complet des données filtrées"):
        show_cols = ["Categorie", "sequence", "method_label", "precision", "rappel", "F1", "FPR", "ms_par_image"]
        tbl = filt[show_cols].rename(
            columns={
                "Categorie": "Catégorie",
                "sequence": "Séquence",
                "method_label": "Méthode",
                "precision": "Précision",
                "rappel": "Rappel",
                "ms_par_image": "ms/img",
            }
        )
        st.dataframe(
            tbl.style.format({"Précision": "{:.3f}", "Rappel": "{:.3f}", "F1": "{:.3f}", "FPR": "{:.4f}", "ms/img": "{:.1f}"}),
            hide_index=True,
            width="stretch",
        )
        st.download_button(
            "Télécharger le CSV filtré",
            data=tbl.to_csv(index=False).encode("utf-8"),
            file_name="cdnet_comparaison_filtree.csv",
            mime="text/csv",
        )


# ---------------------------------------------------------------------------
# PAGE 4 : ANALYSE DES ALERTES
# ---------------------------------------------------------------------------
elif page == "Analyse des alertes":
    st.markdown(
        f"""
        <div class="panel-card">
            <h2 style="margin:0 0 0.25rem 0;font-size:1.5rem;color:#0F172A;">Analyse du système d'alerte</h2>
            <p style="margin:0;font-size:0.88rem;color:#475569;">
                Règle de déclenchement : l'alerte s'active si le ratio de pixels en mouvement dépasse
                <b>{du.SEUIL_RATIO*100:.1f} %</b> pendant <b>{du.N_CONSECUTIF} images consécutives</b>.
                Les événements sont appariés en 1-à-1 avec une tolérance de <b>±{du.TOLERANCE_EVT} images</b>.
                Les captures d'écran ont été enregistrées uniquement pour <b>{du.method_label(du.METHODE_ALERTE)}</b>.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    alert_means = df_seq.groupby("methode")[
        ["alerte_precision_img", "alerte_rappel_img", "evt_precision", "evt_rappel"]
    ].mean()
    alert_sums = df_seq.groupby("methode")[["evt_detectes", "evt_reels", "evt_matches"]].sum()
    total_real_events = int(alert_sums.loc[du.METHODE_ALERTE, "evt_reels"]) if du.METHODE_ALERTE in alert_sums.index else 0
    zero_event_seqs = (
        df_seq[df_seq["methode"] == du.METHODE_ALERTE]
        .query("evt_reels == 0")["seq_id"]
        .tolist()
    )

    best_fp_img = alert_means["alerte_precision_img"].idxmax()
    best_fr_img = alert_means["alerte_rappel_img"].idxmax()
    best_evt_p = alert_means["evt_precision"].idxmax()

    a1, a2, a3, a4 = st.columns(4)
    with a1:
        kpi_card(
            "Meilleure précision (image)",
            f"{alert_means.loc[best_fp_img, 'alerte_precision_img']:.3f}",
            du.method_label(best_fp_img),
            accent="teal",
        )
    with a2:
        kpi_card(
            "Meilleur rappel (image)",
            f"{alert_means.loc[best_fr_img, 'alerte_rappel_img']:.3f}",
            du.method_label(best_fr_img),
            accent="navy",
        )
    with a3:
        kpi_card(
            "Meilleure précision (événement)",
            f"{alert_means.loc[best_evt_p, 'evt_precision']:.3f}",
            f"{du.method_label(best_evt_p)} (rappel {alert_means.loc[best_evt_p, 'evt_rappel']:.3f})",
            accent="amber",
        )
    with a4:
        kpi_card(
            "Captures sauvegardées",
            f"{len(df_alerts)}",
            f"{total_real_events} événements réels · {len(zero_event_seqs)} séq. vides",
            accent="rose",
        )

    st.info(
        "**Disponibilité des données :** les **ratios de mouvement par image** et les **intervalles d'alerte exacts** "
        "`(début, fin)` ont été calculés en mémoire dans le notebook sans être exportés en CSV. "
        "Pour respecter fidèlement les résultats existants sans relancer la détection, cette page présente "
        "l'ensemble des métriques d'alerte sauvegardées ainsi que les **71 captures d'écran MOG2**."
    )

    c_ev1, c_ev2 = st.columns(2)
    with c_ev1:
        section_header(
            "Scores d'alerte : image par image vs par événement",
            "Moyenne de la précision et du rappel sur les 31 séquences.",
        )
        am = alert_means.reindex(du.METHOD_ORDER).reset_index()
        am["Méthode"] = am["methode"].map(du.METHOD_LABELS)
        am_long = am.melt(
            id_vars=["Méthode"],
            value_vars=["alerte_precision_img", "alerte_rappel_img", "evt_precision", "evt_rappel"],
            var_name="Métrique",
            value_name="Score",
        )
        am_long["Métrique"] = am_long["Métrique"].map(
            {
                "alerte_precision_img": "Précision (image)",
                "alerte_rappel_img": "Rappel (image)",
                "evt_precision": "Précision (événement)",
                "evt_rappel": "Rappel (événement)",
            }
        )
        fig_al = px.bar(
            am_long,
            x="Métrique",
            y="Score",
            color="Méthode",
            barmode="group",
            color_discrete_map=color_map_labels(),
            category_orders={"Méthode": method_order_labels()},
            text_auto=".2f",
            labels={"Métrique": "", "Score": "Score moyen"},
        )
        fig_al.update_yaxes(range=[0, 1.04])
        fig_al.update_traces(textposition="outside", textfont_size=10, cliponaxis=False)
        style_plotly(fig_al, height=370)
        st.plotly_chart(fig_al, width="stretch")

    with c_ev2:
        section_header(
            "Diagnostic de sur-détection (total des événements)",
            "Événements détectés vs appariés par rapport aux 41 événements réels.",
        )
        ev_sum_df = alert_sums.reindex(du.METHOD_ORDER).reset_index()
        ev_sum_df["Méthode"] = ev_sum_df["methode"].map(du.METHOD_LABELS)
        ev_long = ev_sum_df.melt(
            id_vars=["Méthode"],
            value_vars=["evt_detectes", "evt_matches"],
            var_name="Type",
            value_name="Nombre",
        )
        ev_long["Type"] = ev_long["Type"].map(
            {"evt_detectes": "Événements détectés", "evt_matches": "Événements appariés (VP)"}
        )
        fig_evt = px.bar(
            ev_long,
            x="Méthode",
            y="Nombre",
            color="Type",
            barmode="group",
            color_discrete_map={"Événements détectés": "#E11D48", "Événements appariés (VP)": "#0D9488"},
            text_auto=True,
            labels={"Méthode": "", "Nombre": "Nombre d'événements", "Type": ""},
        )
        fig_evt.add_hline(
            y=total_real_events,
            line_dash="dash",
            line_color="#1E3A8A",
            annotation_text=f"Événements réels (GT) = {total_real_events}",
            annotation_position="top right",
        )
        style_plotly(fig_evt, height=370)
        st.plotly_chart(fig_evt, width="stretch")

    section_header(
        "Galerie des captures d'alerte MOG2 sauvegardées",
        "Enregistrées automatiquement à la 5e image consécutive dépassant le seuil de 0,5 % de pixels en mouvement.",
    )

    g1, g2, g3 = st.columns([1.2, 1.2, 1])
    with g1:
        gal_cat = st.selectbox(
            "Filtrer les captures par catégorie",
            options=["Toutes"] + all_categories,
            index=(all_categories.index(selected_category) + 1) if selected_category in all_categories else 0,
            format_func=lambda k: "Toutes les catégories" if k == "Toutes" else du.category_label(k),
        )
    with g2:
        if gal_cat == "Toutes":
            gal_seq_opts = ["Toutes"] + sorted(df_seq["seq_id"].unique().tolist())
            gal_seq = st.selectbox("Filtrer les captures par séquence", options=gal_seq_opts, index=0)
        else:
            cat_seqs_full = sorted(df_seq[df_seq["Categorie"] == gal_cat]["seq_id"].unique().tolist())
            default_seq_full = f"{gal_cat}/{selected_sequence}"
            gal_seq = st.selectbox(
                "Filtrer les captures par séquence",
                options=["Toutes"] + cat_seqs_full,
                index=(cat_seqs_full.index(default_seq_full) + 1) if default_seq_full in cat_seqs_full else 0,
            )
    with g3:
        max_cols = st.slider("Images par ligne", min_value=2, max_value=5, value=3)

    shots = df_alerts.copy()
    if gal_cat != "Toutes":
        shots = shots[shots["Categorie"] == gal_cat]
    if gal_seq != "Toutes":
        shots = shots[shots["seq_id"] == gal_seq]

    if shots.empty:
        st.warning(
            f"Aucune capture d'alerte sauvegardée n'existe pour **{gal_seq}** "
            f"(MOG2 a détecté 0 événement d'alerte sur cette séquence — ex. `thermal/lakeSide`)."
        )
    else:
        st.caption(
            f"Affichage de **{len(shots)}** capture(s) d'alerte MOG2 sauvegardée(s). "
            "Les numéros d'image proviennent directement des noms de fichiers enregistrés."
        )
        if gal_seq != "Toutes":
            frames_str = ", ".join(f"n° {int(f)}" for f in shots["frame"].tolist())
            st.markdown(f"**Image(s) de déclenchement sauvegardée(s) :** {frames_str}")

        rows_of_shots = [shots.iloc[i : i + max_cols] for i in range(0, len(shots), max_cols)]
        for chunk in rows_of_shots:
            cols = st.columns(max_cols)
            for col, (_, row) in zip(cols, chunk.iterrows()):
                with col:
                    img = du.load_image_cached(row["path"])
                    if img is not None:
                        st.image(
                            img,
                            caption=f"{row['seq_id']} — image n° {row['frame']}",
                            width="stretch",
                        )

    with st.expander("Voir le détail des événements d'alerte par séquence (31 séquences)"):
        mog2_al = df_seq[df_seq["methode"] == du.METHODE_ALERTE][
            [
                "seq_id",
                "category_label",
                "evt_detectes",
                "evt_reels",
                "evt_matches",
                "alerte_precision_img",
                "alerte_rappel_img",
                "evt_precision",
                "evt_rappel",
            ]
        ].sort_values("evt_detectes", ascending=False)
        mog2_plot = mog2_al.rename(
            columns={"evt_detectes": "Événements détectés", "evt_reels": "Événements réels (GT)"}
        )
        fig_sc = px.bar(
            mog2_plot,
            x="seq_id",
            y=["Événements détectés", "Événements réels (GT)"],
            barmode="group",
            color_discrete_map={"Événements détectés": "#E11D48", "Événements réels (GT)": "#1E3A8A"},
            labels={"value": "Événements", "seq_id": "", "variable": ""},
        )
        fig_sc.update_xaxes(tickangle=-45)
        style_plotly(fig_sc, height=340)
        st.plotly_chart(fig_sc, width="stretch")

        mog2_disp = mog2_al.rename(
            columns={
                "seq_id": "Séquence",
                "category_label": "Catégorie",
                "evt_detectes": "Détectés",
                "evt_reels": "Réels",
                "evt_matches": "Appariés",
                "alerte_precision_img": "Préc. (img)",
                "alerte_rappel_img": "Rap. (img)",
                "evt_precision": "Préc. (évt)",
                "evt_rappel": "Rap. (évt)",
            }
        )
        st.dataframe(
            mog2_disp.style.format(
                {
                    "Préc. (img)": "{:.3f}",
                    "Rap. (img)": "{:.3f}",
                    "Préc. (évt)": "{:.3f}",
                    "Rap. (évt)": "{:.3f}",
                }
            ),
            hide_index=True,
            width="stretch",
        )


# ---------------------------------------------------------------------------
# PAGE 5 : MÉTHODOLOGIE & LIMITES
# ---------------------------------------------------------------------------
else:
    st.markdown(
        """
        <div class="panel-card">
            <h2 style="margin:0 0 0.25rem 0;font-size:1.5rem;color:#0F172A;">Méthodologie, figures sauvegardées &amp; limites</h2>
            <p style="margin:0;font-size:0.88rem;color:#475569;">
                Fiche de synthèse conçue pour accompagner votre soutenance universitaire de 15 minutes.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    section_header(
        "Chaîne de traitement expérimentale",
        "Pipeline complet exécuté dans `Projet_detection_mouvement_multi.ipynb`.",
    )
    steps = [
        ("Étape 1", "Lecture des données", "31 séquences CDNet · 6 catégories · temporalROI.txt"),
        ("Étape 2", "Initialisation", f"{du.WARMUP} images précédentes pour apprendre le fond"),
        ("Étape 3", "Détection (×4)", "Diff. images · Moy. glissante · MOG2 · KNN (ombre rejetée)"),
        ("Étape 4", "Post-traitement", "Ouverture (3×3) → Fermeture (7×7) → Aire ≥ 60 px"),
        ("Étape 5", "Évaluation", f"{du.MAX_EVAL_FRAMES} images/séq. · labels GT 85 & 170 ignorés"),
        ("Étape 6", "Règle d'alerte", f"> {du.SEUIL_RATIO*100:.1f} % sur {du.N_CONSECUTIF} images · tolérance ±{du.TOLERANCE_EVT} img"),
    ]
    scols = st.columns(len(steps))
    for col, (num, name, desc) in zip(scols, steps):
        with col:
            st.markdown(
                f"""
                <div class="step-box">
                    <div class="step-num">{num}</div>
                    <div class="step-name">{name}</div>
                    <div class="step-desc">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.write("")
    m_left, m_right = st.columns(2)
    with m_left:
        section_header("Méthodes évaluées")
        for m in du.METHOD_ORDER:
            st.markdown(
                f'<div class="finding-item" style="border-left-color:{du.METHOD_COLORS[m]};">'
                f'<b>{du.method_label(m)}</b><br><span style="color:#475569;font-size:0.83rem;">{du.METHOD_SHORT_DESC[m]}</span></div>',
                unsafe_allow_html=True,
            )

    with m_right:
        section_header("Convention de la vérité terrain (CDNet)")
        gt_df = pd.DataFrame(
            [
                {"Valeur": 0, "Signification": "Fond statique", "Pris en compte ?": "Oui (négatif)"},
                {"Valeur": 50, "Signification": "Ombre portée", "Pris en compte ?": "Oui (négatif)"},
                {"Valeur": 85, "Signification": "Hors zone d'intérêt (ROI)", "Pris en compte ?": "Ignoré"},
                {"Valeur": 170, "Signification": "Mouvement inconnu", "Pris en compte ?": "Ignoré"},
                {"Valeur": 255, "Signification": "Mouvement réel", "Pris en compte ?": "Oui (positif)"},
            ]
        )
        st.dataframe(gt_df, hide_index=True, width="stretch")

        section_header("État des fichiers de résultats")
        status_items = du.artifact_status()
        status_df = pd.DataFrame(
            [{"Fichier / dossier": k, "Statut": "Disponible" if v else "Manquant"} for k, v in status_items.items()]
        )
        st.dataframe(status_df, hide_index=True, width="stretch")

    section_header(
        "Figures originales sauvegardées",
        "Exports PNG non modifiés produits directement par le notebook du projet.",
    )
    t1, t2, t3 = st.tabs(["F-mesure par catégorie", "Pipeline de post-traitement", "Grille masques & erreurs"])
    with t1:
        if du.FIG_F1_CAT.exists():
            st.image(str(du.FIG_F1_CAT), caption="results/f1_par_categorie.png", width="stretch")
        else:
            st.info("Fichier introuvable.")
    with t2:
        if du.FIG_PIPELINE.exists():
            st.image(
                str(du.FIG_PIPELINE),
                caption=f"results/figures/pipeline_postraitement.png ({du.PIPELINE_FRAME_INFO})",
                width="stretch",
            )
        else:
            st.info("Fichier introuvable.")
    with t3:
        st.caption(
            "Aperçu des figures composites complètes sauvegardées par le notebook "
            "(utilisez l'onglet **Résultats visuels** pour zoomer séquence par séquence)."
        )
        if du.FIG_OVERLAY.exists():
            st.image(
                str(du.FIG_OVERLAY),
                caption="results/figures/overlay_erreurs.png (les 31 séquences côte à côte)",
                width="stretch",
            )
        if du.FIG_MASKS.exists():
            with st.expander("Déplier la grille complète des masques (visu_masques.png — 31 lignes)"):
                st.image(str(du.FIG_MASKS), caption="results/figures/visu_masques.png", width="stretch")

    l1, l2 = st.columns(2)
    with l1:
        section_header("Limites identifiées")
        limits = [
            "**Caméra fixe obligatoire :** `cameraJitter` provoque un déplacement global du fond et de nombreux faux positifs.",
            "**Fonds dynamiques :** arbres agités, fontaines et vagues sont confondus avec du mouvement réel.",
            "**Ombres portées :** le rejet d'ombres d'OpenCV (`detectShadows=True`) aide mais reste imparfait.",
            "**Objets arrêtés :** les objets abandonnés ou immobiles sont progressivement absorbés par le fond (faux négatifs).",
            "**Matching d'événements et tolérance :** l'appariement glouton avec `TOLERANCE_EVT = 3` ne pondère ni la durée ni la gravité.",
            "**Échantillon évalué :** 300 images par séquence ; les conclusions portent sur la fenêtre évaluée.",
        ]
        for item in limits:
            st.markdown(f"- {item}")

    with l2:
        section_header("Pistes d'amélioration")
        ideas = [
            "**Compensation du mouvement de caméra** (homographie / stabilisation) avant soustraction de fond.",
            "**Appariement optimal des événements** (algorithme hongrois) à la place de l'approche gloutonne.",
            "**Réglage par catégorie** de `SEUIL_RATIO`, `N_CONSECUTIF` et `TOLERANCE_EVT` sur un jeu de validation.",
            "**Détection sémantique d'objets** (ex. YOLO) pour identifier *ce qui* est en mouvement.",
            "**Mise à jour sélective du fond** afin d'éviter d'apprendre les pixels mobiles.",
            "**Export CSV des journaux image par image** (ratios de mouvement et intervalles d'alerte) pour une analyse temporelle complète.",
        ]
        for item in ideas:
            st.markdown(f"- {item}")

    with st.expander("Inventaire complet du jeu de données évalué (31 séquences CDNet)"):
        inv = du.load_dataset_inventory(tuple(seq_order))
        st.dataframe(inv, hide_index=True, width="stretch")
