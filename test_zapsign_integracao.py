# test_sistema_completo.py
from document_manager import DocumentManager
from data_manager import DataManager

def testar_sistema_completo():
    print("🎯 TESTE COMPLETO DO SISTEMA")
    
    # 1. Testar DataManager
    print("\n1. 📊 Testando DataManager...")
    dm = DataManager()
    dados = dm.carregar_dados()
    print(f"✅ Dados carregados: {len(dados)} registros")
    
    # 2. Testar DocumentManager
    print("\n2. 📄 Testando DocumentManager...")
    doc_manager = DocumentManager()
    
    # Testar conexão ZapSign
    print("   🔗 Testando conexão ZapSign...")
    if doc_manager.testar_conexao_zapsign():
        print("   ✅ Conexão ZapSign OK")
    else:
        print("   ❌ Falha na conexão ZapSign")
    
    # Testar conversor PDF
    print("   📄 Testando conversor PDF...")
    if doc_manager.verificar_pdf_converter():
        print("   ✅ Conversor PDF disponível")
    else:
        print("   ⚠️  Conversor PDF não disponível")
    
    # 3. Testar com dados de exemplo
    print("\n3. 🧪 Testando com dados de exemplo...")
    dados_exemplo = {
        'nome': 'Teste Integração ZapSign',
        'data': '25/12/2024',
        'local': 'Igreja Teste',
        'hora': '16:00',
        'formacao': 'Solo de Violão',
        'valor': 1500,
        'valor_pago': 500,
        'endereco': 'Rua Teste, 123',
        'rg': '12.345.678-9',
        'cpf': '123.456.789-00',
        'telefone': '(35) 99999-9999',
        'cidade': 'Formiga',
        'contratado_selecionado': 'helvecio',
        'incluir_som': True,
        'incluir_lanche': False
    }
    
    # Testar geração de contrato
    print("   📝 Testando geração de contrato...")
    if doc_manager.gerar_contrato(dados_exemplo):
        print("   ✅ Contrato gerado com sucesso")
    else:
        print("   ❌ Falha na geração do contrato")
    
    # Testar geração de recibo
    print("   🧾 Testando geração de recibo...")
    if doc_manager.gerar_recibo(dados_exemplo):
        print("   ✅ Recibo gerado com sucesso")
    else:
        print("   ❌ Falha na geração do recibo")
    
    print("\n🎉 TESTE COMPLETADO!")

if __name__ == "__main__":
    testar_sistema_completo()