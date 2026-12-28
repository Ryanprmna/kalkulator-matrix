"""Unit test untuk modul core.hill_cipher."""

import inspect
import unittest

import core.hill_cipher as hill_cipher
from core.hill_cipher import (
    decrypt,
    encrypt,
    inverse_key_matrix_mod26,
    preprocess_text,
    validate_key_matrix,
)
from core.matrix_ops import multiply_matrices


def _reduce_matrix_mod26(matrix: list[list[int]]) -> list[list[int]]:
    """Mereduksi seluruh elemen matriks ke rentang 0-25 modulo 26."""
    return [[value % 26 for value in row] for row in matrix]


def _identity_matrix(order: int) -> list[list[int]]:
    """Membentuk matriks identitas persegi berordo order."""
    return [[1 if row == col else 0 for col in range(order)] for row in range(order)]


class TestPreprocessing(unittest.TestCase):
    """Pengujian sanitasi teks dan penambahan padding 'X'."""

    def test_sanitize_and_padding_block_2(self) -> None:
        """Memverifikasi pembersihan teks dan padding 'X' untuk ukuran blok 2."""
        result = preprocess_text("Aljabar Linear 123!", block_size=2)
        self.assertEqual(result["cleaned_text"], "ALJABARLINEAR")
        self.assertEqual(result["padding_added"], 1)
        self.assertEqual(result["padded_text"], "ALJABARLINEARX")
        self.assertEqual(len(result["padded_text"]) % 2, 0)
        self.assertGreater(result["removed_chars_count"], 0)

    def test_sanitize_and_padding_block_3(self) -> None:
        """Memverifikasi pembersihan teks dan padding 'X' untuk ukuran blok 3."""
        result = preprocess_text("Aljabar Linear 123!", block_size=3)
        self.assertEqual(result["cleaned_text"], "ALJABARLINEAR")
        self.assertEqual(result["padding_added"], 2)
        self.assertEqual(result["padded_text"], "ALJABARLINEARXX")
        self.assertEqual(len(result["padded_text"]) % 3, 0)

    def test_no_alpha_chars_raises_error(self) -> None:
        """Memverifikasi input tanpa huruf A-Z menghasilkan ValueError."""
        with self.assertRaises(ValueError):
            preprocess_text("12345 !@#", block_size=2)


class TestKeyValidationAndInverse(unittest.TestCase):
    """Pengujian validasi kunci modulo 26 dan invers matriks kunci."""

    def test_valid_key_2x2_positive_det(self) -> None:
        """Memverifikasi kunci 2x2 valid dengan determinan positif memiliki invers mod 26 yang benar."""
        key = [[5, 8], [17, 3]]
        validation = validate_key_matrix(key)
        self.assertTrue(validation["is_valid"])
        self.assertEqual(validation["gcd"], 1)

        inverse_result = inverse_key_matrix_mod26(key)
        inverse_key = inverse_result["inverse_key_matrix"]
        for row in inverse_key:
            for element in row:
                self.assertTrue(0 <= element < 26)
        self.assertEqual(
            _reduce_matrix_mod26(multiply_matrices(key, inverse_key)),
            _identity_matrix(2),
        )

    def test_valid_key_2x2_negative_det(self) -> None:
        """Memverifikasi kunci 2x2 valid dengan determinan negatif (-1 ≡ 25 mod 26)."""
        key = [[1, 2], [3, 5]]
        validation = validate_key_matrix(key)
        self.assertTrue(validation["is_valid"])
        self.assertEqual(validation["determinant"], -1)
        self.assertEqual(validation["determinant_mod26"], 25)
        self.assertEqual(validation["gcd"], 1)

        inverse_result = inverse_key_matrix_mod26(key)
        inverse_key = inverse_result["inverse_key_matrix"]
        self.assertEqual(
            _reduce_matrix_mod26(multiply_matrices(key, inverse_key)),
            _identity_matrix(2),
        )

    def test_valid_key_3x3_exact_inverse(self) -> None:
        """Memverifikasi nilai eksak invers modulo 26 untuk kunci 3x3 valid."""
        key = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
        expected_inverse = [[8, 5, 10], [21, 8, 21], [21, 12, 8]]

        inverse_result = inverse_key_matrix_mod26(key)
        inverse_key = inverse_result["inverse_key_matrix"]
        self.assertEqual(inverse_key, expected_inverse)
        self.assertEqual(
            _reduce_matrix_mod26(multiply_matrices(key, inverse_key)),
            _identity_matrix(3),
        )

    def test_invalid_keys_rejected(self) -> None:
        """Memverifikasi kunci dengan gcd(det mod 26, 26) != 1 (0, genap, kelipatan 13) ditolak."""
        invalid_cases = [
            ([[2, 4], [1, 2]], 0, 26),
            ([[2, 0], [0, 1]], 2, 2),
            ([[13, 0], [0, 1]], 13, 13),
        ]
        for key, expected_det, expected_gcd in invalid_cases:
            with self.subTest(key=key):
                validation = validate_key_matrix(key)
                self.assertFalse(validation["is_valid"])
                self.assertEqual(validation["determinant"], expected_det)
                self.assertEqual(validation["gcd"], expected_gcd)
                self.assertIsNone(validation["det_mod_inverse"])
                self.assertIn("gcd", validation["message"].lower())

                with self.assertRaises(ValueError):
                    encrypt("ALJABAR", key)
                with self.assertRaises(ValueError):
                    decrypt("ALJABARX", key)


class TestEncryptDecryptRoundTrip(unittest.TestCase):
    """Pengujian enkripsi dan dekripsi bolak-balik Hill Cipher."""

    def test_round_trip_2x2_with_padding(self) -> None:
        """Memverifikasi enkripsi dan dekripsi 2x2 mengembalikan teks ter-padding."""
        key = [[5, 8], [17, 3]]
        for text in ("ALJABAR", "Halo Dunia! 2026"):
            with self.subTest(text=text):
                encrypted = encrypt(text, key)
                padded_text = encrypted["preprocessing"]["padded_text"]
                ciphertext = encrypted["result_text"]
                self.assertNotEqual(ciphertext, padded_text)
                self.assertEqual(len(encrypted["blocks"]), len(padded_text) // 2)

                decrypted = decrypt(ciphertext, key)
                self.assertEqual(decrypted["result_text"], padded_text)
                self.assertEqual(decrypted["mode"], "decrypt")

    def test_round_trip_3x3_with_padding(self) -> None:
        """Memverifikasi enkripsi dan dekripsi 3x3 mengembalikan teks ter-padding."""
        key = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
        for text, expected_padded in (
            ("UNIKU", "UNIKUX"),
            ("ALJABAR", "ALJABARXX"),
        ):
            with self.subTest(text=text):
                encrypted = encrypt(text, key)
                self.assertEqual(encrypted["preprocessing"]["padded_text"], expected_padded)
                decrypted = decrypt(encrypted["result_text"], key)
                self.assertEqual(decrypted["result_text"], expected_padded)

    def test_classic_3x3_act_to_poh(self) -> None:
        """Memverifikasi kasus klasik Hill Cipher 3x3 'ACT' <-> 'POH'."""
        key = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
        encrypted = encrypt("ACT", key)
        self.assertEqual(encrypted["result_text"], "POH")

        decrypted = decrypt("POH", key)
        self.assertEqual(decrypted["result_text"], "ACT")


class TestPurePythonHillCipher(unittest.TestCase):
    """Memastikan modul hill_cipher tidak mengimpor NumPy."""

    def test_no_numpy_imported(self) -> None:
        """Memastikan sumber kode hill_cipher bebas dari impor NumPy."""
        source = inspect.getsource(hill_cipher)
        self.assertNotIn("import numpy", source)
        self.assertNotIn("from numpy", source)


if __name__ == "__main__":
    unittest.main()
