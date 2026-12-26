"""Data loading and saved-artifact helpers for the CDNet Motion Detection dashboard.

This module strictly reads already-generated outputs from `results/` and existing
input/ground-truth frames referenced by `dataset/`. It never runs any detection
algorithm or recomputes evaluation metrics.

Note: `projet_detection_mouvement_multi.py` executes the full experiment pipeline
at module top level, so it is intentionally NOT imported here.
"""

from __future__ import annotations

import glob
import os
import re
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = RESULTS_DIR / "figures"
ALERTES_DIR = RESULTS_DIR / "alertes"
DATASET_DIR = BASE_DIR / "dataset"

CSV_SEQUENCE = RESULTS_DIR / "resultats_par_sequence.csv"
CSV_CATEGORY = RESULTS_DIR / "resultats_par_categorie.csv"
FIG_F1_CAT = RESULTS_DIR / "f1_par_categorie.png"
FIG_MASKS = FIGURES_DIR / "visu_masques.png"
FIG_OVERLAY = FIGURES_DIR / "overlay_erreurs.png"
FIG_PIPELINE = FIGURES_DIR / "pipeline_postraitement.png"

# Exact notebook constants (for display and locating the saved middle frame index).
MAX_EVAL_FRAMES = 300
WARMUP = 100
SEUIL_RATIO = 0.005
N_CONSECUTIF = 5
METHODE_ALERTE = "mog2"
TOLERANCE_EVT = 3
PIPELINE_SEQUENCE = ("baseline", "PETS2006")
PIPELINE_FRAME_INFO = "baseline/PETS2006 — image 450 (MOG2)"

# Canonical method ordering, display labels (FR), and colorblind-friendly academic palette.
METHOD_ORDER = ["diff_images", "moyenne_glissante", "mog2", "knn"]
METHOD_LABELS: Dict[str, str] = {
    "diff_images": "Différence d'images",
    "moyenne_glissante": "Moyenne glissante",
    "mog2": "MOG2",
    "knn": "KNN",
}
LABEL_TO_METHOD: Dict[str, str] = {v: k for k, v in METHOD_LABELS.items()}
METHOD_COLORS: Dict[str, str] = {
    "diff_images": "#94A3B8",        # Slate gray
    "moyenne_glissante": "#D97706",  # Warm amber
    "mog2": "#0D9488",               # Deep teal
    "knn": "#1E3A8A",                # Academic navy
}
METHOD_SHORT_DESC: Dict[str, str] = {
    "diff_images": "Différence absolue entre deux images consécutives (seuil = 25, flou gaussien 5×5).",
    "moyenne_glissante": "Fond modélisé par moyenne pondérée glissante (α = 0,02, seuil = 25).",
    "mog2": "Mélange de gaussiennes MOG2 d'OpenCV (historique = 500, varThreshold = 16, rejet des ombres).",
    "knn": "Estimation de densité par K plus proches voisins KNN d'OpenCV (historique = 500, dist2Threshold = 400, rejet des ombres).",
}

CATEGORY_LABELS: Dict[str, str] = {
    "baseline": "Baseline",
    "cameraJitter": "Instabilité caméra",
    "dynamicBackground": "Fond dynamique",
    "intermittentObjectMotion": "Objet intermittent",
    "shadow": "Ombres",
    "thermal": "Thermique",
}
CATEGORY_DESC: Dict[str, str] = {
    "baseline": "Caméras fixes avec scènes intérieures et extérieures standards.",
    "cameraJitter": "Caméras instables introduisant des oscillations globales de l'image.",
    "dynamicBackground": "Scènes avec mouvement répétitif du fond (eau, fontaines, arbres).",
    "intermittentObjectMotion": "Objets abandonnés ou temporairement immobiles absorbés par le fond.",
    "shadow": "Ombres portées marquées perturbant la segmentation du premier plan.",
    "thermal": "Imagerie thermique infrarouge à faible texture et halos de chaleur.",
}

METRIC_LABELS: Dict[str, str] = {
    "F1": "F-mesure (F1)",
    "precision": "Précision",
    "rappel": "Rappel",
    "FPR": "Taux de faux positifs (FPR)",
    "ms_par_image": "Temps de traitement (ms/image)",
    "alerte_precision_img": "Précision alerte (image)",
    "alerte_rappel_img": "Rappel alerte (image)",
    "evt_precision": "Précision événementielle",
    "evt_rappel": "Rappel événementiel",
}


def method_label(code: str) -> str:
    return METHOD_LABELS.get(code, code)


def category_label(code: str) -> str:
    return CATEGORY_LABELS.get(code, code)


def _extract_frame_number(path_str: str) -> Optional[int]:
    match = re.search(r"(\d+)\.\w+$", os.path.basename(path_str))
    return int(match.group(1)) if match else None


@st.cache_data(show_spinner=False)
def load_sequence_results() -> pd.DataFrame:
    """Load saved per-sequence evaluation metrics."""
    if not CSV_SEQUENCE.exists():
        return pd.DataFrame()
    df = pd.read_csv(CSV_SEQUENCE)
    df["method_label"] = df["methode"].map(METHOD_LABELS).fillna(df["methode"])
    df["category_label"] = df["Categorie"].map(CATEGORY_LABELS).fillna(df["Categorie"])
    df["seq_id"] = df["Categorie"] + "/" + df["sequence"]
    df["methode_cat"] = pd.Categorical(df["methode"], categories=METHOD_ORDER, ordered=True)
    df = df.sort_values(["Categorie", "sequence", "methode_cat"]).drop(columns=["methode_cat"]).reset_index(drop=True)
    return df


@st.cache_data(show_spinner=False)
def load_category_results() -> pd.DataFrame:
    """Load saved per-category aggregated evaluation metrics."""
    if not CSV_CATEGORY.exists():
        return pd.DataFrame()
    df = pd.read_csv(CSV_CATEGORY)
    df["method_label"] = df["methode"].map(METHOD_LABELS).fillna(df["methode"])
    df["category_label"] = df["Categorie"].map(CATEGORY_LABELS).fillna(df["Categorie"])
    df["methode_cat"] = pd.Categorical(df["methode"], categories=METHOD_ORDER, ordered=True)
    df = df.sort_values(["Categorie", "methode_cat"]).drop(columns=["methode_cat"]).reset_index(drop=True)
    return df


@st.cache_data(show_spinner=False)
def get_sequence_order(df: pd.DataFrame) -> List[Tuple[str, str]]:
    """Return the exact sorted (Categorie, sequence) order used when generating notebook figures."""
    if df.empty:
        return []
    pairs = df[["Categorie", "sequence"]].drop_duplicates().sort_values(["Categorie", "sequence"])
    return list(zip(pairs["Categorie"].tolist(), pairs["sequence"].tolist()))


@st.cache_data(show_spinner=False)
def get_sequence_frame_info(categorie: str, sequence: str) -> Dict:
    """Locate existing input/groundtruth file metadata and the exact middle frame used by the notebook."""
    seq_dir = DATASET_DIR / categorie / sequence
    if not seq_dir.exists():
        return {"available": False, "eval_start": None, "eval_end": None, "mid_frame": None, "n_input": 0, "n_gt": 0}

    def list_indexed(sub: str, exts: Tuple[str, ...]) -> Dict[int, str]:
        mapping: Dict[int, str] = {}
        folder = seq_dir / sub
        if not folder.exists():
            return mapping
        for ext in exts:
            for fp in glob.glob(str(folder / ext)):
                num = _extract_frame_number(fp)
                if num is not None:
                    mapping[num] = fp
        return mapping

    inputs = list_indexed("input", ("*.jpg", "*.png"))
    gts = list_indexed("groundtruth", ("*.png", "*.bmp"))
    communs = sorted(set(inputs) & set(gts))
    if not communs:
        return {
            "available": False,
            "eval_start": None,
            "eval_end": None,
            "mid_frame": None,
            "n_input": len(inputs),
            "n_gt": len(gts),
        }

    roi_path = seq_dir / "temporalROI.txt"
    if roi_path.exists():
        try:
            debut, fin = map(int, roi_path.read_text(encoding="utf-8").split()[:2])
        except Exception:
            debut, fin = communs[0], communs[-1]
    else:
        debut, fin = communs[0], communs[-1]

    frames = [i for i in range(debut, fin + 1) if i in inputs and i in gts]
    if not frames:
        frames = communs
    eval_frames = frames[:MAX_EVAL_FRAMES]
    mid_frame = eval_frames[len(eval_frames) // 2] if eval_frames else None

    return {
        "available": True,
        "temporal_roi": (debut, fin),
        "eval_start": eval_frames[0] if eval_frames else None,
        "eval_end": eval_frames[-1] if eval_frames else None,
        "eval_count": len(eval_frames),
        "mid_frame": mid_frame,
        "mid_input_path": inputs.get(mid_frame) if mid_frame is not None else None,
        "mid_gt_path": gts.get(mid_frame) if mid_frame is not None else None,
        "n_input": len(inputs),
        "n_gt": len(gts),
    }


@st.cache_data(show_spinner=False)
def load_dataset_inventory(seq_order: Tuple[Tuple[str, str], ...]) -> pd.DataFrame:
    """Build a compact metadata table of all evaluated sequences."""
    rows = []
    for cat, seq in seq_order:
        info = get_sequence_frame_info(cat, seq)
        roi = info.get("temporal_roi")
        rows.append(
            {
                "Catégorie": cat,
                "Séquence": seq,
                "Images d'entrée": info.get("n_input", 0),
                "Masques GT": info.get("n_gt", 0),
                "ROI temporelle": f"{roi[0]}–{roi[1]}" if roi else "N/D",
                "Plage évaluée": (
                    f"{info['eval_start']}–{info['eval_end']}"
                    if info.get("eval_start") is not None
                    else "N/D"
                ),
                "Nb images évaluées": info.get("eval_count", 0),
                "Image visualisée": info.get("mid_frame") if info.get("mid_frame") is not None else "N/D",
            }
        )
    return pd.DataFrame(rows)


def _find_blocks(density: np.ndarray, thresh: float = 0.35, min_len: int = 80) -> List[Tuple[int, int]]:
    blocks: List[Tuple[int, int]] = []
    start: Optional[int] = None
    for i, val in enumerate(density):
        if val > thresh and start is None:
            start = i
        elif val <= thresh and start is not None:
            if i - start >= min_len:
                blocks.append((start, i))
            start = None
    if start is not None and len(density) - start >= min_len:
        blocks.append((start, len(density)))
    return blocks


@st.cache_data(show_spinner=False)
def _load_all_mask_panels(expected_seq_count: int) -> Optional[List[Dict[str, Image.Image]]]:
    """Decode `visu_masques.png` once and cache every sequence's 5 mask crops in memory."""
    if not FIG_MASKS.exists():
        return None
    with Image.open(FIG_MASKS) as im:
        rgb = im.convert("RGB")
        arr = np.array(rgb)
        nonwhite = np.any(arr < 245, axis=2)
        rows = _find_blocks(nonwhite.mean(axis=1), thresh=0.35, min_len=100)
        cols = _find_blocks(nonwhite.mean(axis=0), thresh=0.35, min_len=100)
        if len(cols) != 5 or len(rows) != expected_seq_count:
            return None
        keys = ["gt"] + METHOD_ORDER
        result: List[Dict[str, Image.Image]] = []
        for y0, y1 in rows:
            result.append({key: rgb.crop((x0, y0, x1, y1)).copy() for key, (x0, x1) in zip(keys, cols)})
        return result


@st.cache_data(show_spinner=False)
def _load_all_error_overlays(expected_seq_count: int) -> Optional[List[Image.Image]]:
    """Decode `overlay_erreurs.png` once and cache every sequence's TP/FP/FN crop in memory."""
    if not FIG_OVERLAY.exists():
        return None
    with Image.open(FIG_OVERLAY) as im:
        rgb = im.convert("RGB")
        arr = np.array(rgb)
        nonwhite = np.any(arr < 245, axis=2)
        cols = _find_blocks(nonwhite.mean(axis=0), thresh=0.35, min_len=150)
        if len(cols) != expected_seq_count:
            return None
        crops: List[Image.Image] = []
        for x0, x1 in cols:
            sub = nonwhite[:, x0:x1]
            rb = _find_blocks(sub.mean(axis=1), thresh=0.5, min_len=100)
            y0, y1 = rb[0] if len(rb) == 1 else (75, arr.shape[0] - 10)
            crops.append(rgb.crop((x0, y0, x1, y1)).copy())
        return crops


def get_saved_mask_panels(seq_index: int, expected_seq_count: int) -> Optional[Dict[str, Image.Image]]:
    """Return the cached GT mask and all 4 predicted masks for one sequence from `visu_masques.png`."""
    all_panels = _load_all_mask_panels(expected_seq_count)
    if all_panels is None or not (0 <= seq_index < len(all_panels)):
        return None
    return all_panels[seq_index]


def get_saved_error_overlay(seq_index: int, expected_seq_count: int) -> Optional[Image.Image]:
    """Return the cached TP/FP/FN error overlay for one sequence from `overlay_erreurs.png`."""
    all_overlays = _load_all_error_overlays(expected_seq_count)
    if all_overlays is None or not (0 <= seq_index < len(all_overlays)):
        return None
    return all_overlays[seq_index]


@st.cache_data(show_spinner=False)
def load_image_cached(path_str: str) -> Optional[Image.Image]:
    p = Path(path_str)
    if not p.exists():
        return None
    try:
        with Image.open(p) as im:
            return im.convert("RGB").copy()
    except Exception:
        return None


@st.cache_data(show_spinner=False)
def load_alert_screenshots() -> pd.DataFrame:
    """Index all existing alert trigger screenshots inside `results/alertes/`."""
    if not ALERTES_DIR.exists():
        return pd.DataFrame(columns=["Categorie", "sequence", "frame", "filename", "path", "method"])
    records = []
    for path in sorted(ALERTES_DIR.glob("*.jpg")):
        match = re.match(r"^([^_]+)_([^_]+)_image(\d+)\.jpg$", path.name)
        if not match:
            continue
        cat, seq, frame = match.group(1), match.group(2), int(match.group(3))
        records.append(
            {
                "Categorie": cat,
                "category_label": CATEGORY_LABELS.get(cat, cat),
                "sequence": seq,
                "seq_id": f"{cat}/{seq}",
                "frame": frame,
                "filename": path.name,
                "path": str(path),
                "method": METHODE_ALERTE,
            }
        )
    df = pd.DataFrame(records)
    if not df.empty:
        df = df.sort_values(["Categorie", "sequence", "frame"]).reset_index(drop=True)
    return df


@st.cache_data(show_spinner=False)
def compute_key_findings(df: pd.DataFrame) -> List[str]:
    """Generate factual, data-driven findings directly from the saved CSV (mirrors notebook `interpreter`)."""
    if df.empty:
        return []
    findings: List[str] = []
    methods = [m for m in METHOD_ORDER if m in df["methode"].unique()]
    f1_cat = df.pivot_table(index="Categorie", columns="methode", values="F1")[methods]

    # Global best method
    mean_f1 = df.groupby("methode")["F1"].mean().sort_values(ascending=False)
    best_m = mean_f1.index[0]
    findings.append(
        f"**{method_label(best_m)}** obtient la meilleure F-mesure moyenne globale (**{mean_f1.iloc[0]:.3f}**) "
        f"sur les {df['seq_id'].nunique()} séquences et remporte **{Counter(f1_cat.idxmax(axis=1))[best_m]}/{len(f1_cat)}** catégories."
    )

    # Fastest method
    mean_ms = df.groupby("methode")["ms_par_image"].mean().sort_values()
    fast_m = mean_ms.index[0]
    findings.append(
        f"**{method_label(fast_m)}** est la méthode la plus rapide avec **{mean_ms.iloc[0]:.1f} ms/image** "
        f"({1000.0 / mean_ms.iloc[0]:.1f} FPS), contre {mean_ms.loc[best_m]:.1f} ms/image pour {method_label(best_m)}."
    )

    # Hardest drop from baseline
    if "baseline" in f1_cat.index and len(f1_cat) > 1:
        diff = (f1_cat.drop(index="baseline") - f1_cat.loc["baseline"]).mean()
        worst_drop_m = diff.idxmin()
        findings.append(
            f"Par rapport à *Baseline*, **{method_label(worst_drop_m)}** subit la plus forte baisse moyenne de F1 "
            f"(**{diff[worst_drop_m]:+.3f}**) sur les catégories difficiles."
        )

    # Strongest vs hardest category
    cat_best = f1_cat.max(axis=1).sort_values(ascending=False)
    findings.append(
        f"La catégorie la mieux traitée est **{category_label(cat_best.index[0])}** (meilleur F1 = **{cat_best.iloc[0]:.3f}**) ; "
        f"la plus difficile est **{category_label(cat_best.index[-1])}** (meilleur F1 = **{cat_best.iloc[-1]:.3f}**)."
    )

    # Event-level alert precision
    ev = df.groupby("methode")[["evt_precision", "evt_rappel"]].mean()
    best_ev = ev["evt_precision"].idxmax()
    findings.append(
        f"Pour l'alerte par événement (matching 1-à-1, tolérance ±{TOLERANCE_EVT} images), **{method_label(best_ev)}** "
        f"offre la meilleure précision (**{ev.loc[best_ev, 'evt_precision']:.3f}**, rappel **{ev.loc[best_ev, 'evt_rappel']:.3f}**)."
    )
    return findings


def artifact_status() -> Dict[str, bool]:
    """Return availability flags for all expected saved output files."""
    return {
        "resultats_par_sequence.csv": CSV_SEQUENCE.exists(),
        "resultats_par_categorie.csv": CSV_CATEGORY.exists(),
        "f1_par_categorie.png": FIG_F1_CAT.exists(),
        "visu_masques.png": FIG_MASKS.exists(),
        "overlay_erreurs.png": FIG_OVERLAY.exists(),
        "pipeline_postraitement.png": FIG_PIPELINE.exists(),
        "results/alertes/ (71 JPG)": ALERTES_DIR.exists() and any(ALERTES_DIR.glob("*.jpg")),
    }
