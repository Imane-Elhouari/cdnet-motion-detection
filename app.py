"""Web app interactive Streamlit — Détection de mouvement sur CDNet.

Interface épurée avec navigation et filtres en haut de page (sans barre latérale).
Affiche UNIQUEMENT les résultats déjà sauvegardés. Aucun recalcul.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import dashboard_utils as du

# ---------------------------------------------------------------------------
# Configuration de la page
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="CDNet · Détection de mouvement",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CUSTOM_CSS = """
<style>
    /* Masquer totalement la sidebar et aérer la zone principale */
    [data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none !important; }
    .block-container {
        padding-top: 3.1rem;
        padding-bottom: 2.2rem;
        max-width: 1400px;
    }

    /* En-tête web app compact */
    .topbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0.25rem 0 0.7rem 0;
        border-bottom: 1px solid #E2E8F0;
        margin-bottom: 0.85rem;
    }
    .brand-wrap {
        display: flex;
        align-items: center;
        gap: 0.65rem;
    }
    .brand-icon {
        width: 34px;
        height: 34px;
        border-radius: 9px;
        background: linear-gradient(135deg, #1E3A8A, #0D9488);
        color: #FFFFFF;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.95rem;
        font-weight: 800;
        box-shadow: 0 3px 10px rgba(30, 58, 138, 0.22);
    }
    .brand-title {
        font-size: 1.12rem;
        font-weight: 700;
        color: #0F172A;
        line-height: 1.1;
    }
    .brand-sub {
        font-size: 0.75rem;
        color: #64748B;
    }
    .top-chips {
        display: flex;
        gap: 0.45rem;
        align-items: center;
    }
    .chip {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 999px;
        padding: 0.24rem 0.7rem;
        font-size: 0.74rem;
        font-weight: 600;
        color: #334155;
    }
    .chip-green {
        background: #F0FDF4;
        border-color: #BBF7D0;
        color: #166534;
    }

    /* Barre de filtres compacte */
    .filter-label {
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: #64748B;
        margin-bottom: 0.2rem;
    }

    /* Cartes KPI modernes */
    .kpi {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 0.9rem 1.05rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        height: 100%;
    }
    .kpi-accent-navy  { border-top: 3px solid #1E3A8A; }
    .kpi-accent-teal  { border-top: 3px solid #0D9488; }
    .kpi-accent-amber { border-top: 3px solid #D97706; }
    .kpi-accent-slate { border-top: 3px solid #64748B; }
    .kpi-accent-rose  { border-top: 3px solid #E11D48; }
    .kpi-label {
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        color: #64748B;
        margin-bottom: 0.25rem;
    }
    .kpi-val {
        font-size: 1.55rem;
        font-weight: 700;
        color: #0F172A;
        line-height: 1.15;
        font-variant-numeric: tabular-nums;
    }
    .kpi-sub {
        font-size: 0.76rem;
        color: #64748B;
        margin-top: 0.2rem;
    }

    /* Titres courts & badges visuels */
    .sec-title {
        font-size: 0.98rem;
        font-weight: 700;
        color: #0F172A;
        margin: 0.65rem 0 0.2rem 0;
    }
    .meta-strip {
        display: flex;
        flex-wrap: wrap;
        gap: 0.4rem;
        align-items: center;
        margin: 0.2rem 0 0.7rem 0;
    }
    .badge {
        display: inline-block;
        padding: 0.18rem 0.6rem;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 600;
        background: #EFF6FF;
        color: #1E3A8A;
        border: 1px solid #BFDBFE;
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
    .subtle-note {
        font-size: 0.78rem;
        color: #64748B;
        margin: 0.15rem 0 0.6rem 0;
    }
    .dot {
        display: inline-block;
        width: 9px;
        height: 9px;
        border-radius: 50%;
        margin-right: 4px;
        vertical-align: middle;
    }
    .card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 0.95rem 1.15rem;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
    }
    .step-box {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 3px solid #1E3A8A;
        border-radius: 10px;
        padding: 0.75rem 0.65rem;
        text-align: center;
        height: 100%;
    }
    .step-n {
        font-size: 0.68rem;
        font-weight: 700;
        color: #1E3A8A;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }
    .step-t {
        font-size: 0.88rem;
        font-weight: 700;
        color: #0F172A;
        margin: 0.15rem 0;
    }
    .step-d {
        font-size: 0.73rem;
        color: #64748B;
    }
    /* Affiner la barre de conteneur de filtres */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF;
        border-color: #E2E8F0 !important;
        border-radius: 12px !important;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Helpers visuels
# ---------------------------------------------------------------------------
def kpi(label: str, value: str, sub: str = "", accent: str = "navy") -> None:
    st.markdown(
        f'<div class="kpi kpi-accent-{accent}">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-val">{value}</div>'
        f'<div class="kpi-sub">{sub}</div></div>',
        unsafe_allow_html=True,
    )


def style_fig(fig: go.Figure, height: int = 340, legend_top: bool = True) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#1E293B"),
        margin=dict(l=38, r=16, t=34, b=36),
        hoverlabel=dict(bgcolor="#0F172A", font_color="#FFFFFF", font_size=12),
    )
    if legend_top:
        fig.update_layout(
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title_text="")
        )
    fig.update_xaxes(showgrid=False, linecolor="#CBD5E1")
    fig.update_yaxes(gridcolor="#E2E8F0", linecolor="#CBD5E1", zerolinecolor="#CBD5E1")
    return fig


def color_map() -> dict[str, str]:
    return {du.METHOD_LABELS[m]: du.METHOD_COLORS[m] for m in du.METHOD_ORDER}


ACCENTS = {"diff_images": "slate", "moyenne_glissante": "amber", "mog2": "teal", "knn": "navy"}

# ---------------------------------------------------------------------------
# Chargement des données sauvegardées
# ---------------------------------------------------------------------------
df_seq = du.load_sequence_results()
df_alerts = du.load_alert_screenshots()
seq_order = du.get_sequence_order(df_seq)
seq_index_map = {pair: idx for idx, pair in enumerate(seq_order)}

if df_seq.empty:
    st.error("Fichier `results/resultats_par_sequence.csv` introuvable.")
    st.stop()

all_categories = sorted(df_seq["Categorie"].unique().tolist())
all_methods = [m for m in du.METHOD_ORDER if m in df_seq["methode"].unique()]

# ---------------------------------------------------------------------------
# EN-TÊTE & NAVIGATION EN HAUT (sans barre latérale)
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="topbar">
        <div class="brand-wrap">
            <div class="brand-icon">▶</div>
            <div>
                <div class="brand-title">CDNet · Détection de mouvement</div>
                <div class="brand-sub">UMV Rabat · Master IT–IA · Comparaison interactive</div>
            </div>
        </div>
        <div class="top-chips">
            <span class="chip">31 séquences</span>
            <span class="chip">6 catégories</span>
            <span class="chip chip-green">● Résultats sauvegardés</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

nav_col, _ = st.columns([1.6, 0.4])
with nav_col:
    page = st.segmented_control(
        "Navigation",
        options=["Aperçu", "Visuel", "Comparaison", "Alertes", "Infos"],
        default="Aperçu",
        label_visibility="collapsed",
    )
if not page:
    page = "Aperçu"

# ---------------------------------------------------------------------------
# Helpers de filtres contextuels (uniquement les contrôles utiles par onglet)
# ---------------------------------------------------------------------------
def render_method_pills(key: str) -> list[str]:
    default_vals = [m for m in st.session_state.get("saved_methods", all_methods) if m in all_methods] or all_methods
    st.markdown('<div class="filter-label">Méthodes à comparer</div>', unsafe_allow_html=True)
    picked = st.pills(
        "Méthodes",
        options=all_methods,
        default=default_vals,
        format_func=du.method_label,
        selection_mode="multi",
        label_visibility="collapsed",
        key=key,
    )
    if picked:
        st.session_state["saved_methods"] = list(picked)
    return [m for m in all_methods if m in (picked or [])]


def render_cat_seq_selectors(key_prefix: str, allow_all: bool = False) -> tuple[str, str]:
    cat_opts = (["Toutes"] + all_categories) if allow_all else all_categories
    c_cat, c_seq = st.columns(2)
    with c_cat:
        st.markdown('<div class="filter-label">Catégorie</div>', unsafe_allow_html=True)
        cat = st.selectbox(
            "Catégorie",
            options=cat_opts,
            format_func=lambda k: "Toutes les catégories" if k == "Toutes" else du.category_label(k),
            index=0,
            label_visibility="collapsed",
            key=f"{key_prefix}_cat",
        )
    with c_seq:
        st.markdown('<div class="filter-label">Séquence</div>', unsafe_allow_html=True)
        if cat == "Toutes":
            seq_opts = ["Toutes"]
        else:
            raw_seqs = sorted(df_seq.loc[df_seq["Categorie"] == cat, "sequence"].unique().tolist())
            seq_opts = (["Toutes"] + raw_seqs) if allow_all else raw_seqs
        seq = st.selectbox(
            "Séquence",
            options=seq_opts,
            format_func=lambda k: "Toutes les séquences" if k == "Toutes" else k,
            index=0,
            label_visibility="collapsed",
            key=f"{key_prefix}_seq",
        )
    return cat, seq


st.write("")

# ---------------------------------------------------------------------------
# 1. APERÇU (filtre : Méthodes uniquement)
# ---------------------------------------------------------------------------
if page == "Aperçu":
    with st.container(border=True):
        active_methods = render_method_pills("pills_apercu")
    if not active_methods:
        st.warning("Activez au moins une méthode ci-dessus.")
        st.stop()
    active_labels = [du.METHOD_LABELS[m] for m in active_methods]
    df_active = df_seq[df_seq["methode"].isin(active_methods)].copy()
    st.write("")

    means = df_active.groupby("methode")[["precision", "rappel", "F1", "FPR", "ms_par_image"]].mean()
    best_m = means["F1"].idxmax()
    fast_m = means["ms_par_image"].idxmin()
    cat_wins = df_active.groupby(["Categorie", "methode"])["F1"].mean().unstack().idxmax(axis=1).value_counts()

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        kpi("Meilleure méthode", du.method_label(best_m), f"1re dans {int(cat_wins.get(best_m, 0))}/{len(all_categories)} catégories", "navy")
    with k2:
        kpi("F-mesure moyenne", f"{means.loc[best_m, 'F1']:.3f}", f"P {means.loc[best_m, 'precision']:.2f} · R {means.loc[best_m, 'rappel']:.2f}", "teal")
    with k3:
        kpi("Plus rapide", du.method_label(fast_m), f"{means.loc[fast_m, 'ms_par_image']:.1f} ms/img", "amber")
    with k4:
        kpi("Captures d'alerte", f"{len(df_alerts)}", "MOG2 · 30/31 séquences", "rose")

    st.write("")
    c_left, c_right = st.columns([1.65, 1])
    with c_left:
        st.markdown('<div class="sec-title">F1 par catégorie</div>', unsafe_allow_html=True)
        grp = df_active.groupby(["category_label", "method_label"], as_index=False)["F1"].mean()
        fig_bar = px.bar(
            grp,
            x="category_label",
            y="F1",
            color="method_label",
            barmode="group",
            color_discrete_map=color_map(),
            category_orders={"method_label": active_labels},
            text_auto=".2f",
            labels={"category_label": "", "F1": "F1", "method_label": ""},
        )
        fig_bar.update_traces(textposition="outside", textfont_size=10, cliponaxis=False)
        fig_bar.update_yaxes(range=[0, 1.05])
        style_fig(fig_bar, height=345)
        st.plotly_chart(fig_bar, width="stretch")

    with c_right:
        st.markdown('<div class="sec-title">Classement global (F1)</div>', unsafe_allow_html=True)
        rk = means.reindex(active_methods).reset_index()
        rk["Méthode"] = rk["methode"].map(du.METHOD_LABELS)
        rk = rk.sort_values("F1", ascending=True)
        fig_rk = px.bar(
            rk,
            x="F1",
            y="Méthode",
            orientation="h",
            color="Méthode",
            color_discrete_map=color_map(),
            text=rk["F1"].map(lambda v: f"{v:.3f}"),
            labels={"F1": "F1 moyen", "Méthode": ""},
        )
        fig_rk.update_traces(textposition="outside", showlegend=False)
        fig_rk.update_xaxes(range=[0, 0.78])
        style_fig(fig_rk, height=205, legend_top=False)
        st.plotly_chart(fig_rk, width="stretch")

        st.dataframe(
            rk.sort_values("F1", ascending=False)[["Méthode", "precision", "rappel", "F1", "ms_par_image"]]
            .rename(columns={"precision": "P", "rappel": "R", "ms_par_image": "ms"})
            .style.format({"P": "{:.2f}", "R": "{:.2f}", "F1": "{:.3f}", "ms": "{:.1f}"}),
            hide_index=True,
            width="stretch",
        )

    b1, b2 = st.columns([1, 1.35])
    with b1:
        st.markdown('<div class="sec-title">Précision vs Rapidité</div>', unsafe_allow_html=True)
        tr = means.reindex(active_methods).reset_index()
        tr["Méthode"] = tr["methode"].map(du.METHOD_LABELS)
        fig_tr = px.scatter(
            tr,
            x="ms_par_image",
            y="F1",
            color="Méthode",
            size="rappel",
            size_max=28,
            text="Méthode",
            color_discrete_map=color_map(),
            labels={"ms_par_image": "ms/image", "F1": "F1 moyen", "rappel": "Rappel"},
        )
        fig_tr.update_traces(textposition="top center", showlegend=False)
        fig_tr.update_xaxes(range=[8, 56])
        fig_tr.update_yaxes(range=[0.05, 0.74])
        style_fig(fig_tr, height=290, legend_top=False)
        st.plotly_chart(fig_tr, width="stretch")

    with b2:
        st.markdown('<div class="sec-title">Matrice F1 par catégorie</div>', unsafe_allow_html=True)
        piv = df_active.pivot_table(index="category_label", columns="method_label", values="F1")[active_labels]
        piv.index.name = "Catégorie"
        piv["Gagnant"] = piv.idxmax(axis=1)
        st.dataframe(
            piv.style.format({m: "{:.3f}" for m in active_labels}).background_gradient(
                subset=active_labels, cmap="Blues", vmin=0.0, vmax=0.9
            ),
            width="stretch",
            height=262,
        )


# ---------------------------------------------------------------------------
# 2. VISUEL (filtres : Catégorie + Séquence + Méthodes)
# ---------------------------------------------------------------------------
elif page == "Visuel":
    with st.container(border=True):
        vf1, vf2 = st.columns([1.6, 1.8])
        with vf1:
            selected_category, selected_sequence = render_cat_seq_selectors("visuel", allow_all=False)
        with vf2:
            active_methods = render_method_pills("pills_visuel")
    if not active_methods:
        st.warning("Activez au moins une méthode ci-dessus.")
        st.stop()
    active_labels = [du.METHOD_LABELS[m] for m in active_methods]
    st.write("")

    seq_key = (selected_category, selected_sequence)
    seq_idx = seq_index_map.get(seq_key, -1)
    frame_info = du.get_sequence_frame_info(selected_category, selected_sequence)
    mid_frame = frame_info.get("mid_frame")

    seq_all = df_seq[(df_seq["Categorie"] == selected_category) & (df_seq["sequence"] == selected_sequence)].copy()
    best_all_row = seq_all.loc[seq_all["F1"].idxmax()]
    best_all_code = best_all_row["methode"]
    seq_filt = seq_all[seq_all["methode"].isin(active_methods)].copy()

    st.markdown(
        f'<div class="meta-strip">'
        f'<span class="badge">{du.category_label(selected_category)}</span>'
        f'<span class="badge badge-teal">{selected_sequence}</span>'
        f'<span class="badge badge-amber">Image #{mid_frame if mid_frame is not None else "N/D"}</span>'
        f'<span class="subtle-note" style="margin:0 0 0 0.4rem;">'
        f'Fenêtre {frame_info.get("eval_start")}–{frame_info.get("eval_end")} · '
        f'★ Meilleure : <b>{du.method_label(best_all_code)}</b> ({best_all_row["F1"]:.3f})</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # Cartes KPI compactes pour les méthodes actives
    card_cols = st.columns(len(active_methods))
    for col, m in zip(card_cols, active_methods):
        r = seq_all[seq_all["methode"] == m].iloc[0]
        star = " ★" if m == best_all_code else ""
        with col:
            kpi(
                f"{du.method_label(m)}{star}",
                f"{r['F1']:.3f}",
                f"P {r['precision']:.2f} · R {r['rappel']:.2f} · {r['ms_par_image']:.1f} ms",
                ACCENTS[m],
            )

    mask_panels = du.get_saved_mask_panels(seq_idx, len(seq_order))
    overlay_img = du.get_saved_error_overlay(seq_idx, len(seq_order))
    orig_img = du.load_image_cached(frame_info["mid_input_path"]) if frame_info.get("mid_input_path") else None

    st.write("")
    # Ligne 1 : Originale / Vérité terrain / Carte d'erreurs
    v1, v2, v3 = st.columns(3)
    with v1:
        st.markdown('<div class="sec-title">Image originale</div>', unsafe_allow_html=True)
        if orig_img is not None:
            st.image(orig_img, caption=f"Frame #{mid_frame}", width="stretch")
        else:
            st.info("Indisponible")

    with v2:
        st.markdown('<div class="sec-title">Vérité terrain</div>', unsafe_allow_html=True)
        if mask_panels and "gt" in mask_panels:
            st.image(mask_panels["gt"], caption="Blanc = mouvement · Gris = ombre/ROI", width="stretch")
        else:
            st.info("Indisponible")

    with v3:
        st.markdown(f'<div class="sec-title">Erreurs ({du.method_label(best_all_code)})</div>', unsafe_allow_html=True)
        if overlay_img is not None:
            st.image(overlay_img, width="stretch")
            st.markdown(
                '<div class="subtle-note" style="margin-top:-0.3rem;">'
                '<span class="dot" style="background:#00FF00;border:1px solid #166534;"></span>TP &nbsp;&nbsp;'
                '<span class="dot" style="background:#FF0000;"></span>FP &nbsp;&nbsp;'
                '<span class="dot" style="background:#0050FF;"></span>FN</div>',
                unsafe_allow_html=True,
            )
        else:
            st.info("Indisponible")

    # Ligne 2 : Masques prédits des méthodes sélectionnées côte à côte
    st.markdown('<div class="sec-title">Masques prédits (méthodes actives)</div>', unsafe_allow_html=True)
    if mask_panels:
        mcols = st.columns(len(active_methods))
        for col, m in zip(mcols, active_methods):
            r = seq_all[seq_all["methode"] == m].iloc[0]
            star = " ★" if m == best_all_code else ""
            with col:
                st.image(
                    mask_panels[m],
                    caption=f"{du.method_label(m)}{star} — F1 : {r['F1']:.3f}",
                    width="stretch",
                )
    else:
        st.warning("Masques indisponibles.")

    # Mini graphique comparatif + post-traitement
    g_col, p_col = st.columns([1.25, 1])
    with g_col:
        st.markdown('<div class="sec-title">Scores sur cette séquence</div>', unsafe_allow_html=True)
        melt = seq_filt.melt(
            id_vars=["method_label"],
            value_vars=["precision", "rappel", "F1"],
            var_name="Métrique",
            value_name="Score",
        )
        melt["Métrique"] = melt["Métrique"].map({"precision": "Précision", "rappel": "Rappel", "F1": "F1"})
        fig_s = px.bar(
            melt,
            x="Métrique",
            y="Score",
            color="method_label",
            barmode="group",
            color_discrete_map=color_map(),
            category_orders={"method_label": active_labels},
            text_auto=".2f",
            labels={"Métrique": "", "Score": "", "method_label": ""},
        )
        fig_s.update_yaxes(range=[0, 1.08])
        fig_s.update_traces(textposition="outside", textfont_size=10, cliponaxis=False)
        style_fig(fig_s, height=275)
        st.plotly_chart(fig_s, width="stretch")

    with p_col:
        st.markdown('<div class="sec-title">Post-traitement (avant / après)</div>', unsafe_allow_html=True)
        if du.FIG_PIPELINE.exists():
            if (selected_category, selected_sequence) == du.PIPELINE_SEQUENCE:
                st.image(str(du.FIG_PIPELINE), caption=du.PIPELINE_FRAME_INFO, width="stretch")
            else:
                st.caption(f"Exemple sauvegardé uniquement sur **{du.PIPELINE_FRAME_INFO}**.")
                with st.expander("Voir l'exemple PETS2006"):
                    st.image(str(du.FIG_PIPELINE), width="stretch")
        else:
            st.caption("Figure non disponible.")


# ---------------------------------------------------------------------------
# 3. COMPARAISON (filtres : Méthodes + Métrique + Niveau + Catégories)
# ---------------------------------------------------------------------------
elif page == "Comparaison":
    with st.container(border=True):
        top_c1, top_c2 = st.columns([1.7, 1.3])
        with top_c1:
            active_methods = render_method_pills("pills_comp")
        with top_c2:
            st.markdown('<div class="filter-label">Catégories incluses</div>', unsafe_allow_html=True)
            scope_cats = st.multiselect(
                "Catégories",
                options=all_categories,
                default=all_categories,
                format_func=du.category_label,
                placeholder="Choisir des catégories...",
                label_visibility="collapsed",
            )
    if not active_methods:
        st.warning("Activez au moins une méthode ci-dessus.")
        st.stop()
    if not scope_cats:
        st.warning("Sélectionnez au moins une catégorie.")
        st.stop()

    active_labels = [du.METHOD_LABELS[m] for m in active_methods]
    df_active = df_seq[df_seq["methode"].isin(active_methods)].copy()
    st.write("")

    c1, c2 = st.columns([2, 1])
    with c1:
        metric_choice = st.segmented_control(
            "Métrique",
            options=["F1", "precision", "rappel", "FPR", "ms_par_image"],
            default="F1",
            format_func=lambda k: {
                "F1": "F1",
                "precision": "Précision",
                "rappel": "Rappel",
                "FPR": "FPR",
                "ms_par_image": "Temps (ms)",
            }[k],
            label_visibility="collapsed",
        ) or "F1"
    with c2:
        agg_mode = st.segmented_control(
            "Vue",
            options=["Catégories", "Séquences"],
            default="Catégories",
            label_visibility="collapsed",
        ) or "Catégories"

    filt = df_active[df_active["Categorie"].isin(scope_cats)].copy()
    means = filt.groupby("methode")[["precision", "rappel", "F1", "FPR", "ms_par_image"]].mean()

    kcols = st.columns(len(active_methods))
    for col, m in zip(kcols, active_methods):
        val = means.loc[m, metric_choice]
        fmt = f"{val:.1f} ms" if metric_choice == "ms_par_image" else (f"{val:.4f}" if metric_choice == "FPR" else f"{val:.3f}")
        with col:
            kpi(du.method_label(m), fmt, f"F1 {means.loc[m, 'F1']:.2f} · P {means.loc[m, 'precision']:.2f} · R {means.loc[m, 'rappel']:.2f}", ACCENTS[m])

    st.write("")
    if agg_mode == "Catégories":
        grp = filt.groupby(["category_label", "method_label"], as_index=False)[metric_choice].mean()
        fig_main = px.bar(
            grp,
            x="category_label",
            y=metric_choice,
            color="method_label",
            barmode="group",
            color_discrete_map=color_map(),
            category_orders={"method_label": active_labels},
            text_auto=".1f" if metric_choice == "ms_par_image" else (".3f" if metric_choice == "FPR" else ".2f"),
            labels={"category_label": "", metric_choice: du.METRIC_LABELS[metric_choice], "method_label": ""},
        )
        if metric_choice in {"F1", "precision", "rappel"}:
            fig_main.update_yaxes(range=[0, 1.07])
        fig_main.update_traces(textposition="outside", textfont_size=10, cliponaxis=False)
        style_fig(fig_main, height=370)
        st.plotly_chart(fig_main, width="stretch")
    else:
        seq_plot = filt.sort_values(["Categorie", "sequence"])
        fig_main = px.bar(
            seq_plot,
            x="sequence",
            y=metric_choice,
            color="method_label",
            barmode="group",
            color_discrete_map=color_map(),
            category_orders={"method_label": active_labels},
            hover_data=["category_label", "F1", "precision", "rappel", "FPR", "ms_par_image"],
            labels={"sequence": "", metric_choice: du.METRIC_LABELS[metric_choice], "method_label": ""},
        )
        fig_main.update_xaxes(tickangle=-35)
        if metric_choice in {"F1", "precision", "rappel"}:
            fig_main.update_yaxes(range=[0, 1.07])
        style_fig(fig_main, height=390)
        st.plotly_chart(fig_main, width="stretch")

    t_rad, t_scat, t_heat, t_box, t_tbl = st.tabs(
        ["Profil radar", "Temps vs F1", "Carte de chaleur", "Distribution", "Données CSV"]
    )
    with t_rad:
        max_ms = max(float(means["ms_par_image"].max()), 1e-6)
        axes = ["Précision", "Rappel", "F1", "1 − FPR", "Rapidité"]
        fig_r = go.Figure()
        for m in active_methods:
            vals = [
                means.loc[m, "precision"],
                means.loc[m, "rappel"],
                means.loc[m, "F1"],
                1.0 - means.loc[m, "FPR"],
                1.0 - (means.loc[m, "ms_par_image"] / (max_ms * 1.15)),
            ]
            fig_r.add_trace(
                go.Scatterpolar(
                    r=vals + [vals[0]],
                    theta=axes + [axes[0]],
                    fill="toself",
                    name=du.method_label(m),
                    line=dict(color=du.METHOD_COLORS[m], width=2.2),
                    opacity=0.65,
                )
            )
        fig_r.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 1], gridcolor="#E2E8F0")),
            height=380,
            paper_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h", yanchor="bottom", y=1.06, xanchor="center", x=0.5),
            margin=dict(l=40, r=40, t=50, b=30),
        )
        st.plotly_chart(fig_r, width="stretch")

    with t_scat:
        fig_sc = px.scatter(
            filt,
            x="ms_par_image",
            y="F1",
            color="method_label",
            symbol="category_label",
            color_discrete_map=color_map(),
            category_orders={"method_label": active_labels},
            hover_name="seq_id",
            labels={"ms_par_image": "ms/image", "F1": "F1", "method_label": "", "category_label": ""},
        )
        fig_sc.update_yaxes(range=[-0.04, 1.06])
        style_fig(fig_sc, height=380, legend_top=False)
        st.plotly_chart(fig_sc, width="stretch")

    with t_heat:
        hdf = filt.pivot_table(index="seq_id", columns="method_label", values=metric_choice)[active_labels]
        cscale = "YlOrRd" if metric_choice in {"FPR", "ms_par_image"} else "Blues"
        fig_h = px.imshow(
            hdf,
            color_continuous_scale=cscale,
            aspect="auto",
            text_auto=".1f" if metric_choice == "ms_par_image" else (".3f" if metric_choice == "FPR" else ".2f"),
            labels=dict(x="", y="", color=du.METRIC_LABELS[metric_choice]),
        )
        fig_h.update_layout(
            height=max(390, 22 * len(hdf) + 60),
            margin=dict(l=16, r=16, t=20, b=28),
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_h, width="stretch")

    with t_box:
        fig_b = px.box(
            filt,
            x="method_label",
            y=metric_choice,
            color="method_label",
            points="all",
            color_discrete_map=color_map(),
            category_orders={"method_label": active_labels},
            hover_name="seq_id",
            labels={"method_label": "", metric_choice: du.METRIC_LABELS[metric_choice]},
        )
        fig_b.update_layout(showlegend=False)
        style_fig(fig_b, height=350, legend_top=False)
        st.plotly_chart(fig_b, width="stretch")

    with t_tbl:
        tbl = filt[["Categorie", "sequence", "method_label", "precision", "rappel", "F1", "FPR", "ms_par_image"]].rename(
            columns={"Categorie": "Catégorie", "sequence": "Séquence", "method_label": "Méthode", "precision": "Précision", "rappel": "Rappel", "ms_par_image": "ms/img"}
        )
        st.dataframe(
            tbl.style.format({"Précision": "{:.3f}", "Rappel": "{:.3f}", "F1": "{:.3f}", "FPR": "{:.4f}", "ms/img": "{:.1f}"}),
            hide_index=True,
            width="stretch",
        )
        st.download_button(
            "Télécharger CSV",
            data=tbl.to_csv(index=False).encode("utf-8"),
            file_name="cdnet_comparaison_filtree.csv",
            mime="text/csv",
        )


# ---------------------------------------------------------------------------
# 4. ALERTES (Méthodes en haut ; Catégorie/Séquence uniquement pour la galerie)
# ---------------------------------------------------------------------------
elif page == "Alertes":
    with st.container(border=True):
        active_methods = render_method_pills("pills_alertes")
    if not active_methods:
        st.warning("Activez au moins une méthode ci-dessus.")
        st.stop()
    active_labels = [du.METHOD_LABELS[m] for m in active_methods]
    df_active = df_seq[df_seq["methode"].isin(active_methods)].copy()
    st.write("")

    am_mean = df_active.groupby("methode")[["alerte_precision_img", "alerte_rappel_img", "evt_precision", "evt_rappel"]].mean()
    am_sum = df_active.groupby("methode")[["evt_detectes", "evt_reels", "evt_matches"]].sum()
    total_real = int(df_seq[df_seq["methode"] == du.METHODE_ALERTE]["evt_reels"].sum())

    bp_img = am_mean["alerte_precision_img"].idxmax()
    br_img = am_mean["alerte_rappel_img"].idxmax()
    bp_evt = am_mean["evt_precision"].idxmax()

    a1, a2, a3, a4 = st.columns(4)
    with a1:
        kpi("Précision (image)", f"{am_mean.loc[bp_img, 'alerte_precision_img']:.3f}", du.method_label(bp_img), "teal")
    with a2:
        kpi("Rappel (image)", f"{am_mean.loc[br_img, 'alerte_rappel_img']:.3f}", du.method_label(br_img), "navy")
    with a3:
        kpi("Précision (évt.)", f"{am_mean.loc[bp_evt, 'evt_precision']:.3f}", du.method_label(bp_evt), "amber")
    with a4:
        kpi("Captures MOG2", f"{len(df_alerts)}", f"{total_real} événements réels", "rose")

    st.markdown(
        '<div class="subtle-note">Règle : &gt; 0,5 % pixels en mouvement pendant 5 images · Tolérance ±3 images · '
        'Captures sauvegardées pour <b>MOG2</b> uniquement (ratios et intervalles bruts non exportés).</div>',
        unsafe_allow_html=True,
    )

    c_l, c_r = st.columns(2)
    with c_l:
        st.markdown('<div class="sec-title">Image vs Événement</div>', unsafe_allow_html=True)
        am_df = am_mean.reindex(active_methods).reset_index()
        am_df["Méthode"] = am_df["methode"].map(du.METHOD_LABELS)
        am_long = am_df.melt(
            id_vars=["Méthode"],
            value_vars=["alerte_precision_img", "alerte_rappel_img", "evt_precision", "evt_rappel"],
            var_name="Métrique",
            value_name="Score",
        )
        am_long["Métrique"] = am_long["Métrique"].map(
            {
                "alerte_precision_img": "Préc. img",
                "alerte_rappel_img": "Rap. img",
                "evt_precision": "Préc. évt",
                "evt_rappel": "Rap. évt",
            }
        )
        fig_al = px.bar(
            am_long,
            x="Métrique",
            y="Score",
            color="Méthode",
            barmode="group",
            color_discrete_map=color_map(),
            category_orders={"Méthode": active_labels},
            text_auto=".2f",
            labels={"Métrique": "", "Score": ""},
        )
        fig_al.update_yaxes(range=[0, 1.05])
        fig_al.update_traces(textposition="outside", textfont_size=10, cliponaxis=False)
        style_fig(fig_al, height=320)
        st.plotly_chart(fig_al, width="stretch")

    with c_r:
        st.markdown('<div class="sec-title">Événements détectés vs appariés</div>', unsafe_allow_html=True)
        ev_df = am_sum.reindex(active_methods).reset_index()
        ev_df["Méthode"] = ev_df["methode"].map(du.METHOD_LABELS)
        ev_long = ev_df.melt(id_vars=["Méthode"], value_vars=["evt_detectes", "evt_matches"], var_name="Type", value_name="Nb")
        ev_long["Type"] = ev_long["Type"].map({"evt_detectes": "Détectés", "evt_matches": "Appariés (TP)"})
        fig_ev = px.bar(
            ev_long,
            x="Méthode",
            y="Nb",
            color="Type",
            barmode="group",
            color_discrete_map={"Détectés": "#E11D48", "Appariés (TP)": "#0D9488"},
            text_auto=True,
            labels={"Méthode": "", "Nb": "", "Type": ""},
        )
        fig_ev.add_hline(y=total_real, line_dash="dash", line_color="#1E3A8A", annotation_text=f"Réels = {total_real}")
        style_fig(fig_ev, height=320)
        st.plotly_chart(fig_ev, width="stretch")

    # Galerie MOG2 avec ses propres filtres contextuels
    st.markdown('<div class="sec-title">Galerie des alertes MOG2</div>', unsafe_allow_html=True)
    with st.container(border=True):
        g_sel, g_cols = st.columns([2.2, 0.8])
        with g_sel:
            gal_cat, gal_seq = render_cat_seq_selectors("gal", allow_all=True)
        with g_cols:
            st.markdown('<div class="filter-label">Images / ligne</div>', unsafe_allow_html=True)
            n_cols = st.slider("Colonnes", 2, 5, 4, label_visibility="collapsed")

    shots = df_alerts.copy()
    if gal_cat != "Toutes":
        shots = shots[shots["Categorie"] == gal_cat]
    if gal_seq != "Toutes":
        shots = shots[shots["sequence"] == gal_seq]

    if shots.empty:
        st.info(f"Aucune capture MOG2 pour **{gal_cat}/{gal_seq}**.")
    else:
        st.caption(f"{len(shots)} capture(s)")
        for i in range(0, len(shots), n_cols):
            chunk = shots.iloc[i : i + n_cols]
            cols = st.columns(n_cols)
            for col, (_, row) in zip(cols, chunk.iterrows()):
                img = du.load_image_cached(row["path"])
                if img is not None:
                    with col:
                        st.image(img, caption=f"{row['sequence']} · #{row['frame']}", width="stretch")


# ---------------------------------------------------------------------------
# 5. INFOS
# ---------------------------------------------------------------------------
else:
    st.markdown(
        '<div class="card">'
        '<div style="font-size:1.15rem;font-weight:700;color:#0F172A;">'
        'Détection de mouvement par soustraction de fond — CDNet</div>'
        '<div class="subtle-note" style="margin:0.25rem 0 0 0;">'
        'Université Mohammed V · Faculté des sciences Rabat · Master IT–IA (2026–2027) · '
        '<b>OUAMI Jamila · EL HOUARI Imane · IBNOUDOUKKALI Fatima Zahra</b> · Encadrant : <b>Pr. MEKOUAR Soufiana</b>'
        '</div></div>',
        unsafe_allow_html=True,
    )

    st.write("")
    steps = [
        ("1", "Données", "31 séq. · 6 cat."),
        ("2", "Warm-up", f"{du.WARMUP} images"),
        ("3", "Détection", "4 méthodes"),
        ("4", "Post-trait.", "3×3 · 7×7 · ≥60 px"),
        ("5", "Évaluation", f"{du.MAX_EVAL_FRAMES} img/séq."),
        ("6", "Alerte", f">0,5% · {du.N_CONSECUTIF} img"),
    ]
    scols = st.columns(len(steps))
    for col, (n, t, d) in zip(scols, steps):
        with col:
            st.markdown(f'<div class="step-box"><div class="step-n">Étape {n}</div><div class="step-t">{t}</div><div class="step-d">{d}</div></div>', unsafe_allow_html=True)

    st.write("")
    ti1, ti2, ti3, ti4 = st.tabs(["Méthodes & GT", "Figures originales", "Limites & pistes", "Dataset (31 séq.)"])

    with ti1:
        c1, c2 = st.columns(2)
        with c1:
            st.dataframe(
                pd.DataFrame([{"Méthode": du.method_label(m), "Description": du.METHOD_SHORT_DESC[m]} for m in du.METHOD_ORDER]),
                hide_index=True,
                width="stretch",
            )
        with c2:
            st.dataframe(
                pd.DataFrame(
                    [
                        {"Valeur": 0, "Label": "Fond", "Évalué": "Oui"},
                        {"Valeur": 50, "Label": "Ombre", "Évalué": "Oui"},
                        {"Valeur": 85, "Label": "Hors ROI", "Évalué": "Ignoré"},
                        {"Valeur": 170, "Label": "Inconnu", "Évalué": "Ignoré"},
                        {"Valeur": 255, "Label": "Mouvement", "Évalué": "Oui"},
                    ]
                ),
                hide_index=True,
                width="stretch",
            )

    with ti2:
        if du.FIG_F1_CAT.exists():
            st.image(str(du.FIG_F1_CAT), caption="results/f1_par_categorie.png", width="stretch")
        if du.FIG_PIPELINE.exists():
            st.image(str(du.FIG_PIPELINE), caption=du.PIPELINE_FRAME_INFO, width="stretch")
        if du.FIG_OVERLAY.exists():
            st.image(str(du.FIG_OVERLAY), caption="results/figures/overlay_erreurs.png", width="stretch")

    with ti3:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Limites**")
            st.markdown(
                "- Caméra fixe requise (`cameraJitter`)\n"
                "- Fonds dynamiques (eau, arbres, fontaines)\n"
                "- Ombres résiduelles & objets arrêtés absorbés\n"
                "- Matching d'événements glouton (±3 images)"
            )
        with c2:
            st.markdown("**Pistes**")
            st.markdown(
                "- Stabilisation par homographie\n"
                "- Appariement optimal (Hongrois)\n"
                "- Seuils adaptatifs par catégorie\n"
                "- Détection d'objets (ex. YOLO) & logs CSV"
            )

    with ti4:
        st.dataframe(du.load_dataset_inventory(tuple(seq_order)), hide_index=True, width="stretch")
