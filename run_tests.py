#!/usr/bin/env python3
"""
Script executor para rodar toda a suite de testes automatizados do Assistente.
"""
import unittest
import sys

if __name__ == "__main__":
    print("=" * 70)
    print("Iniciando Suite de Testes de Segurança, Injeção de Prompt e RAG")
    print("=" * 70)
    
    loader = unittest.TestLoader()
    suite = loader.discover("tests", pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    if result.wasSuccessful():
        print("\n✅ Todos os testes passaram com sucesso!")
        sys.exit(0)
    else:
        print("\n❌ Falha na execução dos testes.")
        sys.exit(1)
