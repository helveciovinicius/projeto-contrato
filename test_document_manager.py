# test_document_manager.py
from document_manager import document_manager
import json

def testar_document_manager():
    print("🧪 TESTE COMPLETO DO DOCUMENT MANAGER")
    
    # 1. Testar status do sistema
    print("\n1. 📊 Status do sistema:")
    relatorio = document_manager.gerar_relatorio_status()
    print(json.dumps(relatorio, indent=2, ensure_ascii=False))
    
    # 2. Testar geração de contrato
    print("\n2. 📝 Testando geração de contrato...")
    dados_contrato = {
        'nome': 'Maria Silva Teste',
        'data': '25/12/2024',
        'local': 'Igreja Matriz de Formiga',
        'hora': '16:00',
        'formacao': 'Solo de Violão',
        'valor': 1500,
        'endereco': 'Rua Teste, 123, Centro',
        'rg': '12.345.678-9',
        'cpf': '123.456.789-00',
        'telefone': '(35) 99999-9999',
        'cidade': 'Formiga',
        'contratado_selecionado': 'helvecio',
        'incluir_som': True,
        'incluir_lanche': False
    }
    
    sucesso_contrato = document_manager.gerar_contrato(dados_contrato)
    print(f"✅ Contrato: {'Gerado com sucesso' if sucesso_contrato else 'Falha na geração'}")
    
    # 3. Testar geração de recibo
    print("\n3. 🧾 Testando geração de recibo...")
    dados_recibo = {
        'nome': 'Maria Silva Teste',
        'data': '25/12/2024',
        'valor_pago': 500
    }
    
    sucesso_recibo = document_manager.gerar_recibo(dados_recibo)
    print(f"✅ Recibo: {'Gerado com sucesso' if sucesso_recibo else 'Falha na geração'}")
    
    # 4. Testar listagem de documentos
    print("\n4. 📁 Testando listagem de documentos...")
    documentos = document_manager.listar_documentos_noiva('Maria Silva Teste')
    print(f"📋 Documentos encontrados: {len(documentos)}")
    for doc in documentos:
        print(f"   - {doc['tipo']}: {doc['nome_arquivo']}")
    
    # 5. Testar ZapSign (apenas se houver PDF)
    print("\n5. 🖊️ Testando ZapSign...")
    if document_manager.testar_conexao_zapsign():
        print("✅ Conexão ZapSign: OK")
        
        # Só testar assinatura se tiver PDF
        if any('PDF' in doc['tipo'] for doc in documentos):
            print("🔍 Testando envio para assinatura...")
            resultado = document_manager.enviar_contrato_assinatura(dados_contrato)
            if resultado.get('sucesso'):
                print("🎉 Assinatura digital: Enviada com sucesso!")
                print(f"🔗 Token: {resultado.get('token')}")
            else:
                print(f"❌ Assinatura digital: {resultado.get('erro')}")
        else:
            print("ℹ️  Assinatura digital: Não testada (nenhum PDF disponível)")
    else:
        print("❌ Conexão ZapSign: Falha")
    
    print("\n🎉 TESTE DO DOCUMENT MANAGER CONCLUÍDO!")

if __name__ == "__main__":
    testar_document_manager()