"""Modul enkripsi dan dekripsi Hill Cipher modulo 26 (A=0 sampai Z=25).

Menggunakan operasi matriks murni dari core.matrix_ops untuk validasi kunci,
perhitungan K^(-1) mod 26 = (d^(-1) * Adj(K)) mod 26, dan transformasi blok.
"""

import math
from typing import Any

from core.matrix_ops import (
    adjugate,
    determinant,
    multiply_matrix_vector,
    validate_matrix,
)

MODULUS = 26
PADDING_CHAR = "X"


def preprocess_text(text: str, block_size: int) -> dict[str, Any]:
    """Membersihkan teks menjadi huruf kapital A-Z, menambah padding 'X', dan memecahnya menjadi blok."""
    if not isinstance(text, str):
        raise ValueError("Input teks harus berupa string.")
    if block_size not in (2, 3):
        raise ValueError("Ukuran blok (ordo kunci) hanya mendukung 2 atau 3.")

    upper_text = text.upper()
    cleaned_chars = [char for char in upper_text if "A" <= char <= "Z"]
    removed_chars_count = len(upper_text) - len(cleaned_chars)
    cleaned_text = "".join(cleaned_chars)

    if not cleaned_text:
        raise ValueError("Teks tidak mengandung karakter alfabet A-Z yang valid.")

    remainder = len(cleaned_text) % block_size
    padding_added = 0 if remainder == 0 else block_size - remainder
    padded_text = cleaned_text + (PADDING_CHAR * padding_added)
    blocks = [
        padded_text[start : start + block_size]
        for start in range(0, len(padded_text), block_size)
    ]
    block_mappings = [
        {
            "block_index": block_index + 1,
            "block": block,
            "letters": list(block),
            "numbers": [ord(char) - ord("A") for char in block],
            "mapping_pairs": [f"{char}={ord(char) - ord('A')}" for char in block],
        }
        for block_index, block in enumerate(blocks)
    ]

    return {
        "original_text": text,
        "cleaned_text": cleaned_text,
        "removed_chars_count": removed_chars_count,
        "block_size": block_size,
        "padding_added": padding_added,
        "padded_text": padded_text,
        "blocks": blocks,
        "block_mappings": block_mappings,
    }


def mod_inverse(value: int, modulus: int = MODULUS) -> int:
    """Menghitung invers modular value terhadap modulus menggunakan algoritma Euclidean diperluas."""
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError("Nilai harus berupa bilangan bulat (int).")
    if not isinstance(modulus, int) or isinstance(modulus, bool) or modulus <= 1:
        raise ValueError("Modulus harus berupa bilangan bulat lebih besar dari 1.")

    normalized_value = value % modulus
    gcd_value = math.gcd(normalized_value, modulus)
    if gcd_value != 1:
        raise ValueError(
            f"Nilai {value} (≡ {normalized_value} mod {modulus}) tidak memiliki invers "
            f"modulo {modulus} karena gcd({normalized_value}, {modulus}) = {gcd_value} != 1."
        )

    previous_remainder, remainder = normalized_value, modulus
    previous_coeff, coeff = 1, 0

    while remainder != 0:
        quotient = previous_remainder // remainder
        previous_remainder, remainder = remainder, previous_remainder - quotient * remainder
        previous_coeff, coeff = coeff, previous_coeff - quotient * coeff

    return previous_coeff % modulus


def validate_key_matrix(key_matrix: list[list[int]]) -> dict[str, Any]:
    """Memvalidasi syarat gcd(det(K) mod 26, 26) == 1 dan mengembalikan ringkasan validasi."""
    validated_key = validate_matrix(key_matrix)
    order = len(validated_key)
    det_result = determinant(validated_key)
    det_value = det_result["determinant"]
    det_mod26 = det_value % MODULUS
    gcd_value = math.gcd(det_mod26, MODULUS)
    is_valid = gcd_value == 1

    if is_valid:
        det_mod_inverse = mod_inverse(det_mod26, MODULUS)
        reason_detail = (
            f"Matriks Kunci K diterima karena det(K) mod {MODULUS} = {det_mod26} "
            f"relatif prima terhadap {MODULUS} (gcd = 1), sehingga invers modular "
            f"(det(K))^-1 mod {MODULUS} = {det_mod_inverse} tersedia dan pesan dapat "
            "didekripsi kembali secara akurat."
        )
        message = (
            f"Matriks kunci valid: det(K) = {det_value}, "
            f"det(K) mod {MODULUS} = {det_mod26}, "
            f"gcd({det_mod26}, {MODULUS}) = 1, dan invers modular determinannya "
            f"adalah {det_mod_inverse}."
        )
    else:
        det_mod_inverse = None
        reason_detail = (
            f"Matriks Kunci K ditolak karena det(K) mod {MODULUS} = {det_mod26} "
            f"tidak relatif prima terhadap {MODULUS} (gcd = {gcd_value} != 1), sehingga "
            f"invers modular (det(K))^-1 mod {MODULUS} tidak ada dan matriks kunci "
            "tidak dapat dibalik untuk dekripsi."
        )
        message = (
            f"Matriks kunci tidak valid untuk Hill Cipher modulo {MODULUS}: "
            f"det(K) = {det_value}, det(K) mod {MODULUS} = {det_mod26}, "
            f"gcd({det_mod26}, {MODULUS}) = {gcd_value} (harus bernilai 1)."
        )

    return {
        "order": order,
        "key_matrix": validated_key,
        "determinant": det_value,
        "determinant_mod26": det_mod26,
        "gcd": gcd_value,
        "det_mod_inverse": det_mod_inverse,
        "is_valid": is_valid,
        "message": message,
        "reason_detail": reason_detail,
        "determinant_result": det_result,
    }


def inverse_key_matrix_mod26(key_matrix: list[list[int]]) -> dict[str, Any]:
    """Menghitung invers matriks kunci K^(-1) mod 26 menggunakan metode adjoin."""
    validation = validate_key_matrix(key_matrix)
    if not validation["is_valid"]:
        raise ValueError(validation["message"])

    validated_key = validation["key_matrix"]
    det_mod_inverse = validation["det_mod_inverse"]
    adjugate_result = adjugate(validated_key)
    adjugate_matrix = adjugate_result["adjugate_matrix"]
    adjugate_mod26 = [[value % MODULUS for value in row] for row in adjugate_matrix]
    inverse_mod26 = [
        [(det_mod_inverse * value) % MODULUS for value in row]
        for row in adjugate_matrix
    ]
    steps_summary = [
        (
            f"Determinan Matriks Kunci: det(K) = {validation['determinant']} ≡ "
            f"{validation['determinant_mod26']} (mod {MODULUS})."
        ),
        f"Invers modular determinan: (det(K))^-1 mod {MODULUS} = {det_mod_inverse}.",
        (
            "Matriks Adjoin Adj(K) diperoleh dari transpose matriks kofaktor K, "
            "lalu direduksi ke Adj(K) mod 26."
        ),
        (
            f"Matriks Kunci Invers: K^-1 mod {MODULUS} = "
            f"({det_mod_inverse} · Adj(K)) mod {MODULUS}."
        ),
    ]

    return {
        "order": validation["order"],
        "key_matrix": validated_key,
        "determinant": validation["determinant"],
        "determinant_mod26": validation["determinant_mod26"],
        "det_mod_inverse": det_mod_inverse,
        "adjugate_matrix": adjugate_matrix,
        "adjugate_mod26": adjugate_mod26,
        "inverse_key_matrix": inverse_mod26,
        "validation": validation,
        "adjugate_result": adjugate_result,
        "steps_summary": steps_summary,
    }


def _text_to_vector(block: str) -> list[int]:
    """Mengonversi blok huruf kapital A-Z menjadi vektor angka 0-25."""
    return [ord(char) - ord("A") for char in block]


def _vector_to_text(vector: list[int]) -> str:
    """Mengonversi vektor angka 0-25 menjadi string huruf kapital A-Z."""
    return "".join(chr((value % MODULUS) + ord("A")) for value in vector)


def _transform_text(
    text: str,
    key_matrix: list[list[int]],
    mode: str,
) -> dict[str, Any]:
    """Menjalankan enkripsi atau dekripsi per blok Hill Cipher mod 26 beserta rincian langkahnya."""
    key_inverse_result = inverse_key_matrix_mod26(key_matrix)
    order = key_inverse_result["order"]
    validated_key = key_inverse_result["key_matrix"]
    inverse_key = key_inverse_result["inverse_key_matrix"]
    active_matrix = validated_key if mode == "encrypt" else inverse_key

    preprocessing = preprocess_text(text, order)
    block_steps: list[dict[str, Any]] = []
    output_blocks: list[str] = []

    for block_index, input_block in enumerate(preprocessing["blocks"]):
        input_vector = _text_to_vector(input_block)
        raw_vector = multiply_matrix_vector(active_matrix, input_vector)
        mod26_vector = [value % MODULUS for value in raw_vector]
        output_block = _vector_to_text(mod26_vector)
        output_blocks.append(output_block)

        multiplication_expressions: list[str] = []
        for row_index, row in enumerate(active_matrix):
            terms = " + ".join(
                f"({matrix_value} × {vector_value})"
                for matrix_value, vector_value in zip(row, input_vector)
            )
            multiplication_expressions.append(
                f"{terms} = {raw_vector[row_index]} ≡ {mod26_vector[row_index]} (mod {MODULUS})"
            )

        formula_label = (
            "c = K · p (mod 26)" if mode == "encrypt" else "p = K^-1 · c (mod 26)"
        )
        block_steps.append(
            {
                "block_index": block_index + 1,
                "input_block": input_block,
                "input_vector": input_vector,
                "input_mapping_pairs": [
                    f"{char}={value}" for char, value in zip(input_block, input_vector)
                ],
                "formula_label": formula_label,
                "multiplication_expressions": multiplication_expressions,
                "raw_vector": raw_vector,
                "mod26_vector": mod26_vector,
                "output_block": output_block,
                "output_mapping_pairs": [
                    f"{char}={value}" for char, value in zip(output_block, mod26_vector)
                ],
            }
        )

    return {
        "mode": mode,
        "order": order,
        "key_matrix": validated_key,
        "inverse_key_matrix": inverse_key,
        "key_validation": key_inverse_result["validation"],
        "key_inverse_result": key_inverse_result,
        "preprocessing": preprocessing,
        "input_text": text,
        "result_text": "".join(output_blocks),
        "blocks": block_steps,
    }


def encrypt(plaintext: str, key_matrix: list[list[int]]) -> dict[str, Any]:
    """Mengenkripsi teks plaintext menggunakan Hill Cipher modulo 26."""
    return _transform_text(plaintext, key_matrix, mode="encrypt")


def decrypt(ciphertext: str, key_matrix: list[list[int]]) -> dict[str, Any]:
    """Mendekripsi teks ciphertext menggunakan Hill Cipher modulo 26."""
    return _transform_text(ciphertext, key_matrix, mode="decrypt")
