# test_assinatura_completa.py
from document_manager import DocumentManager

def testar_assinatura_completa():
    print("🎯 Teste completo de assinatura digital")
    
    dm = DocumentManager()
    
    # Dados de exemplo
    dados_noiva = {
        'nome': 'Maria Silva Teste',
        'data': '25/12/2024',
        'local': 'Igreja Matriz',
        'hora': '16:00',
        'formacao': 'Solo de Violão',
        'valor': 1500,
        'endereco': 'Rua Teste, 123',
        'rg': '12.345.678-9',
        'cpf': '123.456.789-00',
        'telefone': '(35) 99999-9999',
        'cidade': 'Formiga',
        'contratado_selecionado': 'helvecio',
        'incluir_som': True,
        'incluir_lanche': False
    }
    
    print("1. Gerando contrato...")
    if dm.gerar_contrato(dados_noiva):
        print("✅ Contrato gerado com sucesso")
        
        print("2. Enviando para assinatura digital...")
        resultado = dm.enviar_contrato_assinatura(dados_noiva)
        
        if resultado:
            print("🎉 ASSINATURA DIGITAL ENVIADA COM SUCESSO!")
            print(f"📋 Token: {resultado.get('token')}")
            print(f"🔗 URL: {resultado.get('url')}")
            print("\n💡 Lembrete: Este é o ambiente SANDBOX")
            print("   - Use emails de teste para assinar")
            print("   - Nenhum email real será enviado")
        else:
            print("❌ Falha no envio para assinatura")
    else:
        print("❌ Falha na geração do contrato")

if __name__ == "__main__":
    testar_assinatura_completa()