
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import tempfile
import os

class ModelosEmbed:
    def __init__(self):
        self.contratados = {
            "helvecio": {
                "nome": "Helvécio Vinícius Teles de Lima",
                "nacionalidade": "brasileiro",
                "cpf": "063.248.566-31", 
                "rg": "",
                "endereco": "Rua dos Motoristas nº260, bairro Santa Tereza, nesta cidade de Formiga/MG"
            },
            "brunelly": {
                "nome": "Brunelly Cristina Leal",
                "nacionalidade": "brasileira", 
                "cpf": "098.933.646-80",
                "rg": "MG-17.579.404",
                "endereco": "Rua Alexandre Tavares do Couto nº 518A, bairro Novo Santo Antônio, nesta cidade de Formiga/MG"
            },
            "gabriel": {
                "nome": "Gabriel Vaz de Oliveira",
                "nacionalidade": "brasileiro",
                "estado_civil": "solteiro",
                "cpf": "124.064.846-45",
                "rg": "MG-16.560.055", 
                "endereco": "Rua Padre Eustáquio nº 10, bairro Nossa Senhora de Lourdes, nesta cidade de Formiga/MG"
            }
        }
    
    def obter_modelo(self, tipo, contratado_selecionado="helvecio", incluir_som=False, incluir_lanche=False):
        """Retornar caminho para modelo temporário"""
        if tipo == "contrato":
            return self._criar_modelo_contrato(contratado_selecionado, incluir_som, incluir_lanche)
        elif tipo == "recibo":
            return self._criar_modelo_recibo()
        else:
            raise ValueError(f"Tipo de modelo desconhecido: {tipo}")
    
    def _criar_modelo_contrato(self, contratado_selecionado, incluir_som=False, incluir_lanche=False):
        """Criar modelo de contrato programaticamente"""
        doc = Document()
        
        # Configurar estilo padrão
        style = doc.styles['Normal']
        font = style.font
        font.name = 'Arial'
        font.size = Pt(12)
        
        # Título
        titulo = doc.add_heading('CONTRATO DE PRESTAÇÃO DE SERVIÇOS MUSICAIS', level=1)
        titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        doc.add_paragraph('PARA CERIMÔNIA MATRIMONIAL')
        doc.add_paragraph('Protegido pela Lei nº 9.610, de 19/02/1998 - Lei de Direitos Autorais')
        doc.add_paragraph()
        
        # Obter dados do contratado selecionado
        contratado = self.contratados.get(contratado_selecionado, self.contratados["helvecio"])
        
        # Conteúdo do contrato
        conteudo = [
            'IDENTIFICAÇÃO DAS PARTES CONTRATANTES',
            'CONTRATANTES:',
            '{NOME}, brasileiro(a), portador(a) do RG {RG} e do CPF {CPF}, residente e domiciliado(a) no endereço {ENDEREÇO}.',
            '',
            'CONTRATADO:',
            self._formatar_dados_contratado(contratado),
            '',
            'As partes acima identificadas têm, entre si, justo e acertado, o presente Contrato de Prestação de Serviços Musicais, que se regerá pelas cláusulas seguintes e pelas condições descritas no presente.',
            '',
            'DO OBJETO DO CONTRATO',
            'Cláusula Primeira. O presente contrato tem como objeto a prestação de serviços sonográficos, que incluem as atividades de acompanhamento musical de {FORMACAO} durante a cerimônia de casamento por parte do CONTRATADO ao CONTRATANTE, no evento a ser realizado no dia {DATA}, às {HORA} no(a) {LOCAL}, devendo o CONTRATADO comparecer ao local com meia hora de antecedência para a execução das atividades prestadas neste instrumento.',
            '',
            'Parágrafo Primeiro. O CONTRATADO prestará o serviço junto com os demais integrantes do grupo musical, sendo que se eventualmente houver necessidade de qualquer integrante do grupo ser substituído, o CONTRATADO fará a devida substituição sem necessidade de qualquer autorização ou comunicado prévio a CONTRATANTE, garantindo a substituição do membro por músico igualmente qualificado.',
            '',
            'DAS OBRIGAÇÕES DO CONTRATANTE',
            'Cláusula Segunda. Eventuais acordos de mútua obrigação entre CONTRATADA e CONTRATANTE extra supra no contrato serão tratados verbalmente no decorrer da organização do evento.'
        ]
        
        # ✅ ADICIONAR INCISOS BASEADOS NAS SELEÇÕES (COM PARÂMETROS CORRETOS)
        if incluir_som:
            conteudo.extend([
                '',
                'Inciso primeiro - (Fornecimento de Som)- Caso acordado entre as partes, o CONTRATANTE se responsabilizará pelo fornecimento de equipamento de som adequado para a execução da apresentação musical do grupo, bem como para eventual utilização pelo celebrante e/ou pelos noivos, restrito exclusivamente ao período da cerimônia.'
            ])
        
        if incluir_lanche:
            conteudo.extend([
                '',
                'Inciso segundo - (Fornecimento de Lanche)- Caso acordado entre as partes, o CONTRATANTE se compromete a disponibilizar um lanche simples aos músicos e equipe técnica presentes no evento, antes ou após a apresentação, de forma a atender às necessidades básicas dos profissionais.'
            ])
        
        # Restante do contrato
        conteudo.extend([
            '',
            'DO PAGAMENTO', 
            'Cláusula Terceira. O CONTRATANTE pagará ao CONTRATADO a quantia de R$ {VALOR} ({EXTENSO}).',
            '',
            'Parágrafo Primeiro. Deverá ser pago 100% do valor combinado no máximo até 7 dias antes da realização da cerimônia.',
            '',
            'Parágrafo Segundo. O valor descrito nesta cláusula dá plena e total quitação do presente contrato, independentemente de qualquer reajuste até a data do evento, inflação inesperada, aumento do dólar, etc.',
            '',
            'DAS CONDIÇÕES',
            'Cláusula Quarta. É necessário espaço físico hábil para o posicionamento dos músicos no momento do desempenho de suas atividades no local do referido evento.',
            '',
            'DO REPERTÓRIO',
            'Cláusula Quinta. O repertório musical a ser apresentado no dia da Cerimônia, será escolhido em comum acordo entre o CONTRATANTE e o CONTRATADO, mediante reunião previamente definida para tratar da questão.',
            '',
            'DA RESCISÃO',
            'Cláusula Sexta. Ambas as partes podem rescindir o presente contrato imotivadamente, sem necessidade de pagamento da multa prevista na CLÁUSULA SÉTIMA notificando a outra parte por escrito no prazo de 60 dias antes da data do evento.',
            '',
            'DA MULTA',
            'Cláusula Sétima. Fixa-se a cláusula penal de 10% sobre o valor do contrato para o caso de descumprimento de suas cláusulas, e multa de 2% acrescido de juros legais para o caso de descumprimento do pagamento.',
            '',
            'DAS CONDIÇÕES GERAIS',
            'Cláusula Oitava. As partes concordam que não há qualquer vínculo empregatício entre si, e os serviços não podem ser terceirizados sem autorização expressa do CONTRATANTE.',
            '',
            'DO FORO',
            'Cláusula Nona. Para dirimir quaisquer controvérsias oriundas do referido contrato, as partes elegem o foro da Comarca de Formiga/MG.',
            '',
            'Por estarem assim justos e contratados, firmam o presente instrumento, em duas vias.',
            '',
            'Formiga/MG, {HOJE}',
            '',
            '___________________________',
            '{NOME}',
            '',
            '___________________________', 
            f'{contratado["nome"]}'
        ])
        
        for linha in conteudo:
            if linha.isupper() and len(linha) > 10:
                doc.add_heading(linha, level=2)
            else:
                doc.add_paragraph(linha)
        
        # Salvar temporariamente
        temp_file = tempfile.NamedTemporaryFile(suffix='.docx', delete=False)
        doc.save(temp_file.name)
        return temp_file.name
    
    def _formatar_dados_contratado(self, contratado):
        """Formatar dados do contratado de acordo com suas informações específicas"""
        if contratado["nome"] == "Gabriel Vaz de Oliveira":
            return f'{contratado["nome"]}, {contratado["nacionalidade"]}, {contratado["estado_civil"]}, inscrito no CPF nº {contratado["cpf"]} e RG {contratado["rg"]}, residente e domiciliado à {contratado["endereco"]}.'
        elif contratado["rg"]:
            return f'{contratado["nome"]}, {contratado["nacionalidade"]}, inscrito no CPF {contratado["cpf"]} e RG: {contratado["rg"]}, residente e domiciliado à {contratado["endereco"]}.'
        else:
            return f'{contratado["nome"]}, {contratado["nacionalidade"]}, inscrito no CPF {contratado["cpf"]}, residente e domiciliado à {contratado["endereco"]}.'
    
    def _criar_modelo_recibo(self):
        """Criar modelo de recibo programaticamente"""
        doc = Document()
        
        # Configurar estilo
        style = doc.styles['Normal']
        font = style.font
        font.name = 'Arial'
        font.size = Pt(12)
        
        # Título
        titulo = doc.add_heading('RECIBO', level=1)
        titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_paragraph()
        
        # Conteúdo do recibo
        doc.add_paragraph('Recebi de {NOME}, o valor de R$ {VALOR} ({EXTENSO}), em {HOJE}, referente a serviço de apresentação musical em sua cerimônia de casamento a ser realizada em {DATA}.')
        doc.add_paragraph()
        doc.add_paragraph()
        doc.add_paragraph('_________________________')
        doc.add_paragraph('Helvécio Vinícius Teles de Lima')
        
        # Salvar temporariamente
        temp_file = tempfile.NamedTemporaryFile(suffix='.docx', delete=False)
        doc.save(temp_file.name)
        return temp_file.name
    
    def obter_lista_contratados(self):
        """Retornar lista de contratados disponíveis"""
        return [
            {"id": "helvecio", "nome": "Helvécio Vinícius Teles de Lima", "descricao": "Responsável principal"},
            {"id": "brunelly", "nome": "Brunelly Cristina Leal", "descricao": "Vocalista"},
            {"id": "gabriel", "nome": "Gabriel Vaz de Oliveira", "descricao": "Músico"}
        ]
