# document_manager.py
import os
import datetime
import glob
from docx import Document
from num2words import num2words
from docx.shared import Pt
from modelos_embed import ModelosEmbed
from pdf_converter import pdf_converter
from zapsign_client import ZapSignClient

class DocumentManager:
    def __init__(self):
        self.modelos_embed = ModelosEmbed()
        self.pdf_converter = pdf_converter  # Usa a instância global do PDF Converter
        self.zapsign_client = ZapSignClient(sandbox=True)
        
        print("✅ DocumentManager inicializado")
        print(f"📊 Conversor PDF: {self.pdf_converter.obter_metodo_conversao() or 'Não disponível'}")
        print(f"🔧 ZapSign: Modo Sandbox {'✅ Ativado' if self.zapsign_client.sandbox else '❌ Desativado'}")

    def enviar_para_assinatura(self, dados_noiva):
        """Método de fachada para enviar contrato para assinatura digital."""
        return self.enviar_contrato_assinatura(dados_noiva)


    def gerar_contrato(self, dados):
        """Gerar contrato personalizado e converter para PDF se disponível"""
        try:
            print("🎯 Iniciando geração de contrato...")
            
            # Validar dados obrigatórios
            if not dados.get('nome'):
                print("❌ Nome da noiva é obrigatório")
                return False
            
            # Obter modelo temporário com contratado selecionado
            contratado_selecionado = dados.get('contratado_selecionado', 'helvecio')
            
            # Obter opções adicionais
            incluir_som = dados.get('incluir_som', False)
            incluir_lanche = dados.get('incluir_lanche', False)
            
            modelo_path = self.modelos_embed.obter_modelo(
                "contrato", 
                contratado_selecionado, 
                incluir_som, 
                incluir_lanche
            )

            # Carregar o documento do modelo
            documento = Document(modelo_path)
            
            # Preparar dados para substituição
            extensor = num2words(int(dados['valor']), lang='pt-br') if dados.get('valor') else "zero"
            hoje = datetime.date.today().strftime('%d/%m/%Y')
            
            # Usar ID no nome do arquivo
            id_noiva = dados.get('id', '')
            nome_base = self._sanitizar_nome_arquivo(dados['nome'])
            
            if id_noiva:
                nome_arquivo_docx = f"contrato_{id_noiva}_{nome_base}.docx"
            else:
                nome_arquivo_docx = f"contrato_{nome_base}.docx"
            
            # Obter dados do contratado para negrito
            contratado_data = self.modelos_embed.contratados.get(contratado_selecionado, {})
            
            substituicoes = {
                "{NOME}": dados.get('nome', ''),
                "{DATA}": dados.get('data', ''),
                "{VALOR}": f"{int(dados.get('valor', 0))},00",
                "{HOJE}": hoje,
                "{EXTENSO}": f"{extensor.capitalize()} reais",
                "{FORMACAO}": dados.get('formacao', ''),
                "{HORA}": dados.get('hora', ''),
                "{LOCAL}": dados.get('local', ''),
                "{RG}": dados.get('rg', ''),
                "{CPF}": dados.get('cpf', ''),
                "{ENDEREÇO}": dados.get('endereco', ''),
                "{CONTRATADO_NOME}": contratado_data.get('nome', '')
            }
            
            # Processar documento com formatação
            self._processar_documento_com_formatacao(documento, substituicoes)
            
            # Salvar DOCX
            documento.save(nome_arquivo_docx)
            
            # Limpar arquivo temporário do modelo
            try:
                os.unlink(modelo_path)
            except:
                pass
            
            print(f"✅ Contrato DOCX gerado: {nome_arquivo_docx}")
            
            # Tentar converter para PDF
            caminho_pdf = self._converter_para_pdf(nome_arquivo_docx, "contrato")
            
            # Salvar informações do responsável no banco
            if id_noiva:
                self._salvar_responsavel_contrato(id_noiva, contratado_selecionado, contratado_data, incluir_som, incluir_lanche)
            
            return True
                
        except Exception as e:
            print(f"❌ Erro ao gerar contrato: {e}")
            import traceback
            traceback.print_exc()
            return False

    def gerar_recibo(self, dados):
        """Gerar recibo personalizado e converter para PDF se disponível"""
        try:
            print("🎯 Iniciando geração de recibo...")
            
            # Validar dados obrigatórios
            if not dados.get('nome'):
                print("❌ Nome da noiva é obrigatório")
                return False
            
            # Obter modelo temporário
            modelo_path = self.modelos_embed.obter_modelo("recibo")
            recibo = Document(modelo_path)
            
            # Preparar dados para substituição
            valor_pago = dados.get('valor_pago', 0)
            extensor = num2words(int(valor_pago), lang='pt-br') if valor_pago else "zero"
            hoje = datetime.date.today().strftime('%d/%m/%Y')
            
            # Usar ID no nome do arquivo
            id_noiva = dados.get('id', '')
            nome_base = self._sanitizar_nome_arquivo(dados['nome'])
            
            if id_noiva:
                nome_arquivo_docx = f"recibo_{id_noiva}_{nome_base}.docx"
            else:
                nome_arquivo_docx = f"recibo_{nome_base}.docx"
            
            substituicoes = {
                "{NOME}": dados.get('nome', ''),
                "{DATA}": dados.get('data', ''),
                "{VALOR}": f"{int(valor_pago)},00",
                "{HOJE}": hoje,
                "{EXTENSO}": f"{extensor.capitalize()} reais"
            }
            
            # Processar documento com formatação
            self._processar_documento_com_formatacao(recibo, substituicoes)
            
            # Salvar DOCX
            recibo.save(nome_arquivo_docx)
            
            # Limpar arquivo temporário do modelo
            try:
                os.unlink(modelo_path)
            except:
                pass
            
            print(f"✅ Recibo DOCX gerado: {nome_arquivo_docx}")
            
            # Tentar converter para PDF
            caminho_pdf = self._converter_para_pdf(nome_arquivo_docx, "recibo")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro ao gerar recibo: {e}")
            import traceback
            traceback.print_exc()
            return False

    def _converter_para_pdf(self, caminho_docx, tipo_documento):
        """Converter documento para PDF se o conversor estiver disponível"""
        try:
            if self.pdf_converter.verificar_conversao_disponivel():
                print(f"🔄 Convertendo {tipo_documento} para PDF...")
                caminho_pdf = self.pdf_converter.docx_para_pdf(caminho_docx)
                
                if caminho_pdf:
                    print(f"✅ {tipo_documento.upper()} PDF gerado: {caminho_pdf}")
                    return caminho_pdf
                else:
                    print(f"⚠️  {tipo_documento.upper()} PDF não foi gerado (conversão falhou)")
                    return None
            else:
                print(f"ℹ️  Conversor PDF não disponível - {tipo_documento} salvo apenas como DOCX")
                return None
                
        except Exception as e:
            print(f"❌ Erro na conversão PDF do {tipo_documento}: {e}")
            return None

    def _sanitizar_nome_arquivo(self, nome):
        """Sanitizar nome para uso em arquivos"""
        import re
        # Remover caracteres inválidos para nomes de arquivo
        nome_limpo = re.sub(r'[<>:"/\\|?*]', '', nome)
        # Substituir espaços por underscores
        nome_limpo = nome_limpo.replace(' ', '_')
        # Limitar tamanho
        return nome_limpo[:50]

    def _processar_documento_com_formatacao(self, documento, substituicoes):
        """Processar documento substituindo placeholders com formatação uniforme"""
        
        # Definir campos que devem ficar em negrito
        campos_negrito = [
            "{NOME}", "{VALOR}", "{EXTENSO}", "{DATA}", "{FORMACAO}", 
            "{HORA}", "{LOCAL}", "{CONTRATADO_NOME}"
        ]
        
        # Configurar estilo padrão para todo o documento
        for paragrafo in documento.paragraphs:
            for run in paragrafo.runs:
                run.font.name = 'Courier New'
                run.font.size = Pt(12)
        
        # Processar substituições com formatação específica
        for paragrafo in documento.paragraphs:
            texto_original = paragrafo.text
            
            if any(placeholder in texto_original for placeholder in substituicoes.keys()):
                paragrafo.clear()
                texto_processar = texto_original
                
                while texto_processar:
                    placeholder_encontrado = None
                    posicao = len(texto_processar)
                    
                    for placeholder in substituicoes.keys():
                        if placeholder in texto_processar:
                            idx = texto_processar.index(placeholder)
                            if idx < posicao:
                                posicao = idx
                                placeholder_encontrado = placeholder
                    
                    if placeholder_encontrado:
                        # Adicionar texto antes do placeholder
                        if posicao > 0:
                            texto_antes = texto_processar[:posicao]
                            run = paragrafo.add_run(texto_antes)
                            self._aplicar_formato_padrao(run)
                        
                        # Adicionar valor substituído com formatação especial
                        valor_substituido = substituicoes[placeholder_encontrado]
                        run_valor = paragrafo.add_run(valor_substituido)
                        self._aplicar_formato_padrao(run_valor)
                        
                        # Aplicar negrito nos campos importantes
                        if placeholder_encontrado in campos_negrito:
                            run_valor.font.bold = True
                            run_valor.font.name = 'Courier New'
                        
                        texto_processar = texto_processar[posicao + len(placeholder_encontrado):]
                    else:
                        # Adicionar texto final
                        run_final = paragrafo.add_run(texto_processar)
                        self._aplicar_formato_padrao(run_final)
                        texto_processar = ""

    def _aplicar_formato_padrao(self, run):
        """Aplicar formatação padrão Courier New 12"""
        run.font.name = 'Courier New'
        run.font.size = Pt(12)

    def _salvar_responsavel_contrato(self, id_casamento, contratado_selecionado, contratado_data, incluir_som, incluir_lanche):
        """Salvar informações do responsável pelo contrato no banco"""
        try:
            from data_manager import DataManager
            dm = DataManager()
            
            dados_responsavel = {
                'contratado_nome': contratado_data.get('nome', ''),
                'contratado_selecionado': contratado_selecionado,
                'incluir_som': incluir_som,
                'incluir_lanche': incluir_lanche
            }
            
            sucesso = dm.salvar_responsavel_contrato(id_casamento, dados_responsavel)
            if sucesso:
                print(f"✅ Responsável do contrato salvo: {contratado_data.get('nome', '')}")
            else:
                print("⚠️  Não foi possível salvar responsável do contrato")
                
        except Exception as e:
            print(f"⚠️  Erro ao salvar responsável do contrato: {e}")

    def listar_documentos_noiva(self, nome_noiva, id_noiva=None):
        """Listar documentos de uma noiva (inclui PDFs e avisos)"""
        documentos = []
        
        nome_base = self._sanitizar_nome_arquivo(nome_noiva)
        
        # Buscar PDFs convertidos
        pdfs = self.pdf_converter.listar_pdfs_convertidos(nome_base, id_noiva)
        documentos.extend(pdfs)
        
        # Buscar avisos de falta de PDF
        avisos = self.pdf_converter.listar_avisos_sem_pdf(nome_base, id_noiva)
        documentos.extend(avisos)
        
        # Buscar arquivos DOCX originais
        padroes_busca = [f"*{nome_base}*"]
        if id_noiva:
            padroes_busca.append(f"*{id_noiva}*")
        
        for padrao in padroes_busca:
            # Procurar contratos e recibos DOCX
            for tipo, prefixo in [("Contrato", "contrato"), ("Recibo", "recibo")]:
                arquivos = glob.glob(f"{prefixo}_{padrao}.docx")
                for arquivo in arquivos:
                    # Verificar se já não foi adicionado como PDF
                    if not any(doc['caminho'] == arquivo.replace('.docx', '.pdf') for doc in documentos):
                        documentos.append({
                            'tipo': f"{tipo} DOCX",
                            'caminho': arquivo,
                            'nome_arquivo': os.path.basename(arquivo),
                            'modificacao': datetime.datetime.fromtimestamp(os.path.getmtime(arquivo))
                        })
        
        # Ordenar por data de modificação (mais recente primeiro)
        documentos.sort(key=lambda x: x['modificacao'], reverse=True)
        
        return documentos

    def verificar_pdf_converter(self):
        """Verificar se o PDF converter está funcionando"""
        return self.pdf_converter.verificar_conversao_disponivel()

    def obter_status_conversor(self):
        """Obter status detalhado do conversor PDF"""
        return {
            'disponivel': self.pdf_converter.verificar_conversao_disponivel(),
            'metodo': self.pdf_converter.obter_metodo_conversao(),
            'pode_instalar': True  # Sempre pode tentar instalar dependências
        }

    def instalar_dependencias_pdf(self):
        """Tentar instalar dependências do PDF converter"""
        try:
            self.pdf_converter.instalar_dependencias()
            return True
        except Exception as e:
            print(f"❌ Erro ao instalar dependências: {e}")
            return False

    # MÉTODOS ZAPSIGN (ASSINATURA DIGITAL)
    
    def enviar_contrato_assinatura(self, dados_noiva, caminho_pdf=None):
        """Enviar contrato para assinatura digital no ZapSign"""
        try:
            print("🖊️ Iniciando envio para assinatura digital...")
            
            # Verificar conexão primeiro
            if not self.testar_conexao_zapsign():
                return {
                    'sucesso': False,
                    'erro': 'Não foi possível conectar ao ZapSign. Verifique sua internet.'
                }
            
            # Se não fornecer PDF, tentar encontrar ou gerar um
            if not caminho_pdf:
                caminho_pdf = self._encontrar_ou_gerar_pdf_contrato(dados_noiva)
            
            if not caminho_pdf or not os.path.exists(caminho_pdf):
                return {
                    'sucesso': False,
                    'erro': 'Não foi possível encontrar ou gerar o PDF do contrato para assinatura.'
                }
            
            # Preparar signatários
            signers = self._preparar_signatarios(dados_noiva)
            
            # Mensagem personalizada
            message = self._criar_mensagem_assinatura(dados_noiva)
            
            # Nome do documento
            nome_documento = f"Contrato Casamento - {dados_noiva['nome']}.pdf"
            
            print(f"📤 Enviando documento para ZapSign: {nome_documento}")
            
            # Criar documento no ZapSign
            resultado = self.zapsign_client.criar_documento(
                caminho_pdf, 
                signers, 
                nome_documento,
                message
            )
            
            if resultado:
                # Enviar para assinatura
                sucesso_envio = self.zapsign_client.enviar_para_assinatura(resultado['token'])
                
                if sucesso_envio:
                    print("🎉 Contrato enviado para assinatura digital com sucesso!")
                    
                    # Salvar informações da assinatura
                    self._salvar_info_assinatura(dados_noiva.get('id'), resultado)
                    
                    return {
                        'sucesso': True,
                        'token': resultado.get('token'),
                        'url': resultado.get('url'),
                        'mensagem': 'Contrato enviado para assinatura digital com sucesso!'
                    }
                else:
                    return {
                        'sucesso': False,
                        'erro': 'Falha ao enviar documento para assinatura.'
                    }
            else:
                return {
                    'sucesso': False,
                    'erro': 'Falha ao criar documento no ZapSign.'
                }
                    
        except Exception as e:
            print(f"❌ Erro ao enviar para assinatura: {e}")
            return {
                'sucesso': False,
                'erro': f'Erro inesperado: {str(e)}'
            }

    def _encontrar_ou_gerar_pdf_contrato(self, dados):
        """Encontrar ou gerar PDF do contrato para assinatura"""
        try:
            # Primeiro, tentar encontrar PDF existente
            nome_base = self._sanitizar_nome_arquivo(dados['nome'])
            id_noiva = dados.get('id', '')
            
            if id_noiva:
                padrao = f"contrato_{id_noiva}_{nome_base}.pdf"
            else:
                padrao = f"contrato_{nome_base}.pdf"
            
            arquivos = glob.glob(padrao)
            if arquivos:
                print(f"📁 PDF encontrado: {arquivos[0]}")
                return arquivos[0]
            
            # Se não encontrou, tentar gerar o contrato
            print("🔍 PDF não encontrado, gerando contrato...")
            sucesso = self.gerar_contrato(dados)
            
            if sucesso:
                # Buscar novamente após gerar
                arquivos = glob.glob(padrao)
                if arquivos:
                    return arquivos[0]
            
            return None
            
        except Exception as e:
            print(f"❌ Erro ao buscar/gerar PDF: {e}")
            return None

    def _preparar_signatarios(self, dados_noiva):
        """Preparar lista de signatários para o ZapSign"""
        # No sandbox, usar emails de teste
        email_noiva = dados_noiva.get('email', 'noiva.teste@zapsign.com.br')
        email_contratado = "contratado.teste@zapsign.com.br"
        
        signers = [
            {
                "name": dados_noiva['nome'],
                "email": email_noiva,
                "auth_mode": "assinaturaTela",
                "send_automatic_email": True,
                "signature_order": 1,
                "phone_number": dados_noiva.get('telefone', '')
            }
        ]
        
        # Adicionar contratado baseado na seleção
        contratado_nome = self._obter_nome_contratado(dados_noiva)
        signers.append({
            "name": contratado_nome,
            "email": email_contratado,
            "auth_mode": "assinaturaTela", 
            "send_automatic_email": True,
            "signature_order": 2
        })
        
        return signers

    def _criar_mensagem_assinatura(self, dados_noiva):
        """Criar mensagem personalizada para os signatários"""
        return f"""Prezados,

Segue contrato para casamento de {dados_noiva['nome']} marcado para {dados_noiva.get('data', 'data a definir')}.

Por favor, assinem digitalmente o documento.

Atenciosamente,
Sistema de Gestão de Casamentos"""

    def _obter_nome_contratado(self, dados):
        """Obter nome do contratado baseado na seleção"""
        contratado_map = {
            'helvecio': 'Helvécio Paz',
            'brunelly': 'Brunelly Silva', 
            'gabriel': 'Gabriel Costa'
        }
        
        selecionado = dados.get('contratado_selecionado', 'helvecio')
        return contratado_map.get(selecionado, 'Contratado')

    def _salvar_info_assinatura(self, id_casamento, dados_assinatura):
        """Salvar informações da assinatura (para futuras extensões)"""
        try:
            if not id_casamento:
                return
                
            print(f"✅ Informações de assinatura salvas para ID {id_casamento}")
            print(f"   Token: {dados_assinatura.get('token')}")
            print(f"   URL: {dados_assinatura.get('url')}")
            
        except Exception as e:
            print(f"⚠️ Erro ao salvar info assinatura: {e}")

    def verificar_status_assinatura(self, doc_token):
        """Verificar status da assinatura"""
        try:
            return self.zapsign_client.verificar_status(doc_token)
        except Exception as e:
            print(f"❌ Erro ao verificar status: {e}")
            return None

    def testar_conexao_zapsign(self):
        """Testar conexão com ZapSign"""
        try:
            return self.zapsign_client.testar_conexao()
        except Exception as e:
            print(f"❌ Erro no teste de conexão: {e}")
            return False

    def listar_documentos_zapsign(self):
        """Listar documentos no ZapSign"""
        try:
            return self.zapsign_client.listar_documentos()
        except Exception as e:
            print(f"❌ Erro ao listar documentos: {e}")
            return None

    def baixar_documento_assinado(self, doc_token, caminho_destino=None):
        """Baixar documento assinado"""
        try:
            return self.zapsign_client.baixar_documento(doc_token, caminho_destino)
        except Exception as e:
            print(f"❌ Erro ao baixar documento: {e}")
            return None

    # MÉTODOS DE DIAGNÓSTICO E RELATÓRIO
    
    def gerar_relatorio_status(self):
        """Gerar relatório de status do DocumentManager"""
        status_pdf = self.obter_status_conversor()
        status_zapsign = self.testar_conexao_zapsign()
        
        return {
            'pdf_converter': {
                'disponivel': status_pdf['disponivel'],
                'metodo': status_pdf['metodo'],
                'timestamp': datetime.datetime.now().isoformat()
            },
            'zapsign': {
                'conectado': status_zapsign,
                'modo': 'Sandbox' if self.zapsign_client.sandbox else 'Produção',
                'timestamp': datetime.datetime.now().isoformat()
            },
            'sistema': {
                'documentos_gerados': self._contar_documentos_gerados(),
                'timestamp': datetime.datetime.now().isoformat()
            }
        }

    def _contar_documentos_gerados(self):
        """Contar documentos gerados no diretório atual"""
        try:
            contratos = len(glob.glob("contrato_*.docx")) + len(glob.glob("contrato_*.pdf"))
            recibos = len(glob.glob("recibo_*.docx")) + len(glob.glob("recibo_*.pdf"))
            avisos = len(glob.glob("*_SEM_PDF.txt"))
            
            return {
                'contratos': contratos,
                'recibos': recibos,
                'avisos_sem_pdf': avisos,
                'total': contratos + recibos + avisos
            }
        except:
            return {'contratos': 0, 'recibos': 0, 'avisos_sem_pdf': 0, 'total': 0}

# Instância global para uso em outros módulos
document_manager = DocumentManager()