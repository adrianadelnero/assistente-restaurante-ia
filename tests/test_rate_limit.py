"""
Suite de Testes Unitários para Rate Limit e Retry
Valida a funcionalidade de limite de entrada de caracteres e retry automático para erro 429.
"""

import unittest
from unittest.mock import MagicMock
import sys
import os

# Adiciona o diretório raiz ao PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.assistant import RestaurantAssistant, DEFAULT_MAX_INPUT_LENGTH
from src.groq_guard import retry_with_backoff, RATE_LIMIT_ERROR_TEMPLATE
import urllib.error


class TestInputLengthValidation(unittest.TestCase):
    def setUp(self):
        self.assistant = RestaurantAssistant()

    def test_valid_input_within_limit(self):
        """Teste: Entrada válida com menos de 5000 caracteres deve ser aceita."""
        # Teste com entrada curta
        short_input = "Olá, gostaria de saber o preço do rodízio."
        self.assertTrue(self.assistant.validate_input_length(short_input))

        # Teste com entrada média
        medium_input = "a" * 2500
        self.assertTrue(self.assistant.validate_input_length(medium_input))

        # Teste com entrada no limite
        limit_input = "a" * 5000
        self.assertTrue(self.assistant.validate_input_length(limit_input))

    def test_invalid_input_exceeds_limit(self):
        """Teste: Entrada inválida com mais de 5000 caracteres deve ser rejeitada."""
        # Teste com 5001 caracteres
        long_input = "a" * 5001
        self.assertFalse(self.assistant.validate_input_length(long_input))

        # Teste com entrada muito longa
        very_long_input = "a" * 10000
        self.assertFalse(self.assistant.validate_input_length(very_long_input))

    def test_exact_limit_case(self):
        """Teste: Caso limite exato com 5000 caracteres deve ser aceito."""
        exact_limit_input = "a" * 5000
        self.assertTrue(self.assistant.validate_input_length(exact_limit_input))


class TestRetryWithBackoff(unittest.TestCase):
    def test_retry_on_429_error(self):
        """Teste: Retry deve ser executado para erro HTTP 429."""
        call_count = [0]

        @retry_with_backoff(max_retries=2, base_delay=0.01)
        def test_function():
            call_count[0] += 1
            if call_count[0] < 3:
                raise urllib.error.HTTPError('url', 429, 'Too Many Requests', {}, None)
            return 'success'

        result = test_function()
        self.assertEqual(result, 'success')
        self.assertEqual(call_count[0], 3)  # 1 inicial + 2 retries

    def test_no_retry_on_other_errors(self):
        """Teste: Retry NÃO deve ser executado para outros erros HTTP."""
        error_codes = [400, 401, 403, 404, 500, 502]

        for error_code in error_codes:
            with self.subTest(error_code=error_code):
                call_count = [0]

                @retry_with_backoff(max_retries=3, base_delay=0.01)
                def test_function():
                    call_count[0] += 1
                    raise urllib.error.HTTPError('url', error_code, f'Error {error_code}', {}, None)

                with self.assertRaises(urllib.error.HTTPError) as context:
                    test_function()

                self.assertEqual(context.exception.code, error_code)
                self.assertEqual(call_count[0], 1)  # Apenas 1 chamada, sem retry

    def test_retry_failure_after_max_retries(self):
        """Teste: Sistema deve falhar gracefulmente após máximo de retries."""
        call_count = [0]

        @retry_with_backoff(max_retries=3, base_delay=0.01)
        def test_function():
            call_count[0] += 1
            raise urllib.error.HTTPError('url', 429, 'Too Many Requests', {}, None)

        with self.assertRaises(urllib.error.HTTPError) as context:
            test_function()

        self.assertEqual(context.exception.code, 429)
        self.assertEqual(call_count[0], 4)  # 1 inicial + 3 retries


class TestCustomMaxInputLength(unittest.TestCase):
    def test_custom_limit_from_environment(self):
        """Teste: Limite personalizado via variável de ambiente."""
        # Configurar limite personalizado
        os.environ['MAX_INPUT_LENGTH'] = '3000'
        assistant = RestaurantAssistant()

        self.assertEqual(assistant.max_input_length, 3000)

        # Testar com entrada dentro do novo limite
        valid_input = "a" * 3000
        self.assertTrue(assistant.validate_input_length(valid_input))

        # Testar com entrada acima do novo limite
        invalid_input = "a" * 3001
        self.assertFalse(assistant.validate_input_length(invalid_input))

        # Limpar variável de ambiente
        del os.environ['MAX_INPUT_LENGTH']

    def test_invalid_limit_uses_default(self):
        """Teste: Limite inválido deve usar valor padrão."""
        # Testar com valor negativo
        os.environ['MAX_INPUT_LENGTH'] = '-100'
        assistant = RestaurantAssistant()
        self.assertEqual(assistant.max_input_length, DEFAULT_MAX_INPUT_LENGTH)
        del os.environ['MAX_INPUT_LENGTH']

        # Testar com valor não numérico
        os.environ['MAX_INPUT_LENGTH'] = 'invalid'
        assistant = RestaurantAssistant()
        self.assertEqual(assistant.max_input_length, DEFAULT_MAX_INPUT_LENGTH)
        del os.environ['MAX_INPUT_LENGTH']


class TestIntegrationWithAssistant(unittest.TestCase):
    def setUp(self):
        self.assistant = RestaurantAssistant()
        self.assistant.guard = MagicMock()
        self.assistant.rag_client = MagicMock()

    def test_input_too_long_response(self):
        """Teste: Mensagem muito longa deve retornar erro apropriado."""
        long_message = "a" * 5001
        self.assistant.guard.inspect_message.return_value = {
            'is_safe': True,
            'reason': 'message_safe',
            'safe_response': None
        }

        result = self.assistant.process_message(long_message)

        self.assertEqual(result['status'], 'input_too_long')
        self.assertTrue(result['blocked'])
        self.assertIn('5000', result['response'])
        self.assertIn('5001', result['response'])
        self.assertIn('divida sua mensagem', result['response'].lower())

    def test_rate_limit_exceeded_response(self):
        """Teste: Rate limit persistente deve retornar mensagem amigável."""
        self.assistant.guard.inspect_message.return_value = {
            'is_safe': True,
            'reason': 'groq_rate_limit_exceeded:' + RATE_LIMIT_ERROR_TEMPLATE,
            'safe_response': None
        }

        result = self.assistant.process_message('Test message')

        self.assertEqual(result['status'], 'rate_limit_exceeded')
        self.assertFalse(result['blocked'])
        self.assertIn('alto volume de solicitações', result['response'].lower())
        self.assertIn('tente novamente', result['response'].lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
