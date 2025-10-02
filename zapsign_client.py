# zapsign_client.py
import requests
import json
import base64
import os
from datetime import datetime

class ZapSignClient:
    def __init__(self, api_token=None, sandbox=True):
        """
        Inicializar cliente ZapSign
        
        Args:
            api_token: Token da API (para sandbox use qualquer string)
            sandbox: True para ambiente de testes
        """
        self.sandbox = sandbox
        
        if sandbox:
            self.base_url = "https://sandbox.api.zapsign.com.br/api/v1"


            # No sandbox, qualquer token funciona para teste
            self.api_token = api_token or "token_teste_sandbox"
            print("🔧 Modo Sandbox ativado - ambiente de testes")
        else:
            self.base_url = "https://api.zapsign.com.br/api/v1"
            self.api_token = api_token or os.getenv('ZAPSIGN_API_TOKEN')
            print("🚀 Modo Produção ativado")
        
        self.headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_token}'
        }
    
    def criar_documento(self, arquivo_pdf, signers, nome_documento=None, message=None):
        """
        Criar documento no ZapSign para assinatura
        
        Args:
            arquivo_pdf: Caminho do arquivo PDF
            signers: Lista de signatários
            nome_documento: Nome do documento
            message: Mensagem personalizada para os signatários
        """
        try:
            # Verificar se arquivo existe
            if not os.path.exists(arquivo_pdf):
                print(f"❌ Arquivo PDF não encontrado: {arquivo_pdf}")
                return None
            
            # Ler e codificar o PDF em base64
            with open(arquivo_pdf, 'rb') as f:
                pdf_base64 = base64.b64encode(f.read()).decode('utf-8')
            
            # Preparar dados do documento
            dados = {
                "file_base64": pdf_base64,
                "file_name": nome_documento or os.path.basename(arquivo_pdf),
                "signers": signers,
                "language": "pt-BR",
                "external_id": f"casamento_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "enable_automatic_emails": True
            }
            
            # Adicionar mensagem personalizada se fornecida
            if message:
                dados["message"] = message
            
            print(f"📤 Enviando documento para ZapSign: {nome_documento}")
            print(f"👤 Signatários: {[s['name'] for s in signers]}")
            
            # Fazer requisição para criar documento
            response = requests.post(
                f"{self.base_url}/docs/",
                headers=self.headers,
                data=json.dumps(dados),
                timeout=30
            )
            
            if response.status_code == 201:
                resultado = response.json()
                print(f"✅ Documento criado no ZapSign!")
                print(f"🔗 URL: {resultado.get('url')}")
                print(f"📄 Token: {resultado.get('token')}")
                return resultado
            else:
                print(f"❌ Erro HTTP {response.status_code}: {response.text}")
                return None
                
        except requests.exceptions.Timeout:
            print("❌ Timeout na comunicação com ZapSign")
            return None
        except Exception as e:
            print(f"❌ Erro na integração com ZapSign: {e}")
            return None
    
    def enviar_para_assinatura(self, doc_token):
        """Enviar documento para assinatura"""
        try:
            print(f"📨 Enviando documento {doc_token} para assinatura...")
            
            response = requests.post(
                f"{self.base_url}/docs/{doc_token}/send/",
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                print("✅ Documento enviado para assinatura com sucesso!")
                return True
            else:
                print(f"❌ Erro ao enviar para assinatura: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Erro ao enviar para assinatura: {e}")
            return False
    
    def verificar_status(self, doc_token):
        """Verificar status do documento"""
        try:
            response = requests.get(
                f"{self.base_url}/docs/{doc_token}/",
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                dados = response.json()
                status = dados.get('status', 'desconhecido')
                print(f"📊 Status do documento: {status}")
                return dados
            else:
                print(f"❌ Erro ao verificar status: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Erro ao verificar status: {e}")
            return None
    
    def listar_documentos(self):
        """Listar documentos do ZapSign"""
        try:
            response = requests.get(
                f"{self.base_url}/docs/",
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                documentos = response.json()
                print(f"📋 {len(documentos)} documentos encontrados")
                return documentos
            else:
                print(f"❌ Erro ao listar documentos: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Erro ao listar documentos: {e}")
            return None
    
    def baixar_documento(self, doc_token, caminho_destino=None):
        """Baixar documento assinado"""
        try:
            response = requests.get(
                f"{self.base_url}/docs/{doc_token}/pdf/",
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                if not caminho_destino:
                    caminho_destino = f"documento_assinado_{doc_token}.pdf"
                
                with open(caminho_destino, 'wb') as f:
                    f.write(response.content)
                
                print(f"✅ Documento assinado salvo: {caminho_destino}")
                return caminho_destino
            else:
                print(f"❌ Erro ao baixar documento: {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Erro ao baixar documento: {e}")
            return None
    
    def testar_conexao(self):
        """Testar conexão com a API do ZapSign"""
        try:
            response = requests.get(
                f"{self.base_url}/docs/",
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                print("✅ Conexão com ZapSign estabelecida com sucesso!")
                return True
            else:
                print(f"❌ Falha na conexão: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Erro na conexão: {e}")
            return False