# test_zapsign.py
from zapsign_client import ZapSignClient

def testar_zapsign():
    print("🧪 Testando integração com ZapSign Sandbox...")
    
    # Cliente em modo sandbox (não precisa de token real)
    client = ZapSignClient(sandbox=True)
    
    # Testar conexão
    if client.testar_conexao():
        print("✅ Conexão com Sandbox estabelecida!")
        
        # Aqui você pode testar com um PDF de exemplo
        # client.criar_documento("exemplo.pdf", [...])
        
    else:
        print("❌ Falha na conexão com Sandbox")

if __name__ == "__main__":
    testar_zapsign()