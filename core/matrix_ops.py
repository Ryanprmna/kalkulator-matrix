"""Operasi matriks murni Python untuk ordo 2x2 dan 3x3 (tanpa NumPy).

Menyediakan validasi, determinan ekspansi kofaktor, adjoin, invers metode adjoin,
dan penyelesaian SPL aturan Cramer lengkap dengan data langkah perhitungan.
"""

from fractions import Fraction
from typing import Any


def validate_matrix(matrix: list[list[int]]) -> list[list[int]]:
    """Memvalidasi matriks persegi 2x2 atau 3x3 bertipe int dan mengembalikan salinannya."""
    if not isinstance(matrix, (list, tuple)) or len(matrix) not in (2, 3):
        raise ValueError(
            "Matriks harus berupa daftar 2D persegi berordo 2x2 atau 3x3."
        )

    order = len(matrix)
    validated_matrix: list[list[int]] = []

    for row_index, row in enumerate(matrix):
        if not isinstance(row, (list, tuple)) or len(row) != order:
            raise ValueError(
                f"Baris ke-{row_index + 1} harus memiliki {order} elemen agar "
                f"membentuk matriks persegi {order}x{order}."
            )
        validated_row: list[int] = []
        for col_index, value in enumerate(row):
            if not isinstance(value, int) or isinstance(value, bool):
                raise ValueError(
                    f"Elemen matriks pada posisi ({row_index + 1}, {col_index + 1}) "
                    "harus berupa bilangan bulat (int), bukan bool/float/teks."
                )
            validated_row.append(int(value))
        validated_matrix.append(validated_row)

    return validated_matrix


def validate_vector(vector: list[int], expected_size: int) -> list[int]:
    """Memvalidasi vektor konstanta int sepanjang expected_size (2 atau 3) dan mengembalikan salinannya."""
    if expected_size not in (2, 3):
        raise ValueError("Ukuran vektor yang didukung hanya 2 atau 3.")

    if not isinstance(vector, (list, tuple)) or len(vector) != expected_size:
        raise ValueError(
            f"Vektor konstanta harus memiliki tepat {expected_size} elemen."
        )

    validated_vector: list[int] = []
    for index, value in enumerate(vector):
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError(
                f"Elemen vektor ke-{index + 1} harus berupa bilangan bulat (int), "
                "bukan bool/float/teks."
            )
        validated_vector.append(int(value))

    return validated_vector


def get_submatrix(
    matrix: list[list[int]], row_to_remove: int, col_to_remove: int
) -> list[list[int]]:
    """Membentuk submatriks dengan menghapus baris dan kolom tertentu (indeks mulai dari 0)."""
    return [
        [value for col_index, value in enumerate(row) if col_index != col_to_remove]
        for row_index, row in enumerate(matrix)
        if row_index != row_to_remove
    ]


def transpose(matrix: list[list[int]]) -> list[list[int]]:
    """Menghitung transpose matriks 2D dan mengembalikan matriks baru."""
    row_count = len(matrix)
    col_count = len(matrix[0]) if row_count > 0 else 0
    return [
        [matrix[row_index][col_index] for row_index in range(row_count)]
        for col_index in range(col_count)
    ]


def replace_column(
    matrix: list[list[int]], col_index: int, vector: list[int]
) -> list[list[int]]:
    """Mengganti kolom ke-col_index pada matriks dengan vektor tanpa memutasi input."""
    replaced_matrix: list[list[int]] = []
    for row_index, row in enumerate(matrix):
        updated_row = list(row)
        updated_row[col_index] = vector[row_index]
        replaced_matrix.append(updated_row)
    return replaced_matrix


def multiply_matrix_vector(
    matrix: list[list[int]], vector: list[int]
) -> list[int]:
    """Mengalikan matriks dengan vektor kolom dan mengembalikan vektor hasil."""
    product_vector: list[int] = []
    for row in matrix:
        total = 0
        for matrix_element, vector_element in zip(row, vector):
            total += matrix_element * vector_element
        product_vector.append(total)
    return product_vector


def multiply_matrices(
    matrix_a: list[list[int]], matrix_b: list[list[int]]
) -> list[list[int]]:
    """Mengalikan dua matriks yang dimensinya kompatibel dan mengembalikan matriks hasil."""
    rows_a = len(matrix_a)
    cols_a = len(matrix_a[0]) if rows_a > 0 else 0
    rows_b = len(matrix_b)
    cols_b = len(matrix_b[0]) if rows_b > 0 else 0

    if cols_a != rows_b:
        raise ValueError(
            "Dimensi matriks tidak kompatibel untuk perkalian: "
            f"kolom A ({cols_a}) != baris B ({rows_b})."
        )

    product_matrix: list[list[int]] = []
    for row_index in range(rows_a):
        product_row: list[int] = []
        for col_index in range(cols_b):
            total = 0
            for inner_index in range(cols_a):
                total += matrix_a[row_index][inner_index] * matrix_b[inner_index][col_index]
            product_row.append(total)
        product_matrix.append(product_row)
    return product_matrix


def _determinant_2x2(matrix_2x2: list[list[int]]) -> int:
    """Menghitung determinan matriks 2x2 menggunakan rumus ad - bc."""
    return matrix_2x2[0][0] * matrix_2x2[1][1] - matrix_2x2[0][1] * matrix_2x2[1][0]


def _normalize_float(value: float, decimals: int) -> float:
    """Membulatkan nilai float hingga sejumlah desimal dan menormalkan -0.0 menjadi 0.0."""
    rounded = round(value, decimals)
    return 0.0 if rounded == 0 else rounded


def _format_signed_term(value: int, is_first: bool) -> str:
    """Memformat suku penjumlahan bertanda untuk penyusunan teks ekspresi."""
    if is_first:
        return str(value)
    if value < 0:
        return f"- {abs(value)}"
    return f"+ {value}"


def _format_minor_expression(submatrix: list[list[int]], minor_value: int) -> str:
    """Menyusun teks perhitungan minor dari submatriks 1x1 atau 2x2."""
    if len(submatrix) == 1:
        return f"|{submatrix[0][0]}| = {minor_value}"
    first, second = submatrix[0][0], submatrix[0][1]
    third, fourth = submatrix[1][0], submatrix[1][1]
    return (
        f"({first})({fourth}) - ({second})({third}) = "
        f"{first * fourth} - ({second * third}) = {minor_value}"
    )


def determinant(matrix: list[list[int]]) -> dict[str, Any]:
    """Menghitung determinan matriks 2x2 atau 3x3 via ekspansi kofaktor baris ke-1 beserta langkahnya."""
    validated_matrix = validate_matrix(matrix)
    order = len(validated_matrix)

    steps: list[dict[str, Any]] = []
    contributions: list[int] = []

    for col_index in range(order):
        element = validated_matrix[0][col_index]
        submatrix = get_submatrix(validated_matrix, 0, col_index)
        minor_value = submatrix[0][0] if order == 2 else _determinant_2x2(submatrix)
        minor_expression = _format_minor_expression(submatrix, minor_value)
        sign = 1 if col_index % 2 == 0 else -1
        sign_symbol = "+" if sign > 0 else "-"
        cofactor_value = sign * minor_value
        contribution = element * cofactor_value
        if order == 2:
            explanation = (
                f"Hapus baris ke-1 dan kolom ke-{col_index + 1} untuk memperoleh "
                f"Minor M_1{col_index + 1} = {minor_value}, lalu kalikan tanda "
                f"(-1)^(1+{col_index + 1}) = {sign_symbol}1 sehingga "
                f"Kofaktor C_1{col_index + 1} = {cofactor_value}."
            )
        else:
            explanation = (
                f"Minor M_1{col_index + 1} adalah determinan submatriks 2x2 setelah "
                f"menghapus baris ke-1 dan kolom ke-{col_index + 1} ({minor_expression}). "
                f"Kalikan tanda (-1)^(1+{col_index + 1}) = {sign_symbol}1 sesuai pola "
                f"tanda (+ - +) sehingga Kofaktor C_1{col_index + 1} = {cofactor_value}."
            )

        steps.append(
            {
                "row": 1,
                "col": col_index + 1,
                "element": element,
                "submatrix": submatrix,
                "minor": minor_value,
                "minor_expression": minor_expression,
                "sign": sign,
                "sign_symbol": sign_symbol,
                "cofactor": cofactor_value,
                "contribution": contribution,
                "explanation": explanation,
            }
        )
        contributions.append(contribution)

    determinant_value = sum(contributions)
    formula_2x2: str | None = None
    if order == 2:
        elem_a, elem_b = validated_matrix[0][0], validated_matrix[0][1]
        elem_c, elem_d = validated_matrix[1][0], validated_matrix[1][1]
        formula_2x2 = (
            f"det(A) = |A| = ad - bc = ({elem_a})({elem_d}) - ({elem_b})({elem_c}) = "
            f"{elem_a * elem_d} - ({elem_b * elem_c}) = {determinant_value}"
        )
        formula_expression = formula_2x2
        summary = (
            "Determinan matriks 2x2 dihitung dengan rumus det(A) = |A| = ad - bc. "
            f"Diperoleh det(A) = |A| = {determinant_value}."
        )
    else:
        terms_expression = " ".join(
            _format_signed_term(value, index == 0)
            for index, value in enumerate(contributions)
        )
        formula_expression = f"det(A) = |A| = {terms_expression} = {determinant_value}"
        summary = (
            "Determinan matriks 3x3 dihitung menggunakan ekspansi kofaktor sepanjang "
            f"baris ke-1 dengan pola tanda (+, -, +). Diperoleh det(A) = |A| = {determinant_value}."
        )

    return {
        "order": order,
        "matrix": validated_matrix,
        "determinant": determinant_value,
        "formula_2x2": formula_2x2,
        "steps": steps,
        "formula_expression": formula_expression,
        "summary": summary,
    }


def adjugate(matrix: list[list[int]]) -> dict[str, Any]:
    """Menghitung matriks minor, kofaktor, dan adjoin Adj(A) = C^T beserta langkah tiap elemen."""
    validated_matrix = validate_matrix(matrix)
    order = len(validated_matrix)

    minor_matrix: list[list[int]] = []
    cofactor_matrix: list[list[int]] = []
    steps: list[dict[str, Any]] = []
    sign_pattern = (
        [["+", "-"], ["-", "+"]]
        if order == 2
        else [["+", "-", "+"], ["-", "+", "-"], ["+", "-", "+"]]
    )

    for row_index in range(order):
        minor_row: list[int] = []
        cofactor_row: list[int] = []
        for col_index in range(order):
            submatrix = get_submatrix(validated_matrix, row_index, col_index)
            minor_value = submatrix[0][0] if order == 2 else _determinant_2x2(submatrix)
            minor_expression = _format_minor_expression(submatrix, minor_value)
            sign = 1 if (row_index + col_index) % 2 == 0 else -1
            sign_symbol = "+" if sign > 0 else "-"
            cofactor_value = sign * minor_value

            minor_row.append(minor_value)
            cofactor_row.append(cofactor_value)
            steps.append(
                {
                    "row": row_index + 1,
                    "col": col_index + 1,
                    "submatrix": submatrix,
                    "minor": minor_value,
                    "minor_expression": minor_expression,
                    "sign": sign,
                    "sign_symbol": sign_symbol,
                    "cofactor": cofactor_value,
                    "explanation": (
                        f"Hapus baris ke-{row_index + 1} dan kolom ke-{col_index + 1} "
                        f"untuk mendapat Minor M_{row_index + 1}{col_index + 1} = {minor_value}, "
                        f"lalu kalikan tanda (-1)^({row_index + 1}+{col_index + 1}) = {sign_symbol}1 "
                        f"sehingga Kofaktor C_{row_index + 1}{col_index + 1} = {cofactor_value}."
                    ),
                }
            )
        minor_matrix.append(minor_row)
        cofactor_matrix.append(cofactor_row)

    adjugate_matrix = transpose(cofactor_matrix)
    if order == 2:
        summary = (
            "Untuk matriks 2x2, matriks adjoin Adj(A) diperoleh dengan menukar elemen "
            "diagonal utama (a dan d) serta mengubah tanda elemen diagonal lainnya (b menjadi -b "
            "dan c menjadi -c), yang setara dengan transpose matriks kofaktor Adj(A) = C^T."
        )
    else:
        summary = (
            "Matriks adjoin Adj(A) diperoleh dari hasil transpose matriks kofaktor C "
            "(menukar baris menjadi kolom), yaitu Adj(A) = C^T."
        )

    return {
        "order": order,
        "matrix": validated_matrix,
        "sign_pattern": sign_pattern,
        "minor_matrix": minor_matrix,
        "cofactor_matrix": cofactor_matrix,
        "adjugate_matrix": adjugate_matrix,
        "steps": steps,
        "summary": summary,
    }


def inverse_matrix(matrix: list[list[int]], decimals: int = 4) -> dict[str, Any]:
    """Menghitung invers matriks 2x2 atau 3x3 dengan metode adjoin dalam bentuk desimal dan pecahan."""
    validated_matrix = validate_matrix(matrix)
    order = len(validated_matrix)
    det_result = determinant(validated_matrix)
    determinant_value = det_result["determinant"]

    if determinant_value == 0:
        error_message = "Matriks singular (det(A) = 0), tidak memiliki invers."
        return {
            "order": order,
            "matrix": validated_matrix,
            "is_invertible": False,
            "determinant": 0,
            "determinant_result": det_result,
            "inverse": None,
            "inverse_exact": None,
            "inverse_fractions": None,
            "minor_matrix": None,
            "cofactor_matrix": None,
            "adjugate_matrix": None,
            "adjugate_result": None,
            "steps": [
                {
                    "step": 1,
                    "title": "Menghitung Determinan Matriks A",
                    "description": det_result["formula_expression"],
                    "data": det_result,
                },
                {
                    "step": 2,
                    "title": "Pemeriksaan Keterbalikan",
                    "description": error_message,
                    "data": None,
                },
            ],
            "error": error_message,
        }

    adjugate_result = adjugate(validated_matrix)
    adjugate_matrix = adjugate_result["adjugate_matrix"]

    inverse_exact: list[list[float]] = []
    inverse_rounded: list[list[float]] = []
    inverse_fractions: list[list[str]] = []

    for row in adjugate_matrix:
        exact_row: list[float] = []
        rounded_row: list[float] = []
        fraction_row: list[str] = []
        for value in row:
            quotient = value / determinant_value
            exact_row.append(quotient)
            rounded_row.append(_normalize_float(quotient, decimals))
            fraction_row.append(str(Fraction(value, determinant_value)))
        inverse_exact.append(exact_row)
        inverse_rounded.append(rounded_row)
        inverse_fractions.append(fraction_row)

    adjugate_description = (
        "Menukar elemen diagonal utama (a dan d) serta mengubah tanda b dan c "
        "(setara transpose matriks kofaktor Adj(A) = C^T)."
        if order == 2
        else "Mentranspose matriks kofaktor C (tukar baris menjadi kolom): Adj(A) = C^T."
    )
    steps: list[dict[str, Any]] = [
        {
            "step": 1,
            "title": "Menghitung Determinan Matriks A (det(A) atau |A|)",
            "description": det_result["formula_expression"],
            "data": det_result,
        },
        {
            "step": 2,
            "title": "Membentuk Matriks Minor (M)",
            "description": (
                "Menghitung Minor M_ij yaitu determinan submatriks setelah menghapus "
                "baris ke-i dan kolom ke-j."
            ),
            "data": adjugate_result["minor_matrix"],
        },
        {
            "step": 3,
            "title": "Membentuk Matriks Kofaktor (C)",
            "description": (
                "Mengalikan setiap Minor M_ij dengan tanda (-1)^(i+j) sesuai pola "
                "tanda + - +: C_ij = (-1)^(i+j) * M_ij."
            ),
            "data": adjugate_result["cofactor_matrix"],
        },
        {
            "step": 4,
            "title": "Membentuk Matriks Adjoin Adj(A)",
            "description": adjugate_description,
            "data": adjugate_matrix,
        },
        {
            "step": 5,
            "title": "Menghitung Invers Matriks A^-1",
            "description": (
                f"Mengalikan Adj(A) dengan 1/det(A) = 1/{determinant_value} "
                f"(dibulatkan maksimal {decimals} angka di belakang koma)."
            ),
            "data": inverse_rounded,
        },
    ]

    return {
        "order": order,
        "matrix": validated_matrix,
        "is_invertible": True,
        "determinant": determinant_value,
        "determinant_result": det_result,
        "inverse": inverse_rounded,
        "inverse_exact": inverse_exact,
        "inverse_fractions": inverse_fractions,
        "minor_matrix": adjugate_result["minor_matrix"],
        "cofactor_matrix": adjugate_result["cofactor_matrix"],
        "adjugate_matrix": adjugate_matrix,
        "adjugate_result": adjugate_result,
        "steps": steps,
        "error": None,
    }


def solve_cramer(
    coeff_matrix: list[list[int]],
    constants: list[int],
    decimals: int = 4,
) -> dict[str, Any]:
    """Menyelesaikan SPL Ax = b berordo 2x2 atau 3x3 menggunakan aturan Cramer beserta langkahnya."""
    validated_matrix = validate_matrix(coeff_matrix)
    order = len(validated_matrix)
    validated_constants = validate_vector(constants, order)

    det_a_result = determinant(validated_matrix)
    det_a_value = det_a_result["determinant"]

    if det_a_value == 0:
        error_message = (
            "Determinan matriks koefisien bernilai 0 (det(A) = 0). "
            "Aturan Cramer tidak dapat digunakan karena sistem tidak memiliki solusi tunggal."
        )
        return {
            "order": order,
            "coeff_matrix": validated_matrix,
            "constants": validated_constants,
            "is_solvable": False,
            "determinant_A": 0,
            "determinant_A_result": det_a_result,
            "sub_determinants": [],
            "solution": None,
            "solution_vector": None,
            "solution_fractions": None,
            "steps": [
                {
                    "step": 1,
                    "title": "Menghitung Determinan Matriks Koefisien A (det(A) atau |A|)",
                    "description": det_a_result["formula_expression"],
                    "data": det_a_result,
                },
                {
                    "step": 2,
                    "title": "Pemeriksaan Syarat Aturan Cramer",
                    "description": error_message,
                    "data": None,
                },
            ],
            "error": error_message,
        }

    variable_names = ["x", "y"] if order == 2 else ["x", "y", "z"]
    variable_subscripts = [f"x_{index + 1}" for index in range(order)]
    sub_determinants: list[dict[str, Any]] = []
    solution: dict[str, float] = {}
    solution_by_index: dict[str, float] = {}
    solution_vector: list[float] = []
    solution_fractions: dict[str, str] = {}
    steps: list[dict[str, Any]] = [
        {
            "step": 1,
            "title": "Menghitung Determinan Matriks Koefisien A (det(A) atau |A|)",
            "description": (
                "Bentuk sistem ke dalam Matriks Koefisien A dan Vektor Konstanta b, "
                f"lalu hitung determinannya: {det_a_result['formula_expression']}."
            ),
            "data": det_a_result,
        }
    ]

    for col_index, variable_name in enumerate(variable_names):
        indexed_variable = variable_subscripts[col_index]
        replaced_matrix = replace_column(validated_matrix, col_index, validated_constants)
        det_ai_result = determinant(replaced_matrix)
        det_ai_value = det_ai_result["determinant"]
        exact_value = det_ai_value / det_a_value
        rounded_value = _normalize_float(exact_value, decimals)
        fraction_text = str(Fraction(det_ai_value, det_a_value))
        replacement_explanation = (
            f"Matriks Pengganti A_{col_index + 1} diperoleh dengan mengganti "
            f"kolom ke-{col_index + 1} matriks A menggunakan vektor konstanta b."
        )

        entry = {
            "index": col_index + 1,
            "variable": variable_name,
            "indexed_variable": indexed_variable,
            "matrix": replaced_matrix,
            "determinant": det_ai_value,
            "determinant_result": det_ai_result,
            "value_exact": exact_value,
            "value": rounded_value,
            "value_fraction": fraction_text,
            "replacement_explanation": replacement_explanation,
        }
        sub_determinants.append(entry)
        solution[variable_name] = rounded_value
        solution_by_index[indexed_variable] = rounded_value
        solution_vector.append(rounded_value)
        solution_fractions[variable_name] = fraction_text

        steps.append(
            {
                "step": col_index + 2,
                "title": f"Matriks Pengganti A_{col_index + 1} dan Variabel {indexed_variable}",
                "description": (
                    f"{replacement_explanation} "
                    f"Diperoleh det(A_{col_index + 1}) = {det_ai_value}, sehingga "
                    f"{indexed_variable} = det(A_{col_index + 1}) / det(A) = "
                    f"{det_ai_value} / {det_a_value} = {rounded_value} ({fraction_text})."
                ),
                "data": entry,
            }
        )

    return {
        "order": order,
        "coeff_matrix": validated_matrix,
        "constants": validated_constants,
        "is_solvable": True,
        "determinant_A": det_a_value,
        "determinant_A_result": det_a_result,
        "variable_subscripts": variable_subscripts,
        "sub_determinants": sub_determinants,
        "solution": solution,
        "solution_by_index": solution_by_index,
        "solution_vector": solution_vector,
        "solution_fractions": solution_fractions,
        "steps": steps,
        "error": None,
    }
