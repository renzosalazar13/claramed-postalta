
import unittest

from app.validaciones import validar_solicitud_a2a


class TestValidacionesA2A(unittest.TestCase):

    def setUp(self):
        self.solicitud = {
            "tipo": "revision_seguimiento",
            "id_alta": "ALT-001",
            "estado_seguimiento": "activo",
            "tomas_confirmadas": 1,
            "medicamentos_prescritos": 1,
        }

    def test_solicitud_valida(self):
        resultado = validar_solicitud_a2a(
            self.solicitud
        )
        self.assertEqual(resultado, self.solicitud)

    def test_tomas_negativas(self):
        self.solicitud["tomas_confirmadas"] = -1

        with self.assertRaises(ValueError):
            validar_solicitud_a2a(self.solicitud)

    def test_alta_invalida(self):
        self.solicitud["id_alta"] = "PAC-001"

        with self.assertRaises(ValueError):
            validar_solicitud_a2a(self.solicitud)

    def test_campo_no_autorizado(self):
        self.solicitud["diagnostico"] = "dato ficticio"

        with self.assertRaises(ValueError):
            validar_solicitud_a2a(self.solicitud)

    def test_seguimiento_inactivo(self):
        self.solicitud["estado_seguimiento"] = "inactivo"

        with self.assertRaises(ValueError):
            validar_solicitud_a2a(self.solicitud)


if __name__ == "__main__":
    unittest.main()
