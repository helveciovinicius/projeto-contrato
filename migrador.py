# migrador.py
import pandas as pd
from data_manager import DataManager

def migrar_planilha_para_sqlite():
    """Migrar dados da planilha Excel para SQLite"""
    try:
        print("📦 Iniciando migração da planilha para SQLite...")
        
        # Carregar dados da planilha Excel atual
        df_excel = pd.read_excel('casamentos1.xlsx')
        print(f"📊 Planilha carregada: {len(df_excel)} registros")
        
        # Criar instância do DataManager (que usa SQLite)
        dm = DataManager()
        
        # Contador para estatísticas
        migrados = 0
        erros = 0
        
        for index, linha in df_excel.iterrows():
            try:
                # Preparar dados para migração
                dados = {
                    'nome': str(linha['Nome']) if pd.notna(linha.get('Nome')) else '',
                    'data': linha['Data'].strftime('%d/%m/%Y') if pd.notna(linha.get('Data')) and hasattr(linha['Data'], 'strftime') else '',
                    'cidade': str(linha.get('Cidade', '')) if pd.notna(linha.get('Cidade', '')) else '',
                    'local': str(linha.get('Local', '')) if pd.notna(linha.get('Local', '')) else '',
                    'hora': str(linha.get('Hora', '')) if pd.notna(linha.get('Hora', '')) else '',
                    'formacao': str(linha.get('Formação', '')) if pd.notna(linha.get('Formação', '')) else '',
                    'valor': float(linha.get('Valor', 0)) if pd.notna(linha.get('Valor')) else 0,
                    'valor_pago': float(linha.get('Valor Pago', 0)) if pd.notna(linha.get('Valor Pago')) else 0,
                    'rg': str(linha.get('RG', '')) if pd.notna(linha.get('RG', '')) else '',
                    'cpf': str(linha.get('CPF', '')) if pd.notna(linha.get('CPF', '')) else '',
                    'endereco': str(linha.get('Endereço', '')) if pd.notna(linha.get('Endereço', '')) else '',
                    'telefone': str(linha.get('Telefone', '')) if pd.notna(linha.get('Telefone', '')) else ''
                }
                
                # Migrar para SQLite
                if dm.salvar_dados(dados):
                    migrados += 1
                    print(f"✅ Migrado: {dados['nome']}")
                else:
                    erros += 1
                    print(f"❌ Erro ao migrar: {dados['nome']}")
                    
            except Exception as e:
                erros += 1
                print(f"❌ Erro na linha {index}: {e}")
                continue
        
        print(f"\n🎉 Migração concluída!")
        print(f"✅ Registros migrados: {migrados}")
        print(f"❌ Erros: {erros}")
        print(f"📊 Total na planilha: {len(df_excel)}")
        
        # Verificar dados migrados
        dados_migrados = dm.carregar_dados()
        print(f"📋 Total no SQLite: {len(dados_migrados)}")
        
    except Exception as e:
        print(f"❌ Erro geral na migração: {e}")

if __name__ == "__main__":
    migrar_planilha_para_sqlite()