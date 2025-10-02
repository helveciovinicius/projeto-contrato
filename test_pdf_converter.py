# test_pdf_converter.py
from pdf_converter import PDFConverter
import os

def testar_pdf_converter():
    print("🧪 TESTANDO PDF CONVERTER")
    
    converter = PDFConverter()
    
    print(f"📊 Conversor disponível: {converter.verificar_conversao_disponivel()}")
    print(f"🔧 Método: {converter.obter_metodo_conversao()}")
    
    # Criar um arquivo DOCX de teste simples
    teste_docx = "teste_conversao.docx"
    criar_docx_teste(teste_docx)
    
    if os.path.exists(teste_docx):
        print(f"\n📄 Testando conversão de: {teste_docx}")
        resultado = converter.docx_para_pdf(teste_docx)
        
        if resultado:
            print(f"✅ Conversão bem-sucedida: {resultado}")
        else:
            print("❌ Falha na conversão")
        
        # Limpar arquivos de teste
        if os.path.exists(teste_docx):
            os.remove(teste_docx)
        pdf_test = teste_docx.replace('.docx', '.pdf')
        if os.path.exists(pdf_test):
            os.remove(pdf_test)
        aviso_test = teste_docx.replace('.docx', '_SEM_PDF.txt')
        if os.path.exists(aviso_test):
            os.remove(aviso_test)
    else:
        print("❌ Não foi possível criar arquivo de teste")

def criar_docx_teste(caminho):
    """Criar um DOCX simples para teste"""
    try:
        from docx import Document
        
        doc = Document()
        doc.add_heading('Documento de Teste PDF', 0)
        doc.add_paragraph('Este é um documento de teste para conversão PDF.')
        doc.add_paragraph(f'Gerado em: {datetime.datetime.now().strftime("%d/%m/%Y %H:%M")}')
        doc.save(caminho)
        print(f"✅ Arquivo de teste criado: {caminho}")
        return True
    except ImportError:
        print("❌ python-docx não disponível para criar arquivo de teste")
        return False

if __name__ == "__main__":
    import datetime
    testar_pdf_converter()