"""Antarmuka web Streamlit untuk Kalkulator Matriks dan Hill Cipher.

Menyajikan tiga tab interaktif (Determinan & Invers, SPL Aturan Cramer,
dan Hill Cipher modulo 26) di atas logika Python murni pada paket core.
"""

from html import escape
from typing import Any

import streamlit as st

from core.hill_cipher import (
    MODULUS,
    decrypt,
    encrypt,
    inverse_key_matrix_mod26,
    validate_key_matrix,
)
from core.matrix_ops import (
    determinant,
    inverse_matrix,
    solve_cramer,
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');

:root {
    --bg-canvas: #F8F9FA;
    --bg-surface: #FFFFFF;
    --border-subtle: #E2E8F0;
    --border-strong: #CBD5E1;
    --accent-primary: #1B365D;
    --accent-hover: #122643;
    --accent-tint: #EEF2F7;
    --ink-primary: #111827;
    --ink-secondary: #475569;
    --ink-muted: #64748B;
    --valid-bg: #ECFDF5;
    --valid-border: #A7F3D0;
    --valid-ink: #065F46;
    --invalid-bg: #FEF2F2;
    --invalid-border: #FECACA;
    --invalid-ink: #991B1B;
}

#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
[data-testid="stToolbar"] { visibility: hidden; }
[data-testid="stDecoration"] { display: none; }
header[data-testid="stHeader"] {
    background: transparent;
    height: 1.5rem;
}

.stApp {
    background-color: var(--bg-canvas);
    color: var(--ink-primary);
    font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

.block-container {
    max-width: 1180px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

/* Batasi font UI pada kelas kustom agar ikon Material dan KaTeX tidak tertimpa */
.masthead,
.masthead-kicker,
.masthead-title,
.masthead-subtitle,
.section-label,
.sub-label,
.result-card-title,
.status-badge,
.status-panel,
.step-heading,
.step-caption,
.edu-note {
    font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

/* Izinkan scroll horizontal untuk rumus KaTeX panjang pada layar sempit */
.katex-display {
    overflow-x: auto;
    overflow-y: hidden;
    padding: 0.2rem 0;
    max-width: 100%;
}

.masthead {
    border-bottom: 1px solid var(--border-subtle);
    padding-bottom: 1.1rem;
    margin-bottom: 1.4rem;
}

.masthead-kicker {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.11em;
    text-transform: uppercase;
    color: var(--accent-primary);
    margin: 0 0 0.3rem 0;
}

.masthead-title {
    font-size: 1.75rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--ink-primary);
    margin: 0 0 0.25rem 0;
    line-height: 1.2;
}

.masthead-subtitle {
    font-size: 0.94rem;
    color: var(--ink-secondary);
    margin: 0;
    line-height: 1.45;
}

div[data-baseweb="tab-list"] {
    gap: 0.25rem;
    overflow-x: auto;
    scrollbar-width: thin;
}

button[data-baseweb="tab"] {
    font-size: 0.9rem;
    font-weight: 500;
    color: var(--ink-secondary);
    padding: 0.65rem 1.05rem;
    background: transparent;
    white-space: nowrap;
}

button[data-baseweb="tab"]:hover {
    color: var(--accent-primary);
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: var(--accent-primary);
    font-weight: 600;
}

div[data-baseweb="tab-highlight"] {
    background-color: var(--accent-primary);
}

div[data-baseweb="tab-border"] {
    background-color: var(--border-subtle);
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 6px;
    padding: 0.25rem;
}

.section-label {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--ink-muted);
    margin: 0 0 0.5rem 0;
}

.sub-label {
    font-size: 0.82rem;
    font-weight: 600;
    color: var(--ink-primary);
    margin: 0.85rem 0 0.35rem 0;
}

.result-card-header {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem 0.75rem;
    border-bottom: 1px solid var(--border-subtle);
    padding-bottom: 0.65rem;
    margin-bottom: 0.85rem;
}

.result-card-title {
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: var(--ink-secondary);
    margin: 0;
}

.status-badge {
    display: inline-block;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.03em;
    padding: 0.2rem 0.55rem;
    border-radius: 4px;
    border: 1px solid transparent;
    white-space: nowrap;
}

.status-badge-valid {
    background-color: var(--valid-bg);
    border-color: var(--valid-border);
    color: var(--valid-ink);
}

.status-badge-invalid {
    background-color: var(--invalid-bg);
    border-color: var(--invalid-border);
    color: var(--invalid-ink);
}

.status-panel {
    border-radius: 5px;
    padding: 0.65rem 0.85rem;
    font-size: 0.84rem;
    line-height: 1.45;
    margin-top: 0.75rem;
    margin-bottom: 0.5rem;
    border: 1px solid transparent;
}

.status-panel-valid {
    background-color: var(--valid-bg);
    border-color: var(--valid-border);
    color: var(--valid-ink);
}

.status-panel-invalid {
    background-color: var(--invalid-bg);
    border-color: var(--invalid-border);
    color: var(--invalid-ink);
}

.mono-output {
    font-family: 'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 1.35rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    color: var(--accent-primary);
    background-color: var(--accent-tint);
    border: 1px solid var(--border-strong);
    border-radius: 5px;
    padding: 0.85rem 1rem;
    word-break: break-all;
    margin: 0.35rem 0 0.85rem 0;
}

.meta-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 0.6rem;
    margin-top: 0.4rem;
    margin-bottom: 0.75rem;
}

.meta-item {
    background-color: var(--bg-canvas);
    border: 1px solid var(--border-subtle);
    border-radius: 4px;
    padding: 0.5rem 0.7rem;
}

.meta-key {
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--ink-muted);
    margin: 0 0 0.18rem 0;
}

.meta-val {
    font-family: 'IBM Plex Mono', ui-monospace, monospace;
    font-size: 0.85rem;
    font-weight: 500;
    color: var(--ink-primary);
    margin: 0;
    word-break: break-all;
}

.col-header {
    font-family: 'IBM Plex Mono', ui-monospace, monospace;
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--ink-muted);
    text-align: center;
    padding-bottom: 0.25rem;
}

.eq-sep {
    font-family: 'IBM Plex Mono', ui-monospace, monospace;
    font-size: 1rem;
    font-weight: 600;
    color: var(--ink-muted);
    text-align: center;
    padding-top: 0.45rem;
}

/* Sembunyikan tombol +/- agar angka pada grid matriks 3x3 tidak terpotong */
div[data-testid="stNumberInput"] button[data-testid="stNumberInputStepDown"],
div[data-testid="stNumberInput"] button[data-testid="stNumberInputStepUp"] {
    display: none;
}

div[data-testid="stNumberInput"] input {
    font-family: 'IBM Plex Mono', ui-monospace, monospace;
    font-variant-numeric: tabular-nums;
    text-align: center;
    font-weight: 500;
    font-size: 0.9rem;
    padding: 0.35rem 0.25rem;
}

div[data-testid="stTextArea"] textarea {
    font-family: 'IBM Plex Mono', ui-monospace, monospace;
    font-size: 0.9rem;
}

div.stButton > button {
    border-radius: 5px;
    font-size: 0.8rem;
    font-weight: 500;
    padding: 0.38rem 0.6rem;
    border: 1px solid var(--border-strong);
    background-color: var(--bg-surface);
    color: var(--ink-primary);
    transition: background-color 0.15s ease, border-color 0.15s ease;
}

div.stButton > button:hover {
    border-color: var(--accent-primary);
    color: var(--accent-primary);
    background-color: var(--accent-tint);
}

div.stButton > button[kind="primary"] {
    background-color: var(--accent-primary);
    border-color: var(--accent-primary);
    color: #FFFFFF;
}

div.stButton > button[kind="primary"]:hover {
    background-color: var(--accent-hover);
    border-color: var(--accent-hover);
    color: #FFFFFF;
}

/* Terapkan border pada elemen details agar tidak muncul border ganda */
div[data-testid="stExpander"] > details {
    background-color: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 6px;
}

div[data-testid="stExpander"] summary {
    font-size: 0.86rem;
    font-weight: 600;
    color: var(--accent-primary);
}

.step-heading {
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: var(--accent-primary);
    border-bottom: 1px solid var(--border-subtle);
    padding-bottom: 0.25rem;
    margin: 1rem 0 0.6rem 0;
}

.step-heading-first {
    margin-top: 0.2rem;
}

.step-caption {
    font-size: 0.84rem;
    color: var(--ink-secondary);
    margin: 0.35rem 0 0.2rem 0;
}

.edu-note {
    background-color: #F8FAFC;
    border-left: 3px solid var(--accent-primary);
    border-radius: 0 4px 4px 0;
    padding: 0.5rem 0.75rem;
    font-size: 0.83rem;
    line-height: 1.48;
    color: #334155;
    margin: 0.35rem 0 0.65rem 0;
}

@media (max-width: 768px) {
    .block-container {
        padding-top: 1rem;
        padding-left: 1rem;
        padding-right: 1rem;
        padding-bottom: 2rem;
    }

    .masthead-title {
        font-size: 1.35rem;
    }

    .masthead-subtitle {
        font-size: 0.86rem;
    }

    button[data-baseweb="tab"] {
        font-size: 0.82rem;
        padding: 0.5rem 0.7rem;
    }

    .mono-output {
        font-size: 1.05rem;
        letter-spacing: 0.08em;
        padding: 0.65rem 0.8rem;
    }

    .meta-grid {
        grid-template-columns: 1fr;
    }
}
</style>
"""

DET_PRESETS: dict[int, dict[str, list[list[int]]]] = {
    2: {
        "invertible": [[4, 7], [2, 6]],
        "singular": [[2, 4], [1, 2]],
        "zero": [[0, 0], [0, 0]],
    },
    3: {
        "invertible": [[2, -1, 0], [-1, 2, -1], [0, -1, 2]],
        "singular": [[1, 2, 3], [4, 5, 6], [7, 8, 9]],
        "zero": [[0, 0, 0], [0, 0, 0], [0, 0, 0]],
    },
}

CRAMER_PRESETS: dict[int, dict[str, tuple[list[list[int]], list[int]]]] = {
    2: {
        "solvable": ([[2, 1], [1, -1]], [5, 1]),
        "singular": ([[2, 4], [1, 2]], [6, 3]),
        "zero": ([[0, 0], [0, 0]], [0, 0]),
    },
    3: {
        "solvable": ([[1, 1, 1], [2, -1, 1], [1, 2, -1]], [6, 3, 2]),
        "singular": ([[1, 2, 3], [4, 5, 6], [7, 8, 9]], [1, 2, 3]),
        "zero": ([[0, 0, 0], [0, 0, 0], [0, 0, 0]], [0, 0, 0]),
    },
}

HILL_PRESETS: dict[int, dict[str, tuple[str, list[list[int]]]]] = {
    2: {
        "valid": ("ALJABAR", [[5, 8], [17, 3]]),
        "invalid": ("ALJABAR", [[2, 0], [0, 1]]),
    },
    3: {
        "valid": ("UNIKU", [[6, 24, 1], [13, 16, 10], [20, 17, 15]]),
        "invalid": ("UNIKU", [[2, 4, 6], [1, 2, 3], [0, 1, 2]]),
    },
}


def format_decimal(value: float | int) -> str:
    """Memformat bilangan hingga 4 angka di belakang koma tanpa nol berlebih."""
    if isinstance(value, int) or (isinstance(value, float) and value.is_integer()):
        return str(int(value))
    formatted = f"{value:.4f}".rstrip("0").rstrip(".")
    return "0" if formatted == "-0" else formatted


def fraction_str_to_latex(fraction_text: str) -> str:
    """Mengubah string pecahan seperti '-3/5' menjadi ekspresi LaTeX '-\\frac{3}{5}'."""
    cleaned_text = fraction_text.strip()
    if "/" not in cleaned_text:
        return cleaned_text
    numerator_text, denominator_text = cleaned_text.split("/", 1)
    numerator = int(numerator_text)
    denominator = int(denominator_text)
    if numerator < 0:
        return rf"-\frac{{{abs(numerator)}}}{{{denominator}}}"
    return rf"\frac{{{numerator}}}{{{denominator}}}"


def matrix_to_latex(
    matrix: list[list[Any]],
    latex_env: str = "bmatrix",
    is_fraction: bool = False,
) -> str:
    """Mengonversi matriks 2D menjadi string LaTeX sesuai lingkungan yang dipilih."""
    rows_latex: list[str] = []
    for row in matrix:
        formatted_cells: list[str] = []
        for cell in row:
            if is_fraction:
                formatted_cells.append(fraction_str_to_latex(str(cell)))
            elif isinstance(cell, float):
                formatted_cells.append(format_decimal(cell))
            else:
                formatted_cells.append(str(cell))
        rows_latex.append(" & ".join(formatted_cells))
    body = r" \\ ".join(rows_latex)
    return rf"\begin{{{latex_env}}} {body} \end{{{latex_env}}}"


def vector_to_latex(vector: list[Any], latex_env: str = "bmatrix") -> str:
    """Mengonversi vektor kolom menjadi string LaTeX."""
    items = [
        format_decimal(value) if isinstance(value, float) else str(value)
        for value in vector
    ]
    body = r" \\ ".join(items)
    return rf"\begin{{{latex_env}}} {body} \end{{{latex_env}}}"


def spl_to_latex(coeff_matrix: list[list[int]], constants: list[int]) -> str:
    """Menyusun sistem persamaan linear ke lingkungan LaTeX cases dengan variabel x_1, x_2, ..."""
    order = len(coeff_matrix)
    variable_names = [f"x_{index + 1}" for index in range(order)]
    lines: list[str] = []

    for row, rhs in zip(coeff_matrix, constants):
        terms: list[str] = []
        for coefficient, variable_name in zip(row, variable_names):
            if coefficient == 0:
                continue
            abs_coefficient = abs(coefficient)
            coefficient_text = "" if abs_coefficient == 1 else str(abs_coefficient)
            term = f"{coefficient_text}{variable_name}"
            if not terms:
                terms.append(f"-{term}" if coefficient < 0 else term)
            else:
                sign = " - " if coefficient < 0 else " + "
                terms.append(f"{sign}{term}")
        lhs = "".join(terms) if terms else "0"
        lines.append(f"{lhs} = {rhs}")

    body = r" \\ ".join(lines)
    return rf"\begin{{cases}} {body} \end{{cases}}"


def render_determinant_steps_latex(
    det_result: dict[str, Any],
    matrix_label: str = "A",
) -> None:
    """Merender langkah perhitungan determinan det(A) / |A| dalam LaTeX beserta penjelasannya."""
    order = det_result["order"]
    matrix = det_result["matrix"]
    steps = det_result["steps"]

    if order == 2:
        elem_a, elem_b = matrix[0][0], matrix[0][1]
        elem_c, elem_d = matrix[1][0], matrix[1][1]
        st.markdown(
            f"""
            <div class="edu-note">
                Untuk matriks 2×2, <strong>determinan</strong> (<code>det({matrix_label})</code> atau
                <code>|{matrix_label}|</code>) dihitung langsung dengan rumus
                <strong>ad − bc</strong> (selisih hasil kali diagonal utama dan diagonal samping).
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.latex(
            rf"\det({matrix_label}) = |{matrix_label}| = {matrix_to_latex(matrix, latex_env='vmatrix')} = ad - bc"
        )
        st.latex(
            rf"\det({matrix_label}) = ({elem_a})({elem_d}) - ({elem_b})({elem_c}) = "
            rf"{elem_a * elem_d} - ({elem_b * elem_c}) = {det_result['determinant']}"
        )
        return

    st.markdown(
        f"""
        <div class="edu-note">
            Untuk matriks 3×3, <strong>determinan</strong> (<code>det({matrix_label})</code> atau
            <code>|{matrix_label}|</code>) dihitung menggunakan <strong>ekspansi kofaktor sepanjang baris ke-1</strong>
            dengan pola tanda <strong>(+ , − , +)</strong>.
            <strong>Minor (<code>M_ij</code>)</strong> adalah determinan submatriks 2×2 setelah menghapus baris ke-<em>i</em>
            dan kolom ke-<em>j</em>, sedangkan <strong>Kofaktor (<code>C_ij</code>)</strong> adalah hasil kali Minor
            dengan tanda <code>(-1)^(i+j)</code>.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.latex(
        rf"\det({matrix_label}) = |{matrix_label}| = {matrix_to_latex(matrix, latex_env='vmatrix')}"
    )

    expansion_parts = []
    for step in steps:
        element = step["element"]
        element_latex = f"({element})" if element < 0 else str(element)
        expansion_parts.append(rf"{element_latex} \cdot C_{{1,{step['col']}}}")
    st.latex(rf"\det({matrix_label}) = " + " + ".join(expansion_parts))

    for step in steps:
        col_number = step["col"]
        submatrix = step["submatrix"]
        sign_latex = "+" if step["sign"] > 0 else "-"
        submatrix_latex = matrix_to_latex(submatrix, latex_env="vmatrix")
        sub_a, sub_b = submatrix[0][0], submatrix[0][1]
        sub_c, sub_d = submatrix[1][0], submatrix[1][1]
        minor_calc = (
            rf"({sub_a})({sub_d}) - ({sub_b})({sub_c}) = "
            rf"{sub_a * sub_d} - ({sub_b * sub_c}) = {step['minor']}"
        )
        st.markdown(
            f"<p class='step-caption'>Elemen baris ke-1 kolom ke-{col_number} "
            f"(<code>a₁{col_number} = {step['element']}</code>): hapus baris ke-1 &amp; kolom ke-{col_number} "
            f"untuk Minor <code>M₁{col_number}</code>, lalu terapkan tanda <code>{sign_latex}</code> "
            f"untuk Kofaktor <code>C₁{col_number}</code>.</p>",
            unsafe_allow_html=True,
        )
        st.latex(
            rf"\begin{{aligned}}"
            rf"M_{{1,{col_number}}} &= {submatrix_latex} = {minor_calc} \\ "
            rf"C_{{1,{col_number}}} &= (-1)^{{1+{col_number}}} M_{{1,{col_number}}} = "
            rf"{sign_latex}({step['minor']}) = {step['cofactor']}"
            rf"\end{{aligned}}"
        )

    contributions = []
    for index, step in enumerate(steps):
        contribution = step["contribution"]
        if index == 0:
            contributions.append(str(contribution))
        elif contribution < 0:
            contributions.append(f"- {abs(contribution)}")
        else:
            contributions.append(f"+ {contribution}")

    multiplication_parts = []
    for step in steps:
        element_latex = f"({step['element']})" if step["element"] < 0 else str(step["element"])
        cofactor_latex = f"({step['cofactor']})" if step["cofactor"] < 0 else str(step["cofactor"])
        multiplication_parts.append(rf"{element_latex}\cdot{cofactor_latex}")

    st.latex(
        rf"\det({matrix_label}) = {' + '.join(multiplication_parts)} = "
        rf"{' '.join(contributions)} = {det_result['determinant']}"
    )


def render_cofactor_details_3x3(
    adjugate_result: dict[str, Any], matrix_label: str = "A"
) -> None:
    """Merender seluruh 9 elemen Minor M_ij dan Kofaktor C_ij untuk matriks 3x3 dalam LaTeX."""
    st.markdown(
        f"""
        <div class="edu-note">
            <strong>Minor (<code>M_ij</code>)</strong>: determinan submatriks 2×2 setelah menghapus baris ke-<em>i</em>
            dan kolom ke-<em>j</em> matriks <code>{matrix_label}</code>.<br/>
            <strong>Kofaktor (<code>C_ij</code>)</strong>: hasil kali Minor dengan tanda
            <code>(-1)^(i+j)</code> sesuai pola tanda <strong>(+ − +)</strong>.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p class='step-caption'>Pola Tanda Kofaktor <code>(-1)^(i+j)</code> untuk matriks 3×3:</p>",
        unsafe_allow_html=True,
    )
    st.latex(rf"\text{{Pola Tanda}} = {matrix_to_latex(adjugate_result['sign_pattern'])}")

    steps_by_row: dict[int, list[dict[str, Any]]] = {1: [], 2: [], 3: []}
    for step in adjugate_result["steps"]:
        steps_by_row[step["row"]].append(step)

    for row_number in (1, 2, 3):
        st.markdown(
            f"<p class='step-caption'><strong>Baris ke-{row_number}</strong> "
            f"(<code>C_{row_number}1</code>, <code>C_{row_number}2</code>, <code>C_{row_number}3</code>):</p>",
            unsafe_allow_html=True,
        )
        for step in steps_by_row[row_number]:
            row_idx, col_idx = step["row"], step["col"]
            submatrix = step["submatrix"]
            sub_a, sub_b = submatrix[0][0], submatrix[0][1]
            sub_c, sub_d = submatrix[1][0], submatrix[1][1]
            submatrix_latex = matrix_to_latex(submatrix, latex_env="vmatrix")
            sign_latex = "+" if step["sign"] > 0 else "-"
            st.latex(
                rf"\begin{{aligned}}"
                rf"M_{{{row_idx},{col_idx}}} &= {submatrix_latex} = "
                rf"({sub_a})({sub_d}) - ({sub_b})({sub_c}) = {step['minor']} \\ "
                rf"C_{{{row_idx},{col_idx}}} &= (-1)^{{{row_idx}+{col_idx}}} M_{{{row_idx},{col_idx}}} = "
                rf"{sign_latex}({step['minor']}) = {step['cofactor']}"
                rf"\end{{aligned}}"
            )

    minor_col, cofactor_col = st.columns(2, gap="small")
    with minor_col:
        st.markdown(
            "<p class='step-caption'>Ringkasan Matriks Minor <code>M</code>:</p>",
            unsafe_allow_html=True,
        )
        st.latex(rf"M = {matrix_to_latex(adjugate_result['minor_matrix'])}")
    with cofactor_col:
        st.markdown(
            "<p class='step-caption'>Ringkasan Matriks Kofaktor <code>C</code>:</p>",
            unsafe_allow_html=True,
        )
        st.latex(rf"C = {matrix_to_latex(adjugate_result['cofactor_matrix'])}")


def _render_inverse_formula_latex(
    inverse_result: dict[str, Any], adjugate_matrix: list[list[int]]
) -> None:
    """Merender rumus akhir invers matriks A^-1 dalam bentuk desimal dan pecahan."""
    st.markdown(
        """
        <div class="edu-note">
            Kalikan skalar <code>1 / det(A)</code> dengan matriks adjoin <code>Adj(A)</code>.
        </div>
        """,
        unsafe_allow_html=True,
    )
    determinant_value = inverse_result["determinant"]
    scalar_latex = (
        rf"-\frac{{1}}{{{abs(determinant_value)}}}"
        if determinant_value < 0
        else rf"\frac{{1}}{{{determinant_value}}}"
    )
    has_fraction = _has_non_integer_fraction(inverse_result["inverse_fractions"])
    st.latex(
        rf"A^{{-1}} = \frac{{1}}{{\det(A)}} \cdot \text{{Adj}}(A) "
        rf"= {scalar_latex} {matrix_to_latex(adjugate_matrix)}"
    )
    st.latex(rf"A^{{-1}} = {matrix_to_latex(inverse_result['inverse'])}")
    if has_fraction:
        st.latex(
            rf"A^{{-1}} = {matrix_to_latex(inverse_result['inverse_fractions'], is_fraction=True)}"
        )


def _ensure_matrix_state(prefix: str, default_matrix: list[list[int]]) -> None:
    """Menginisialisasi elemen default matriks di session_state jika belum tersedia."""
    for row_index, row in enumerate(default_matrix):
        for col_index, value in enumerate(row):
            state_key = f"{prefix}_{row_index}_{col_index}"
            if state_key not in st.session_state:
                st.session_state[state_key] = int(value)


def _ensure_vector_state(prefix: str, default_vector: list[int]) -> None:
    """Menginisialisasi elemen default vektor di session_state jika belum tersedia."""
    for index, value in enumerate(default_vector):
        state_key = f"{prefix}_{index}"
        if state_key not in st.session_state:
            st.session_state[state_key] = int(value)


def _apply_matrix_preset(
    prefix: str, matrix: list[list[int]], snapshot_key: str
) -> None:
    """Menerapkan nilai preset matriks ke session_state melalui callback on_click."""
    for row_index, row in enumerate(matrix):
        for col_index, value in enumerate(row):
            st.session_state[f"{prefix}_{row_index}_{col_index}"] = int(value)
    st.session_state[snapshot_key] = None


def _clear_matrix_state(prefix: str, order: int, snapshot_key: str) -> None:
    """Mengosongkan seluruh sel matriks dan menghapus hasil yang sudah dihitung."""
    for row_index in range(order):
        for col_index in range(order):
            st.session_state[f"{prefix}_{row_index}_{col_index}"] = None
    st.session_state[snapshot_key] = None


def _apply_cramer_preset(
    order: int,
    coeff_matrix: list[list[int]],
    constants: list[int],
    snapshot_key: str,
) -> None:
    """Menerapkan preset matriks koefisien dan vektor konstanta SPL ke session_state."""
    _apply_matrix_preset(f"cramer_{order}_a", coeff_matrix, snapshot_key)
    for index, value in enumerate(constants):
        st.session_state[f"cramer_{order}_b_{index}"] = int(value)


def _clear_cramer_state(order: int, snapshot_key: str) -> None:
    """Mengosongkan seluruh input SPL ordo tertentu dan menghapus hasilnya."""
    _clear_matrix_state(f"cramer_{order}_a", order, snapshot_key)
    for index in range(order):
        st.session_state[f"cramer_{order}_b_{index}"] = None


def _apply_hill_preset(
    order: int,
    text: str,
    key_matrix: list[list[int]],
    snapshot_key: str,
) -> None:
    """Menerapkan preset teks dan matriks kunci Hill Cipher ke session_state."""
    _apply_matrix_preset(f"hill_{order}_k", key_matrix, snapshot_key)
    st.session_state["hill_text"] = text
    st.session_state["hill_mode"] = "Enkripsi"


def _clear_hill_state(order: int, snapshot_key: str) -> None:
    """Mengosongkan matriks kunci, teks, dan mode Hill Cipher ke kondisi awal."""
    _clear_matrix_state(f"hill_{order}_k", order, snapshot_key)
    st.session_state["hill_text"] = ""
    st.session_state["hill_mode"] = "Enkripsi"


def _swap_hill_result_to_input(result_text: str, current_mode: str) -> None:
    """Menyalin hasil teks Hill Cipher ke kolom input dan membalik mode operasi."""
    st.session_state["hill_text"] = result_text
    st.session_state["hill_mode"] = (
        "Dekripsi" if current_mode == "Enkripsi" else "Enkripsi"
    )


def _has_non_integer_fraction(fractions_matrix: list[list[str]]) -> bool:
    """Memeriksa apakah matriks pecahan memiliki setidaknya satu elemen non-bulat."""
    return any("/" in str(cell) for row in fractions_matrix for cell in row)


def _freeze_matrix(matrix: list[list[int | None]]) -> tuple[tuple[int | None, ...], ...]:
    """Mengubah matriks input menjadi tuple immutable untuk membandingkan snapshot."""
    return tuple(tuple(row) for row in matrix)


def _render_waiting_result(title: str) -> None:
    """Merender kartu hasil kosong yang menunggu tombol Hitung ditekan."""
    with st.container(border=True):
        st.markdown(
            f"""
            <div class="result-card-header">
                <p class="result-card-title">{escape(title)}</p>
                <span class="status-badge">Belum Dihitung</span>
            </div>
            <div class="status-panel">
                Isi input lalu klik tombol <strong>Hitung</strong> untuk melihat hasil.
            </div>
            """,
            unsafe_allow_html=True,
        )


def _read_matrix_input(
    prefix: str, order: int, label_prefix: str
) -> list[list[int | None]]:
    """Merender grid input matriks persegi dan mengembalikan nilai bilangan bulat."""
    header_cols = st.columns(order, gap="small")
    for col_index, column in enumerate(header_cols):
        with column:
            st.markdown(
                f"<div class='col-header'>{label_prefix}<sub>·{col_index + 1}</sub></div>",
                unsafe_allow_html=True,
            )

    matrix: list[list[int | None]] = []
    for row_index in range(order):
        input_cols = st.columns(order, gap="small")
        row_values: list[int | None] = []
        for col_index, column in enumerate(input_cols):
            with column:
                cell_value = st.number_input(
                    f"{label_prefix}[{row_index + 1},{col_index + 1}]",
                    step=1,
                    format="%d",
                    key=f"{prefix}_{row_index}_{col_index}",
                    label_visibility="collapsed",
                )
                row_values.append(None if cell_value is None else int(cell_value))
        matrix.append(row_values)
    return matrix


def render_determinant_inverse_tab() -> None:
    """Merender antarmuka Tab 1 untuk perhitungan determinan dan invers matriks."""
    input_col, output_col = st.columns([5, 7], gap="large")

    with input_col:
        with st.container(border=True):
            st.markdown(
                "<p class='section-label'>Konfigurasi Matriks</p>",
                unsafe_allow_html=True,
            )
            order_label = st.radio(
                "Ordo Matriks",
                options=["2x2", "3x3"],
                horizontal=True,
                key="det_order_radio",
            )
            order = 2 if order_label == "2x2" else 3
            state_prefix = f"det_{order}"
            _ensure_matrix_state(state_prefix, DET_PRESETS[order]["invertible"])

            st.markdown(
                "<p class='sub-label'>Preset Contoh</p>",
                unsafe_allow_html=True,
            )
            preset_inv_col, preset_sing_col = st.columns(
                [1.25, 1.15], gap="small"
            )
            with preset_inv_col:
                st.button(
                    "Contoh Invertibel",
                    key="det_btn_inv",
                    use_container_width=True,
                    on_click=_apply_matrix_preset,
                    args=(state_prefix, DET_PRESETS[order]["invertible"], "det_snapshot"),
                )
            with preset_sing_col:
                st.button(
                    "Contoh Singular",
                    key="det_btn_sing",
                    use_container_width=True,
                    on_click=_apply_matrix_preset,
                    args=(state_prefix, DET_PRESETS[order]["singular"], "det_snapshot"),
                )

            st.markdown(
                "<p class='sub-label'>Elemen Matriks A (bilangan bulat)</p>",
                unsafe_allow_html=True,
            )
            matrix_a_raw = _read_matrix_input(state_prefix, order, "a")
            det_action_col, det_reset_col = st.columns(2, gap="small")
            with det_action_col:
                det_hitung_clicked = st.button(
                    "Hitung",
                    key="det_btn_hitung",
                    type="primary",
                    width="stretch",
                )
            with det_reset_col:
                st.button(
                    "Reset",
                    key="det_btn_reset",
                    on_click=_clear_matrix_state,
                    args=(state_prefix, order, "det_snapshot"),
                    width="stretch",
                )

    det_signature = (order, _freeze_matrix(matrix_a_raw))
    if det_hitung_clicked:
        st.session_state["det_snapshot"] = det_signature

    if st.session_state.get("det_snapshot") != det_signature:
        with output_col:
            _render_waiting_result(f"Ringkasan Hasil · Ordo {order}×{order}")
        return

    if any(value is None for row in matrix_a_raw for value in row):
        with output_col:
            with st.container(border=True):
                st.markdown(
                    f"""
                    <div class="result-card-header">
                        <p class="result-card-title">Ringkasan Hasil · Ordo {order}×{order}</p>
                        <span class="status-badge status-badge-invalid">Input Tidak Lengkap</span>
                    </div>
                    <div class="status-panel status-panel-invalid">
                        <strong>Input Matriks Belum Lengkap:</strong> Isi semua elemen matriks A terlebih dahulu, lalu klik <strong>Hitung</strong>.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        return

    matrix_a: list[list[int]] = [
        [int(value) for value in row if value is not None] for row in matrix_a_raw
    ]
    det_result: dict[str, Any] | None = None
    inverse_result: dict[str, Any] | None = None
    runtime_error: str | None = None
    try:
        det_result = determinant(matrix_a)
        inverse_result = inverse_matrix(matrix_a, decimals=4)
    except ValueError as error:
        runtime_error = str(error)

    with output_col:
        if runtime_error is not None or det_result is None or inverse_result is None:
            with st.container(border=True):
                st.markdown(
                    f"""
                    <div class="result-card-header">
                        <p class="result-card-title">Ringkasan Hasil · Ordo {order}×{order}</p>
                        <span class="status-badge status-badge-invalid">Input Tidak Valid</span>
                    </div>
                    <div class="status-panel status-panel-invalid">
                        <strong>Input Matriks Ditolak:</strong> {escape(runtime_error or 'Format matriks tidak valid.')}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            return

        badge_class = (
            "status-badge-valid"
            if inverse_result["is_invertible"]
            else "status-badge-invalid"
        )
        badge_text = (
            "Matriks Invertibel"
            if inverse_result["is_invertible"]
            else "Matriks Singular"
        )

        with st.container(border=True):
            st.markdown(
                f"""
                <div class="result-card-header">
                    <p class="result-card-title">Ringkasan Hasil · Ordo {order}×{order}</p>
                    <span class="status-badge {badge_class}">{badge_text}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            matrix_col, determinant_col = st.columns([1.15, 1])
            with matrix_col:
                st.markdown(
                    "<p class='section-label'>Matriks Input (A)</p>",
                    unsafe_allow_html=True,
                )
                st.latex(rf"A = {matrix_to_latex(matrix_a)}")
            with determinant_col:
                st.markdown(
                    "<p class='section-label'>Determinan — det(A) atau |A|</p>",
                    unsafe_allow_html=True,
                )
                st.latex(rf"\det(A) = |A| = {det_result['determinant']}")

            if inverse_result["is_invertible"]:
                has_fraction = _has_non_integer_fraction(
                    inverse_result["inverse_fractions"]
                )
                st.markdown(
                    "<p class='section-label' style='margin-top:0.6rem;'>Bentuk Desimal</p>",
                    unsafe_allow_html=True,
                )
                st.latex(rf"A^{{-1}} = {matrix_to_latex(inverse_result['inverse'])}")
                if has_fraction:
                    st.markdown(
                        "<p class='section-label' style='margin-top:0.35rem;'>Bentuk Pecahan</p>",
                        unsafe_allow_html=True,
                    )
                    st.latex(
                        rf"A^{{-1}} = {matrix_to_latex(inverse_result['inverse_fractions'], is_fraction=True)}"
                    )
            else:
                st.markdown(
                    """
                    <div class="status-panel status-panel-invalid">
                        <strong>Matriks Singular (det(A) = 0):</strong>
                        Matriks tidak memiliki invers karena rumus invers memerlukan pembagian
                        1 / det(A) yang tidak terdefinisi saat det(A) = 0.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with st.expander("Lihat Langkah Penyelesaian Detail"):
            if order == 2:
                st.markdown(
                    "<p class='step-heading step-heading-first'>Langkah 1 — Determinan Matriks 2×2 (det(A) atau |A|)</p>",
                    unsafe_allow_html=True,
                )
                render_determinant_steps_latex(det_result, matrix_label="A")

                if inverse_result["is_invertible"]:
                    elem_a, elem_b = matrix_a[0][0], matrix_a[0][1]
                    elem_c, elem_d = matrix_a[1][0], matrix_a[1][1]
                    adjugate_matrix = inverse_result["adjugate_matrix"]
                    st.markdown(
                        "<p class='step-heading'>Langkah 2 — Matriks Adjoin Adj(A)</p>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(
                        """
                        <div class="edu-note">
                            Untuk ordo 2×2, <strong>Adjoin (<code>Adj(A)</code>)</strong> — yaitu hasil transpose
                            matriks kofaktor — diperoleh secara langsung dengan
                            <strong>menukar posisi elemen diagonal utama (<em>a</em> dan <em>d</em>)</strong>
                            serta <strong>mengubah tanda elemen diagonal lainnya (<em>b</em> menjadi −<em>b</em>
                            dan <em>c</em> menjadi −<em>c</em>)</strong>.
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    st.latex(
                        rf"\text{{Adj}}(A) = \begin{{bmatrix}} d & -b \\ -c & a \end{{bmatrix}} "
                        rf"= \begin{{bmatrix}} {elem_d} & {-elem_b} \\ {-elem_c} & {elem_a} \end{{bmatrix}} "
                        rf"= {matrix_to_latex(adjugate_matrix)}"
                    )

                    st.markdown(
                        "<p class='step-heading'>Langkah 3 — Invers Matriks A⁻¹</p>",
                        unsafe_allow_html=True,
                    )
                    _render_inverse_formula_latex(inverse_result, adjugate_matrix)
                else:
                    st.markdown(
                        "<p class='step-heading'>Langkah 2 — Pemeriksaan Keterbalikan</p>",
                        unsafe_allow_html=True,
                    )
                    st.latex(
                        r"\det(A) = 0 \implies A^{-1} \text{ tidak terdefinisi (matriks singular)}"
                    )
            else:
                st.markdown(
                    "<p class='step-heading step-heading-first'>Langkah 1 — Determinan via Ekspansi Kofaktor Baris ke-1</p>",
                    unsafe_allow_html=True,
                )
                render_determinant_steps_latex(det_result, matrix_label="A")

                if inverse_result["is_invertible"]:
                    adjugate_result = inverse_result["adjugate_result"]
                    st.markdown(
                        "<p class='step-heading'>Langkah 2 — Matriks Minor (M) dan Matriks Kofaktor (C)</p>",
                        unsafe_allow_html=True,
                    )
                    render_cofactor_details_3x3(adjugate_result, matrix_label="A")

                    st.markdown(
                        "<p class='step-heading'>Langkah 3 — Matriks Adjoin Adj(A) = Cᵀ</p>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(
                        """
                        <div class="edu-note">
                            <strong>Adjoin (<code>Adj(A)</code>)</strong> adalah hasil
                            <strong>transpose</strong> dari matriks kofaktor <code>C</code>,
                            yaitu menukar setiap baris menjadi kolom (baris ke-1 menjadi kolom ke-1, dst.).
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    st.latex(
                        rf"C = {matrix_to_latex(adjugate_result['cofactor_matrix'])} "
                        rf"\implies \text{{Adj}}(A) = C^T = {matrix_to_latex(adjugate_result['adjugate_matrix'])}"
                    )

                    st.markdown(
                        "<p class='step-heading'>Langkah 4 — Invers Matriks A⁻¹</p>",
                        unsafe_allow_html=True,
                    )
                    _render_inverse_formula_latex(
                        inverse_result, adjugate_result["adjugate_matrix"]
                    )
                else:
                    st.markdown(
                        "<p class='step-heading'>Langkah 2 — Pemeriksaan Keterbalikan</p>",
                        unsafe_allow_html=True,
                    )
                    st.latex(
                        r"\det(A) = 0 \implies A^{-1} \text{ tidak terdefinisi (matriks singular)}"
                    )


def render_cramer_tab() -> None:
    """Merender antarmuka Tab 2 untuk penyelesaian SPL menggunakan aturan Cramer."""
    input_col, output_col = st.columns([5, 7], gap="large")

    with input_col:
        with st.container(border=True):
            st.markdown(
                "<p class='section-label'>Konfigurasi Sistem Persamaan Linear</p>",
                unsafe_allow_html=True,
            )
            order_label = st.radio(
                "Ordo SPL",
                options=["2x2", "3x3"],
                horizontal=True,
                key="cramer_order_radio",
            )
            order = 2 if order_label == "2x2" else 3
            default_coeff, default_constants = CRAMER_PRESETS[order]["solvable"]
            coeff_prefix = f"cramer_{order}_a"
            constants_prefix = f"cramer_{order}_b"

            _ensure_matrix_state(coeff_prefix, default_coeff)
            _ensure_vector_state(constants_prefix, default_constants)

            st.markdown(
                "<p class='sub-label'>Preset Contoh</p>",
                unsafe_allow_html=True,
            )
            preset_sol_col, preset_sing_col = st.columns(
                [1.2, 1.15], gap="small"
            )
            with preset_sol_col:
                st.button(
                    "Contoh Solusi",
                    key="cramer_btn_sol",
                    use_container_width=True,
                    on_click=_apply_cramer_preset,
                    args=(order, *CRAMER_PRESETS[order]["solvable"], "cramer_snapshot"),
                )
            with preset_sing_col:
                st.button(
                    "Contoh Singular",
                    key="cramer_btn_sing",
                    use_container_width=True,
                    on_click=_apply_cramer_preset,
                    args=(order, *CRAMER_PRESETS[order]["singular"], "cramer_snapshot"),
                )

            st.markdown(
                "<p class='sub-label'>Matriks Augmented [ A | b ] (Koefisien A &amp; Konstanta b)</p>",
                unsafe_allow_html=True,
            )
            variable_labels = ["x₁", "x₂"] if order == 2 else ["x₁", "x₂", "x₃"]
            variable_latex_labels = [f"x_{index + 1}" for index in range(order)]
            solution_keys = ["x", "y"] if order == 2 else ["x", "y", "z"]
            column_weights = [1] * order + [0.28, 1]
            header_cols = st.columns(column_weights, gap="small")
            for index, label in enumerate(variable_labels):
                with header_cols[index]:
                    st.markdown(
                        f"<div class='col-header'>{label}</div>",
                        unsafe_allow_html=True,
                    )
            with header_cols[order]:
                st.markdown("<div class='col-header'>&nbsp;</div>", unsafe_allow_html=True)
            with header_cols[order + 1]:
                st.markdown("<div class='col-header'>b</div>", unsafe_allow_html=True)

            coeff_matrix_raw: list[list[int | None]] = []
            constants_raw: list[int | None] = []
            for row_index in range(order):
                row_cols = st.columns(column_weights, gap="small")
                row_values: list[int | None] = []
                for col_index in range(order):
                    with row_cols[col_index]:
                        cell_value = st.number_input(
                            f"a[{row_index + 1},{col_index + 1}]",
                            step=1,
                            format="%d",
                            key=f"{coeff_prefix}_{row_index}_{col_index}",
                            label_visibility="collapsed",
                        )
                        row_values.append(None if cell_value is None else int(cell_value))
                coeff_matrix_raw.append(row_values)
                with row_cols[order]:
                    st.markdown("<div class='eq-sep'>=</div>", unsafe_allow_html=True)
                with row_cols[order + 1]:
                    constant_value = st.number_input(
                        f"b[{row_index + 1}]",
                        step=1,
                        format="%d",
                        key=f"{constants_prefix}_{row_index}",
                        label_visibility="collapsed",
                    )
                    constants_raw.append(
                        None if constant_value is None else int(constant_value)
                    )

            cramer_action_col, cramer_reset_col = st.columns(2, gap="small")
            with cramer_action_col:
                cramer_hitung_clicked = st.button(
                    "Hitung",
                    key="cramer_btn_hitung",
                    type="primary",
                    width="stretch",
                )
            with cramer_reset_col:
                st.button(
                    "Reset",
                    key="cramer_btn_reset",
                    on_click=_clear_cramer_state,
                    args=(order, "cramer_snapshot"),
                    width="stretch",
                )

    cramer_signature = (
        order,
        _freeze_matrix(coeff_matrix_raw),
        tuple(constants_raw),
    )
    if cramer_hitung_clicked:
        st.session_state["cramer_snapshot"] = cramer_signature

    if st.session_state.get("cramer_snapshot") != cramer_signature:
        with output_col:
            _render_waiting_result(
                f"Hasil Penyelesaian · Aturan Cramer ({order}×{order})"
            )
        return

    if any(value is None for row in coeff_matrix_raw for value in row) or any(
        value is None for value in constants_raw
    ):
        with output_col:
            with st.container(border=True):
                st.markdown(
                    f"""
                    <div class="result-card-header">
                        <p class="result-card-title">Hasil Penyelesaian · Aturan Cramer ({order}×{order})</p>
                        <span class="status-badge status-badge-invalid">Input Tidak Lengkap</span>
                    </div>
                    <div class="status-panel status-panel-invalid">
                        <strong>Input SPL Belum Lengkap:</strong> Isi semua koefisien dan konstanta terlebih dahulu, lalu klik <strong>Hitung</strong>.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        return

    coeff_matrix: list[list[int]] = [
        [int(value) for value in row if value is not None]
        for row in coeff_matrix_raw
    ]
    constants: list[int] = [int(value) for value in constants_raw if value is not None]

    cramer_result: dict[str, Any] | None = None
    runtime_error: str | None = None
    try:
        cramer_result = solve_cramer(coeff_matrix, constants, decimals=4)
    except ValueError as error:
        runtime_error = str(error)

    with output_col:
        if runtime_error is not None or cramer_result is None:
            with st.container(border=True):
                st.markdown(
                    f"""
                    <div class="result-card-header">
                        <p class="result-card-title">Hasil Penyelesaian · Aturan Cramer ({order}×{order})</p>
                        <span class="status-badge status-badge-invalid">Input Tidak Valid</span>
                    </div>
                    <div class="status-panel status-panel-invalid">
                        <strong>Input SPL Ditolak:</strong> {escape(runtime_error or 'Format matriks atau vektor konstanta tidak valid.')}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            return

        badge_class = (
            "status-badge-valid"
            if cramer_result["is_solvable"]
            else "status-badge-invalid"
        )
        badge_text = (
            "Solusi Tunggal Ditemukan"
            if cramer_result["is_solvable"]
            else "Tidak Dapat Diselesaikan"
        )

        with st.container(border=True):
            st.markdown(
                f"""
                <div class="result-card-header">
                    <p class="result-card-title">Hasil Penyelesaian · Aturan Cramer ({order}×{order})</p>
                    <span class="status-badge {badge_class}">{badge_text}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            system_col, matrix_form_col = st.columns([1.15, 1])
            with system_col:
                st.markdown(
                    "<p class='section-label'>Sistem Persamaan Linear</p>",
                    unsafe_allow_html=True,
                )
                st.latex(spl_to_latex(coeff_matrix, constants))
            with matrix_form_col:
                st.markdown(
                    "<p class='section-label'>Bentuk Matriks (A · x = b)</p>",
                    unsafe_allow_html=True,
                )
                variables_vector_latex = vector_to_latex(variable_latex_labels)
                st.latex(
                    rf"{matrix_to_latex(coeff_matrix)} {variables_vector_latex} = {vector_to_latex(constants)}"
                )

            st.markdown(
                "<p class='step-caption'>Keterangan: <code>A</code> = Matriks Koefisien, "
                "<code>b</code> = Vektor Konstanta, <code>det(A)</code> atau <code>|A|</code> = Determinan Matriks Koefisien.</p>",
                unsafe_allow_html=True,
            )
            st.latex(rf"\det(A) = |A| = {cramer_result['determinant_A']}")

            if cramer_result["is_solvable"]:
                st.markdown(
                    "<p class='section-label' style='margin-top:0.5rem;'>Solusi Akhir (maks. 4 angka di belakang koma)</p>",
                    unsafe_allow_html=True,
                )
                solution_parts = []
                for index, solution_key in enumerate(solution_keys):
                    variable_latex = variable_latex_labels[index]
                    fraction_text = cramer_result["solution_fractions"][solution_key]
                    fraction_latex = fraction_str_to_latex(fraction_text)
                    decimal_latex = format_decimal(cramer_result["solution"][solution_key])
                    if "/" in fraction_text:
                        solution_parts.append(
                            rf"{variable_latex} = {fraction_latex} = {decimal_latex}"
                        )
                    else:
                        solution_parts.append(rf"{variable_latex} = {decimal_latex}")
                st.latex(r", \qquad ".join(solution_parts))
            else:
                st.markdown(
                    """
                    <div class="status-panel status-panel-invalid">
                        <strong>Aturan Cramer Tidak Dapat Digunakan (det(A) = 0):</strong>
                        Matriks Koefisien A bersifat singular sehingga SPL tidak memiliki
                        solusi tunggal (sistem bisa memiliki tak hingga solusi atau tidak memiliki solusi).
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with st.expander("Lihat Langkah Penyelesaian Detail"):
            st.markdown(
                "<p class='step-heading step-heading-first'>Langkah 1 — Matriks Koefisien A, Vektor Konstanta b, dan det(A)</p>",
                unsafe_allow_html=True,
            )
            coeff_col, constant_col = st.columns([1.2, 0.8], gap="small")
            with coeff_col:
                st.markdown(
                    "<p class='step-caption'><strong>Matriks Koefisien (A)</strong>:</p>",
                    unsafe_allow_html=True,
                )
                st.latex(rf"A = {matrix_to_latex(coeff_matrix)}")
            with constant_col:
                st.markdown(
                    "<p class='step-caption'><strong>Vektor Konstanta (b)</strong>:</p>",
                    unsafe_allow_html=True,
                )
                st.latex(rf"b = {vector_to_latex(constants)}")

            render_determinant_steps_latex(
                cramer_result["determinant_A_result"], matrix_label="A"
            )

            if cramer_result["is_solvable"]:
                det_a_value = cramer_result["determinant_A"]
                third_label = ", A₃" if order == 3 else ""
                st.markdown(
                    f"<p class='step-heading'>Langkah 2 — Membentuk Matriks Pengganti A₁, A₂{third_label} &amp; Determinannya</p>",
                    unsafe_allow_html=True,
                )
                for entry in cramer_result["sub_determinants"]:
                    column_number = entry["index"]
                    st.markdown(
                        f"""
                        <div class="edu-note">
                            <strong>Matriks Pengganti <code>A_{column_number}</code></strong> diperoleh dengan
                            mengganti <strong>kolom ke-{column_number}</strong> matriks <code>A</code>
                            menggunakan <strong>vektor konstanta <code>b</code></strong>.
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    st.latex(rf"A_{column_number} = {matrix_to_latex(entry['matrix'])}")
                    render_determinant_steps_latex(
                        entry["determinant_result"], matrix_label=f"A_{column_number}"
                    )

                st.markdown(
                    "<p class='step-heading'>Langkah 3 — Menentukan Nilai Masing-Masing Variabel</p>",
                    unsafe_allow_html=True,
                )
                st.markdown(
                    """
                    <div class="edu-note">
                        Sesuai <strong>Aturan Cramer</strong>, setiap variabel dihitung dengan membagi
                        determinan Matriks Pengganti dengan determinan Matriks Koefisien:
                        <code>x_i = det(A_i) / det(A)</code>.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                for entry in cramer_result["sub_determinants"]:
                    column_number = entry["index"]
                    variable_latex = f"x_{column_number}"
                    fraction_latex = fraction_str_to_latex(entry["value_fraction"])
                    decimal_latex = format_decimal(entry["value"])
                    suffix = (
                        rf" = {decimal_latex}" if "/" in entry["value_fraction"] else ""
                    )
                    st.latex(
                        rf"{variable_latex} = \frac{{\det(A_{column_number})}}{{\det(A)}} = "
                        rf"\frac{{{entry['determinant']}}}{{{det_a_value}}} = {fraction_latex}{suffix}"
                    )
            else:
                st.markdown(
                    "<p class='step-heading'>Langkah 2 — Pemeriksaan Syarat Aturan Cramer</p>",
                    unsafe_allow_html=True,
                )
                st.markdown(
                    """
                    <div class="edu-note">
                        Karena <code>det(A) = 0</code>, SPL <strong>tidak memiliki solusi tunggal</strong>
                        sehingga pembagian <code>det(A_i) / det(A)</code> tidak terdefinisi dan
                        Aturan Cramer tidak dapat dipakai.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.latex(
                    r"\det(A) = 0 \implies \text{Aturan Cramer tidak dapat digunakan}"
                )


def render_hill_cipher_tab() -> None:
    """Merender antarmuka Tab 3 untuk enkripsi dan dekripsi Hill Cipher modulo 26."""
    if "hill_text" not in st.session_state:
        st.session_state["hill_text"] = HILL_PRESETS[2]["valid"][0]
    if "hill_mode" not in st.session_state:
        st.session_state["hill_mode"] = "Enkripsi"

    input_col, output_col = st.columns([5, 7], gap="large")

    with input_col:
        with st.container(border=True):
            st.markdown(
                "<p class='section-label'>Konfigurasi Kunci &amp; Pesan</p>",
                unsafe_allow_html=True,
            )
            order_label = st.radio(
                "Ordo Matriks Kunci K",
                options=["2x2", "3x3"],
                horizontal=True,
                key="hill_order_radio",
            )
            order = 2 if order_label == "2x2" else 3
            key_prefix = f"hill_{order}_k"
            _ensure_matrix_state(key_prefix, HILL_PRESETS[order]["valid"][1])

            st.markdown(
                "<p class='sub-label'>Preset Demo</p>",
                unsafe_allow_html=True,
            )
            preset_valid_col, preset_invalid_col = st.columns(2, gap="small")
            with preset_valid_col:
                st.button(
                    "Contoh Demo",
                    key="hill_btn_valid",
                    use_container_width=True,
                    on_click=_apply_hill_preset,
                    args=(order, *HILL_PRESETS[order]["valid"], "hill_snapshot"),
                )
            with preset_invalid_col:
                st.button(
                    "Kunci Tidak Valid",
                    key="hill_btn_invalid",
                    use_container_width=True,
                    on_click=_apply_hill_preset,
                    args=(order, *HILL_PRESETS[order]["invalid"], "hill_snapshot"),
                )

            st.markdown(
                "<p class='sub-label'>Matriks Kunci K (bilangan bulat)</p>",
                unsafe_allow_html=True,
            )
            key_matrix_raw = _read_matrix_input(key_prefix, order, "k")

            st.markdown(
                "<p class='sub-label'>Mode &amp; Teks Pesan</p>",
                unsafe_allow_html=True,
            )
            mode = st.radio(
                "Operasi",
                options=["Enkripsi", "Dekripsi"],
                horizontal=True,
                key="hill_mode",
            )
            input_text = st.text_area(
                "Masukkan teks (spasi, angka, dan simbol akan dibersihkan; padding 'X' otomatis)",
                key="hill_text",
                height=90,
                placeholder="Contoh: ALJABAR atau UNIKU",
            )
            hill_action_col, hill_reset_col = st.columns(2, gap="small")
            with hill_action_col:
                hill_hitung_clicked = st.button(
                    "Hitung",
                    key="hill_btn_hitung",
                    type="primary",
                    width="stretch",
                )
            with hill_reset_col:
                st.button(
                    "Reset",
                    key="hill_btn_reset",
                    on_click=_clear_hill_state,
                    args=(order, "hill_snapshot"),
                    width="stretch",
                )

    hill_signature = (
        order,
        _freeze_matrix(key_matrix_raw),
        input_text,
        mode,
    )
    if hill_hitung_clicked:
        st.session_state["hill_snapshot"] = hill_signature

    if st.session_state.get("hill_snapshot") != hill_signature:
        with output_col:
            _render_waiting_result(f"Hasil {mode} · Modulo {MODULUS}")
        return

    if any(value is None for row in key_matrix_raw for value in row):
        with output_col:
            with st.container(border=True):
                st.markdown(
                    f"""
                    <div class="result-card-header">
                        <p class="result-card-title">Hasil {mode} · Modulo {MODULUS}</p>
                        <span class="status-badge status-badge-invalid">Input Tidak Lengkap</span>
                    </div>
                    <div class="status-panel status-panel-invalid">
                        <strong>Matriks Kunci Belum Lengkap:</strong> Isi semua elemen matriks kunci terlebih dahulu, lalu klik <strong>Hitung</strong>.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        return

    key_matrix: list[list[int]] = [
        [int(value) for value in row if value is not None] for row in key_matrix_raw
    ]
    key_validation: dict[str, Any] | None = None
    key_runtime_error: str | None = None
    try:
        key_validation = validate_key_matrix(key_matrix)
    except ValueError as error:
        key_runtime_error = str(error)

    cipher_result: dict[str, Any] | None = None
    cipher_error: str | None = None
    key_inverse_result: dict[str, Any] | None = None
    if key_validation is not None and key_validation["is_valid"]:
        try:
            key_inverse_result = inverse_key_matrix_mod26(key_matrix)
            if mode == "Enkripsi":
                cipher_result = encrypt(input_text, key_matrix)
            else:
                cipher_result = decrypt(input_text, key_matrix)
        except ValueError as error:
            cipher_error = str(error)

    with output_col:
        with st.container(border=True):
            if (
                key_runtime_error is not None
                or key_validation is None
                or not key_validation["is_valid"]
            ):
                badge_class = "status-badge-invalid"
                badge_text = "Kunci Tidak Valid"
            elif cipher_error is not None:
                badge_class = "status-badge-invalid"
                badge_text = "Teks Tidak Valid"
            else:
                badge_class = "status-badge-valid"
                badge_text = "Kunci Valid"

            card_title = f"Hasil {mode} · Modulo {MODULUS}"
            st.markdown(
                f"""
                <div class="result-card-header">
                    <p class="result-card-title">{card_title}</p>
                    <span class="status-badge {badge_class}">{badge_text}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if key_runtime_error is not None or key_validation is None:
                st.markdown(
                    f"""
                    <div class="status-panel status-panel-invalid">
                        <strong>Input Kunci Ditolak:</strong> {escape(key_runtime_error or 'Format matriks kunci tidak valid.')}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            elif not key_validation["is_valid"]:
                st.markdown(
                    f"""
                    <div class="status-panel status-panel-invalid">
                        <strong>Kunci Tidak Dapat Digunakan:</strong> {escape(key_validation['message'])}
                        Pilih matriks kunci dengan determinan relatif prima terhadap 26
                        (ganjil dan bukan kelipatan 13).
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.latex(rf"K = {matrix_to_latex(key_matrix)}")
            elif cipher_error is not None:
                st.markdown(
                    f"""
                    <div class="status-panel status-panel-invalid">
                        <strong>Teks Tidak Valid:</strong> {escape(cipher_error)}
                        Masukkan minimal satu huruf alfabet A–Z.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            elif cipher_result is not None:
                preprocessing = cipher_result["preprocessing"]
                result_label = (
                    "Ciphertext" if mode == "Enkripsi" else "Plaintext Hasil Dekripsi"
                )
                st.markdown(
                    f"<p class='section-label'>{result_label}</p>",
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f"<div class='mono-output'>{escape(cipher_result['result_text'])}</div>",
                    unsafe_allow_html=True,
                )

                st.button(
                    "Salin Hasil ke Input & Balik Mode",
                    key="hill_btn_swap",
                    on_click=_swap_hill_result_to_input,
                    args=(cipher_result["result_text"], mode),
                )

                st.markdown(
                    f"""
                    <div class="meta-grid">
                        <div class="meta-item">
                            <p class="meta-key">Teks Bersih (A–Z)</p>
                            <p class="meta-val">{escape(preprocessing['cleaned_text'])}</p>
                        </div>
                        <div class="meta-item">
                            <p class="meta-key">Padding 'X' Ditambahkan</p>
                            <p class="meta-val">{preprocessing['padding_added']} karakter</p>
                        </div>
                        <div class="meta-item">
                            <p class="meta-key">Teks Ter-padding</p>
                            <p class="meta-val">{escape(preprocessing['padded_text'])}</p>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                key_col, inverse_key_col = st.columns(2, gap="small")
                with key_col:
                    st.markdown(
                        "<p class='section-label'>Matriks Kunci (K)</p>",
                        unsafe_allow_html=True,
                    )
                    st.latex(rf"K = {matrix_to_latex(cipher_result['key_matrix'])}")
                with inverse_key_col:
                    st.markdown(
                        "<p class='section-label'>Invers Matriks Kunci (K⁻¹ mod 26)</p>",
                        unsafe_allow_html=True,
                    )
                    st.latex(
                        rf"K^{{-1}} \bmod 26 = {matrix_to_latex(cipher_result['inverse_key_matrix'])}"
                    )

                st.markdown(
                    "<p class='step-caption'>Keterangan simbol: <code>K</code> = Matriks Kunci, "
                    "<code>p</code> = Vektor Plaintext, <code>c</code> = Vektor Ciphertext "
                    "(pemetaan alfabet: <code>A=0, B=1, ..., Z=25</code>).</p>",
                    unsafe_allow_html=True,
                )

        if key_validation is not None:
            with st.expander("Lihat Langkah Penyelesaian Detail"):
                st.markdown(
                    "<p class='step-heading step-heading-first'>Langkah 1 — Validasi Matriks Kunci K (Modulo 26)</p>",
                    unsafe_allow_html=True,
                )
                render_determinant_steps_latex(
                    key_validation["determinant_result"], matrix_label="K"
                )
                st.latex(
                    rf"\det(K) \bmod {MODULUS} = {key_validation['determinant']} \bmod {MODULUS} "
                    rf"= {key_validation['determinant_mod26']}, \quad "
                    rf"\gcd(\det(K) \bmod {MODULUS}, {MODULUS}) = "
                    rf"\gcd({key_validation['determinant_mod26']}, {MODULUS}) = {key_validation['gcd']}"
                )
                st.markdown(
                    f"""
                    <div class="edu-note">
                        {escape(key_validation['reason_detail'])}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                if (
                    key_validation["is_valid"]
                    and cipher_result is not None
                    and key_inverse_result is not None
                ):
                    preprocessing = cipher_result["preprocessing"]
                    input_vector_symbol = "p" if mode == "Enkripsi" else "c"
                    input_vector_name = (
                        "Vektor Plaintext (p)"
                        if mode == "Enkripsi"
                        else "Vektor Ciphertext (c)"
                    )
                    output_vector_symbol = "c" if mode == "Enkripsi" else "p"
                    output_vector_name = (
                        "Vektor Ciphertext (c)"
                        if mode == "Enkripsi"
                        else "Vektor Plaintext (p)"
                    )

                    st.markdown(
                        "<p class='step-heading'>Langkah 2 — Persiapan Teks &amp; Konversi ke Vektor Angka</p>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(
                        f"""
                        <div class="edu-note">
                            <strong>Alur pra-pemrosesan:</strong><br/>
                            1. Teks asli: <code>{escape(preprocessing['original_text'])}</code><br/>
                            2. Teks bersih (huruf kapital A–Z, buang {preprocessing['removed_chars_count']} karakter non-alfabet):
                            <code>{escape(preprocessing['cleaned_text'])}</code><br/>
                            3. Penambahan padding <code>'X'</code>: <strong>{preprocessing['padding_added']} karakter</strong>
                            (agar panjang teks habis dibagi ordo matriks kunci {order}) →
                            <code>{escape(preprocessing['padded_text'])}</code><br/>
                            4. Pemetaan alfabet: <code>A=0, B=1, C=2, ..., Z=25</code> ke {input_vector_name}.
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    for mapping in preprocessing["block_mappings"]:
                        pairs_text = ", ".join(mapping["mapping_pairs"])
                        st.markdown(
                            f"<p class='step-caption'>Blok {mapping['block_index']}: "
                            f"<code>{escape(mapping['block'])}</code> ({pairs_text})</p>",
                            unsafe_allow_html=True,
                        )
                        st.latex(
                            rf"\mathbf{{{input_vector_symbol}}}_{mapping['block_index']} = "
                            rf"{vector_to_latex(mapping['numbers'])}"
                        )

                    if mode == "Enkripsi":
                        st.markdown(
                            "<p class='step-heading'>Langkah 3 — Proses Enkripsi per Blok (c = K · p mod 26)</p>",
                            unsafe_allow_html=True,
                        )
                        st.markdown(
                            """
                            <div class="edu-note">
                                Rumus enkripsi Hill Cipher: <strong><code>c = (K · p) mod 26</code></strong>,
                                di mana <code>K</code> adalah Matriks Kunci, <code>p</code> adalah Vektor Plaintext,
                                dan <code>c</code> adalah Vektor Ciphertext.
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        active_matrix = cipher_result["key_matrix"]
                    else:
                        st.markdown(
                            "<p class='step-heading'>Langkah 3 — Invers Kunci K⁻¹ mod 26 &amp; Dekripsi per Blok (p = K⁻¹ · c mod 26)</p>",
                            unsafe_allow_html=True,
                        )
                        st.markdown(
                            """
                            <div class="edu-note">
                                Untuk mendekripsi ciphertext, diperlukan <strong>Invers Matriks Kunci modulo 26</strong>
                                (<code>K⁻¹ mod 26</code>) dengan rumus
                                <code>K⁻¹ mod 26 = ((det(K))⁻¹ · Adj(K)) mod 26</code>.
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        st.markdown(
                            "<p class='step-caption'>a. Mencari invers modular determinan <code>(det(K))⁻¹ mod 26</code>:</p>",
                            unsafe_allow_html=True,
                        )
                        st.latex(
                            rf"{key_validation['determinant_mod26']} \cdot (\det(K))^{{-1}} \equiv 1 \pmod{{{MODULUS}}} "
                            rf"\implies (\det(K))^{{-1}} \bmod {MODULUS} = {key_inverse_result['det_mod_inverse']}"
                        )
                        st.markdown(
                            "<p class='step-caption'>b. Membentuk Matriks Adjoin <code>Adj(K)</code> (hasil transpose matriks kofaktor K) lalu mereduksi <code>mod 26</code>:</p>",
                            unsafe_allow_html=True,
                        )
                        st.latex(
                            rf"\text{{Adj}}(K) = {matrix_to_latex(key_inverse_result['adjugate_matrix'])} "
                            rf"\implies \text{{Adj}}(K) \bmod {MODULUS} = {matrix_to_latex(key_inverse_result['adjugate_mod26'])}"
                        )
                        st.markdown(
                            "<p class='step-caption'>c. Menghitung Matriks Kunci Invers <code>K⁻¹ mod 26</code>:</p>",
                            unsafe_allow_html=True,
                        )
                        st.latex(
                            rf"K^{{-1}} \bmod {MODULUS} = "
                            rf"\left({key_inverse_result['det_mod_inverse']} \cdot "
                            rf"{matrix_to_latex(key_inverse_result['adjugate_mod26'])}\right) \bmod {MODULUS} "
                            rf"= {matrix_to_latex(key_inverse_result['inverse_key_matrix'])}"
                        )
                        st.markdown(
                            """
                            <div class="edu-note">
                                Rumus dekripsi Hill Cipher: <strong><code>p = (K⁻¹ · c) mod 26</code></strong>,
                                di mana <code>K⁻¹</code> adalah Invers Matriks Kunci mod 26,
                                <code>c</code> adalah Vektor Ciphertext, dan <code>p</code> adalah Vektor Plaintext.
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        active_matrix = cipher_result["inverse_key_matrix"]

                    active_symbol = "K" if mode == "Enkripsi" else "K^{-1}"
                    for block in cipher_result["blocks"]:
                        block_number = block["block_index"]
                        output_pairs_text = ", ".join(block["output_mapping_pairs"])
                        st.markdown(
                            f"<p class='step-caption'><strong>Blok {block_number}</strong>: "
                            f"<code>{escape(block['input_block'])}</code> → "
                            f"{output_vector_name} ({output_pairs_text}) → "
                            f"<code>{escape(block['output_block'])}</code></p>",
                            unsafe_allow_html=True,
                        )
                        st.latex(
                            rf"\mathbf{{{output_vector_symbol}}}_{block_number} = "
                            rf"({active_symbol} \cdot \mathbf{{{input_vector_symbol}}}_{block_number}) \bmod {MODULUS} "
                            rf"= {matrix_to_latex(active_matrix)} {vector_to_latex(block['input_vector'])} \bmod {MODULUS}"
                        )
                        st.latex(
                            rf"= {vector_to_latex(block['raw_vector'])} \bmod {MODULUS} "
                            rf"\equiv {vector_to_latex(block['mod26_vector'])} \pmod{{{MODULUS}}} "
                            rf"\longrightarrow \text{{{block['output_block']}}}"
                        )
                elif not key_validation["is_valid"]:
                    st.latex(
                        rf"\gcd(\det(K) \bmod {MODULUS}, {MODULUS}) = {key_validation['gcd']} \neq 1 "
                        rf"\implies K^{{-1}} \bmod {MODULUS} \text{{ tidak ada}}"
                    )


def main() -> None:
    """Mengonfigurasi halaman Streamlit, menerapkan tema, dan menampilkan seluruh tab."""
    st.set_page_config(
        page_title="Kalkulator Matriks & Hill Cipher",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    st.markdown(
        """
        <div class="masthead">
            <p class="masthead-kicker">Aljabar Linear · Komputasi Simbolik &amp; Kriptografi</p>
            <h1 class="masthead-title">Kalkulator Matriks &amp; Hill Cipher</h1>
            <p class="masthead-subtitle">
                Determinan ekspansi kofaktor, invers metode adjoin, penyelesaian SPL aturan Cramer,
                serta enkripsi/dekripsi Hill Cipher modulo 26 dengan algoritma Python murni.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_det, tab_cramer, tab_hill = st.tabs(
        ["Determinan & Invers", "SPL Aturan Cramer", "Hill Cipher (Mod 26)"]
    )
    with tab_det:
        render_determinant_inverse_tab()
    with tab_cramer:
        render_cramer_tab()
    with tab_hill:
        render_hill_cipher_tab()


if __name__ == "__main__":
    main()
