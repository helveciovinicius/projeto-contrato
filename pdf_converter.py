# pdf_converter.py
import os
import glob
import datetime
import subprocess
import sys

class PDFConverter:
    def __init__(self):
        self.convert_disponivel = False
        self.metodo_conversao = None
        self._detectar_conversores()
    
    def _detectar_conversores(self):
        """Detectar qual método de conversão está disponível"""
        conversores = [
            self._testar_docx2pdf,
            self._testar_comtypes,
            self._testar_libreoffice,
            self._testar_pandoc
        ]
        
        for teste_conversor in conversores:
            nome_metodo, disponivel = teste_conversor()
            if disponivel:
                self.convert_disponivel = True
                self.metodo_conversao = nome_metodo
                print(f"✅ Conversor PDF detectado: {nome_metodo}")
                return
        
        print("❌ Nenhum conversor PDF disponível")
        print("💡 O sistema funcionará, mas sem conversão para PDF")
    
    def _testar_docx2pdf(self):
        """Testar se docx2pdf está disponível"""
        try:
            from docx2pdf import convert
            return "docx2pdf", True
        except ImportError:
            return "docx2pdf", False
    
    def _testar_comtypes(self):
        """Testar se comtypes + Word está disponível (Windows)"""
        try:
            import comtypes.client
            # Testar se o Word está disponível
            try:
                word = comtypes.client.CreateObject('Word.Application')
                word.Visible = False
                word.Quit()
                return "comtypes+Word", True
            except:
                return "comtypes+Word", False
        except ImportError:
            return "comtypes+Word", False
    
    def _testar_libreoffice(self):
        """Testar se LibreOffice está disponível"""
        try:
            # Verificar se LibreOffice está instalado
            if sys.platform == "win32":
                cmd = ["where", "soffice"]
            else:
                cmd = ["which", "libreoffice"]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                return "LibreOffice", True
            return "LibreOffice", False
        except:
            return "LibreOffice", False
    
    def _testar_pandoc(self):
        """Testar se Pandoc está disponível"""
        try:
            result = subprocess.run(["pandoc", "--version"], capture_output=True, text=True)
            if result.returncode == 0:
                return "Pandoc", True
            return "Pandoc", False
        except:
            return "Pandoc", False
    
    def docx_para_pdf(self, caminho_docx):
        """Converter DOCX para PDF usando o melhor método disponível"""
        try:
            if not self.convert_disponivel:
                print("❌ Nenhum conversor PDF disponível")
                return self._criar_aviso_sem_pdf(caminho_docx)
            
            print(f"🔄 Convertendo: {caminho_docx}")
            
            if not os.path.exists(caminho_docx):
                print(f"❌ Arquivo DOCX não encontrado: {caminho_docx}")
                return None
            
            # Caminho do PDF de saída
            caminho_pdf = caminho_docx.replace('.docx', '.pdf')
            
            # Limpar PDF anterior se existir
            self._limpar_pdf_anterior(caminho_pdf)
            
            # Converter baseado no método disponível
            sucesso = False
            
            if self.metodo_conversao == "docx2pdf":
                sucesso = self._converter_docx2pdf(caminho_docx, caminho_pdf)
            elif self.metodo_conversao == "comtypes+Word":
                sucesso = self._converter_comtypes(caminho_docx, caminho_pdf)
            elif self.metodo_conversao == "LibreOffice":
                sucesso = self._converter_libreoffice(caminho_docx, caminho_pdf)
            elif self.metodo_conversao == "Pandoc":
                sucesso = self._converter_pandoc(caminho_docx, caminho_pdf)
            
            if sucesso and os.path.exists(caminho_pdf):
                tamanho = os.path.getsize(caminho_pdf)
                print(f"✅ PDF gerado com sucesso: {caminho_pdf} ({tamanho} bytes)")
                return caminho_pdf
            else:
                print("❌ Falha na conversão para PDF")
                return self._criar_aviso_sem_pdf(caminho_docx)
                
        except Exception as e:
            print(f"❌ Erro na conversão PDF: {str(e)}")
            return self._criar_aviso_sem_pdf(caminho_docx)
    
    def _converter_docx2pdf(self, caminho_docx, caminho_pdf):
        """Converter usando docx2pdf"""
        try:
            from docx2pdf import convert
            convert(caminho_docx, caminho_pdf)
            return True
        except Exception as e:
            print(f"❌ Erro no docx2pdf: {e}")
            return False
    
    def _converter_comtypes(self, caminho_docx, caminho_pdf):
        """Converter usando Microsoft Word via COM (Windows)"""
        try:
            import comtypes.client
            word = comtypes.client.CreateObject('Word.Application')
            word.Visible = False
            
            # Converter caminhos para absolutos
            caminho_docx_abs = os.path.abspath(caminho_docx)
            caminho_pdf_abs = os.path.abspath(caminho_pdf)
            
            doc = word.Documents.Open(caminho_docx_abs)
            doc.SaveAs(caminho_pdf_abs, FileFormat=17)  # 17 = PDF
            doc.Close()
            word.Quit()
            return True
        except Exception as e:
            print(f"❌ Erro no Word/COM: {e}")
            return False
    
    def _converter_libreoffice(self, caminho_docx, caminho_pdf):
        """Converter usando LibreOffice"""
        try:
            # Criar diretório de saída se não existir
            output_dir = os.path.dirname(caminho_pdf) or "."
            
            cmd = [
                "libreoffice",
                "--headless",
                "--convert-to", "pdf",
                "--outdir", output_dir,
                caminho_docx
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                return True
            else:
                print(f"❌ LibreOffice erro: {result.stderr}")
                return False
        except Exception as e:
            print(f"❌ Erro no LibreOffice: {e}")
            return False
    
    def _converter_pandoc(self, caminho_docx, caminho_pdf):
        """Converter usando Pandoc"""
        try:
            cmd = [
                "pandoc",
                caminho_docx,
                "-o", caminho_pdf
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            return result.returncode == 0
        except Exception as e:
            print(f"❌ Erro no Pandoc: {e}")
            return False
    
    def _limpar_pdf_anterior(self, caminho_pdf):
        """Remover PDF anterior se existir"""
        if os.path.exists(caminho_pdf):
            try:
                os.remove(caminho_pdf)
                print(f"🗑️  PDF anterior removido: {caminho_pdf}")
            except Exception as e:
                print(f"⚠️  Não foi possível remover PDF anterior: {e}")
    
    def _criar_aviso_sem_pdf(self, caminho_docx):
        """Criar arquivo de aviso quando não há conversor PDF"""
        try:
            aviso_path = caminho_docx.replace('.docx', '_SEM_PDF.txt')
            with open(aviso_path, 'w', encoding='utf-8') as f:
                f.write("AVISO: CONVERSOR PDF NÃO DISPONÍVEL\n")
                f.write("====================================\n")
                f.write(f"Arquivo DOCX: {os.path.basename(caminho_docx)}\n")
                f.write(f"Data: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
                f.write("\n")
                f.write("Para converter para PDF, instale uma das opções:\n")
                f.write("1. pip install docx2pdf\n")
                f.write("2. Microsoft Word + pip install comtypes\n")
                f.write("3. LibreOffice (gratuito)\n")
                f.write("4. Pandoc\n")
            
            print(f"📝 Aviso criado: {aviso_path}")
            return None
        except Exception as e:
            print(f"⚠️  Erro ao criar aviso: {e}")
            return None
    
    def verificar_conversao_disponivel(self):
        """Verificar se a conversão está disponível"""
        return self.convert_disponivel
    
    def obter_metodo_conversao(self):
        """Obter método de conversão atual"""
        return self.metodo_conversao
    
    def listar_pdfs_convertidos(self, nome_noiva, id_noiva=None):
        """Listar PDFs convertidos de uma noiva"""
        pdfs = []
        
        # Padrões de busca
        padroes_busca = [f"*{nome_noiva}*.pdf"]
        if id_noiva:
            padroes_busca.append(f"*{id_noiva}*.pdf")
        
        for padrao in padroes_busca:
            arquivos = glob.glob(padrao)
            for arquivo in arquivos:
                if 'contrato' in arquivo.lower():
                    tipo = "Contrato PDF"
                elif 'recibo' in arquivo.lower():
                    tipo = "Recibo PDF"
                else:
                    tipo = "PDF"
                
                pdfs.append({
                    'tipo': tipo,
                    'caminho': arquivo,
                    'nome_arquivo': os.path.basename(arquivo),
                    'modificacao': datetime.datetime.fromtimestamp(os.path.getmtime(arquivo))
                })
        
        return pdfs
    
    def listar_avisos_sem_pdf(self, nome_noiva, id_noiva=None):
        """Listar arquivos de aviso quando não foi possível converter para PDF"""
        avisos = []
        
        # Padrões de busca
        padroes_busca = [f"*{nome_noiva}*_SEM_PDF.txt"]
        if id_noiva:
            padroes_busca.append(f"*{id_noiva}*_SEM_PDF.txt")
        
        for padrao in padroes_busca:
            arquivos = glob.glob(padrao)
            for arquivo in arquivos:
                avisos.append({
                    'tipo': "Aviso Sem PDF",
                    'caminho': arquivo,
                    'nome_arquivo': os.path.basename(arquivo),
                    'modificacao': datetime.datetime.fromtimestamp(os.path.getmtime(arquivo))
                })
        
        return avisos
    
    def instalar_dependencias(self):
        """Tentar instalar dependências automaticamente"""
        print("🔧 Tentando instalar dependências...")
        
        dependencias = [
            "docx2pdf",
            "comtypes"
        ]
        
        for dep in dependencias:
            try:
                print(f"📦 Instalando {dep}...")
                subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
                print(f"✅ {dep} instalado com sucesso")
            except subprocess.CalledProcessError:
                print(f"❌ Falha ao instalar {dep}")
        
        # Recarregar conversores após instalação
        self._detectar_conversores()

# Instância global para uso em outros módulos
pdf_converter = PDFConverter()