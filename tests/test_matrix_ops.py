"""Unit test untuk modul core.matrix_ops."""

import inspect
import unittest

import core.matrix_ops as matrix_ops
from core.matrix_ops import (
    adjugate,
    determinant,
    inverse_matrix,
    solve_cramer,
)


def _multiply_float_matrices(
    matrix_a: list[list[float]], matrix_b: list[list[float]]
) -> list[list[float]]:
    """Mengalikan dua matriks float persegi untuk verifikasi identitas invers."""
    order = len(matrix_a)
    return [
        [
            sum(matrix_a[row][inner] * matrix_b[inner][col] for inner in range(order))
            for col in range(order)
        ]
        for row in range(order)
    ]


class TestMatrixOps2x2(unittest.TestCase):
    """Pengujian determinan dan invers matriks ordo 2x2."""

    def test_determinant_and_inverse_2x2_invertible(self) -> None:
        """Memverifikasi determinan, adjoin, dan invers matriks 2x2 invertibel."""
        matrix = [[4, 7], [2, 6]]

        det_result = determinant(matrix)
        self.assertEqual(det_result["order"], 2)
        self.assertEqual(det_result["determinant"], 10)
        self.assertEqual(len(det_result["steps"]), 2)
        self.assertEqual(det_result["steps"][0]["row"], 1)
        self.assertEqual(det_result["steps"][0]["col"], 1)
        self.assertEqual(det_result["steps"][0]["minor"], 6)
        self.assertEqual(det_result["steps"][0]["cofactor"], 6)
        self.assertEqual(det_result["steps"][1]["minor"], 2)
        self.assertEqual(det_result["steps"][1]["sign"], -1)
        self.assertEqual(det_result["steps"][1]["cofactor"], -2)

        inverse_result = inverse_matrix(matrix)
        self.assertTrue(inverse_result["is_invertible"])
        self.assertIsNone(inverse_result["error"])
        self.assertEqual(inverse_result["determinant"], 10)
        self.assertEqual(inverse_result["adjugate_matrix"], [[6, -7], [-2, 4]])
        self.assertEqual(inverse_result["inverse"], [[0.6, -0.7], [-0.2, 0.4]])
        self.assertEqual(len(inverse_result["steps"]), 5)

        product = _multiply_float_matrices(
            [[float(value) for value in row] for row in matrix],
            inverse_result["inverse_exact"],
        )
        for row in range(2):
            for col in range(2):
                expected = 1.0 if row == col else 0.0
                self.assertAlmostEqual(product[row][col], expected, places=9)

    def test_determinant_and_inverse_2x2_singular(self) -> None:
        """Memverifikasi det(A) = 0 terdeteksi sebagai matriks singular tanpa invers."""
        matrix = [[2, 4], [1, 2]]

        det_result = determinant(matrix)
        self.assertEqual(det_result["determinant"], 0)

        inverse_result = inverse_matrix(matrix)
        self.assertFalse(inverse_result["is_invertible"])
        self.assertEqual(inverse_result["determinant"], 0)
        self.assertIsNone(inverse_result["inverse"])
        self.assertIsNone(inverse_result["adjugate_matrix"])
        self.assertIsNotNone(inverse_result["error"])
        self.assertIn("singular", inverse_result["error"].lower())


class TestMatrixOps3x3(unittest.TestCase):
    """Pengujian determinan dan invers matriks ordo 3x3."""

    def test_determinant_and_inverse_3x3_tridiagonal(self) -> None:
        """Memverifikasi determinan, adjoin, dan invers matriks tridiagonal 3x3."""
        matrix = [[2, -1, 0], [-1, 2, -1], [0, -1, 2]]

        det_result = determinant(matrix)
        self.assertEqual(det_result["order"], 3)
        self.assertEqual(det_result["determinant"], 4)
        self.assertEqual(len(det_result["steps"]), 3)

        adjugate_result = adjugate(matrix)
        self.assertEqual(len(adjugate_result["steps"]), 9)
        self.assertEqual(
            adjugate_result["adjugate_matrix"],
            [[3, 2, 1], [2, 4, 2], [1, 2, 3]],
        )

        inverse_result = inverse_matrix(matrix)
        self.assertTrue(inverse_result["is_invertible"])
        self.assertIsNone(inverse_result["error"])
        self.assertEqual(
            inverse_result["inverse"],
            [[0.75, 0.5, 0.25], [0.5, 1.0, 0.5], [0.25, 0.5, 0.75]],
        )

        product = _multiply_float_matrices(
            [[float(value) for value in row] for row in matrix],
            inverse_result["inverse_exact"],
        )
        for row in range(3):
            for col in range(3):
                expected = 1.0 if row == col else 0.0
                self.assertAlmostEqual(product[row][col], expected, places=9)

    def test_determinant_and_inverse_3x3_general(self) -> None:
        """Memverifikasi determinan dan invers matriks 3x3 umum."""
        matrix = [[1, 2, 3], [0, 1, 4], [5, 6, 0]]

        det_result = determinant(matrix)
        self.assertEqual(det_result["determinant"], 1)
        self.assertEqual(len(det_result["steps"]), 3)

        inverse_result = inverse_matrix(matrix)
        self.assertTrue(inverse_result["is_invertible"])
        self.assertEqual(
            inverse_result["inverse"],
            [[-24.0, 18.0, 5.0], [20.0, -15.0, -4.0], [-5.0, 4.0, 1.0]],
        )
        self.assertEqual(len(inverse_result["adjugate_result"]["steps"]), 9)

        product = _multiply_float_matrices(
            [[float(value) for value in row] for row in matrix],
            inverse_result["inverse_exact"],
        )
        for row in range(3):
            for col in range(3):
                expected = 1.0 if row == col else 0.0
                self.assertAlmostEqual(product[row][col], expected, places=9)

    def test_determinant_and_inverse_3x3_singular(self) -> None:
        """Memverifikasi det(A) = 0 pada matriks 3x3 terdeteksi sebagai singular."""
        matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]

        det_result = determinant(matrix)
        self.assertEqual(det_result["determinant"], 0)

        inverse_result = inverse_matrix(matrix)
        self.assertFalse(inverse_result["is_invertible"])
        self.assertEqual(inverse_result["determinant"], 0)
        self.assertIsNone(inverse_result["inverse"])
        self.assertIsNotNone(inverse_result["error"])
        self.assertIn("singular", inverse_result["error"].lower())


class TestSolveCramer(unittest.TestCase):
    """Pengujian penyelesaian SPL menggunakan aturan Cramer."""

    def test_cramer_2x2_solvable(self) -> None:
        """Memverifikasi solusi SPL 2x2 (2x + y = 5, x - y = 1) bernilai x = 2, y = 1."""
        coeff_matrix = [[2, 1], [1, -1]]
        constants = [5, 1]

        result = solve_cramer(coeff_matrix, constants)
        self.assertTrue(result["is_solvable"])
        self.assertIsNone(result["error"])
        self.assertEqual(result["determinant_A"], -3)
        self.assertEqual(len(result["sub_determinants"]), 2)
        self.assertEqual(result["sub_determinants"][0]["determinant"], -6)
        self.assertEqual(result["sub_determinants"][1]["determinant"], -3)
        self.assertEqual(result["solution"], {"x": 2.0, "y": 1.0})
        self.assertEqual(result["solution_vector"], [2.0, 1.0])
        self.assertEqual(result["solution_fractions"], {"x": "2", "y": "1"})

    def test_cramer_3x3_solvable(self) -> None:
        """Memverifikasi solusi SPL 3x3 bernilai x = 1, y = 2, z = 3."""
        coeff_matrix = [[1, 1, 1], [2, -1, 1], [1, 2, -1]]
        constants = [6, 3, 2]

        result = solve_cramer(coeff_matrix, constants)
        self.assertTrue(result["is_solvable"])
        self.assertIsNone(result["error"])
        self.assertEqual(len(result["sub_determinants"]), 3)
        self.assertEqual(result["solution"], {"x": 1.0, "y": 2.0, "z": 3.0})
        self.assertEqual(result["solution_vector"], [1.0, 2.0, 3.0])
        self.assertEqual(result["solution_fractions"], {"x": "1", "y": "2", "z": "3"})

    def test_cramer_2x2_singular(self) -> None:
        """Memverifikasi SPL 2x2 dengan det(A) = 0 menolak aturan Cramer."""
        result = solve_cramer([[2, 4], [1, 2]], [6, 3])
        self.assertFalse(result["is_solvable"])
        self.assertEqual(result["determinant_A"], 0)
        self.assertIsNone(result["solution"])
        self.assertIn("aturan cramer tidak dapat digunakan", result["error"].lower())

    def test_cramer_3x3_singular(self) -> None:
        """Memverifikasi SPL 3x3 dengan det(A) = 0 menolak aturan Cramer."""
        result = solve_cramer([[1, 2, 3], [4, 5, 6], [7, 8, 9]], [1, 2, 3])
        self.assertFalse(result["is_solvable"])
        self.assertEqual(result["determinant_A"], 0)
        self.assertIsNone(result["solution"])
        self.assertIn("aturan cramer tidak dapat digunakan", result["error"].lower())


class TestValidationAndPurePython(unittest.TestCase):
    """Pengujian validasi input dan kepatuhan pure Python."""

    def test_invalid_matrices_rejected(self) -> None:
        """Memverifikasi matriks non-persegi, ordo 4x4, float, string, dan bool ditolak."""
        invalid_matrices = [
            [[1, 2, 3], [4, 5, 6]],
            [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
            [[1.5, 2], [3, 4]],
            [["1", 2], [3, 4]],
            [[True, 2], [3, 4]],
        ]
        for invalid_matrix in invalid_matrices:
            with self.subTest(matrix=invalid_matrix):
                with self.assertRaises(ValueError):
                    determinant(invalid_matrix)

    def test_invalid_vector_rejected(self) -> None:
        """Memverifikasi vektor dengan ukuran tidak sesuai atau elemen bool ditolak."""
        with self.assertRaises(ValueError):
            solve_cramer([[1, 2], [3, 4]], [1, 2, 3])
        with self.assertRaises(ValueError):
            solve_cramer([[1, 2], [3, 4]], [True, 2])

    def test_no_numpy_imported(self) -> None:
        """Memastikan modul matrix_ops tidak mengimpor NumPy."""
        source = inspect.getsource(matrix_ops)
        self.assertNotIn("import numpy", source)
        self.assertNotIn("from numpy", source)


if __name__ == "__main__":
    unittest.main()
