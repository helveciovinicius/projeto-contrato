# diagnostico_completo.py
import sys
import platform
import flet
import pandas as pd
import docx
import num2words
import openpyxl
import sqlite3

print("=" * 60)
print("🔍 DIAGNÓSTICO COMPLETO DO AMBIENTE")
print("=" * 60)

print(f"🐍 Python: {sys.version}")
print(f"💻 Plataforma: {platform.platform()}")
print(f"🖥️  Processador: {platform.processor()}")
print(f"📊 Arquitetura: {platform.architecture()}")

print("\n📦 VERSÕES DOS PACOTES:")
#print(f"   Flet: {flet.__version__}")
print(f"   Pandas: {pd.__version__}")
print(f"   python-docx: {docx.__version__}")
#print(f"   num2words: {num2words.__version__}")
print(f"   openpyxl: {openpyxl.__version__}")
print(f"   SQLite: {sqlite3.sqlite_version}")

print("\n🔧 CONFIGURAÇÕES DO SISTEMA:")
print(f"   Encoding padrão: {sys.getdefaultencoding()}")
print(f"   Tamanho do ponteiro: {sys.maxsize > 2**32 and '64-bit' or '32-bit'}")

print("=" * 60)