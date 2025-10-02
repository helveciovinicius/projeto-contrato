# ui_builder.py
import flet as ft
from utils.formatadores import *
import datetime
import pandas as pd

class UIBuilder:
    def __init__(self, page, data_manager):
        self.page = page
        self.data_manager = data_manager
        self.modo_atual = None
        self._criar_controles()
        self.sugestoes_visiveis = False
        self.lista_sugestoes = []
        self._desabilitar_todos_campos()
        self._campo_recriado = False
    
    def _criar_controles(self):
        """Criar controles com organização otimizada"""
        # ✅ BOTÕES SUPERIORES PRINCIPAIS
        self.botao_dashboard = ft.ElevatedButton(
            text="📊 DASHBOARD",
            icon=ft.icons.DASHBOARD,
            bgcolor=ft.colors.PURPLE_700,
            color=ft.colors.WHITE,
            height=40
        )

        # ✅ BOTÕES PARA STATUS
        self.botao_cancelar_evento = ft.ElevatedButton(
            text="❌ CANCELAR EVENTO",
            icon=ft.icons.CANCEL,
            bgcolor=ft.colors.RED_700,
            color=ft.colors.WHITE,
            height=40,
            visible=False
        )

        self.botao_alterar_data = ft.ElevatedButton(
            text="📅 ALTERAR DATA", 
            icon=ft.icons.CALENDAR_MONTH,
            bgcolor=ft.colors.ORANGE_700,
            color=ft.colors.WHITE,
            height=40,
            visible=False
        )

        self.botao_reativar_evento = ft.ElevatedButton(
            text="🔄 REATIVAR EVENTO",
            icon=ft.icons.REPLAY,
            bgcolor=ft.colors.GREEN_700,
            color=ft.colors.WHITE,
            height=40,
            visible=False
        )
        
        self.botao_calendario = ft.ElevatedButton(
            text="📅 CALENDÁRIO",
            icon=ft.icons.CALENDAR_MONTH,
            bgcolor=ft.colors.DEEP_ORANGE_700,
            color=ft.colors.WHITE,
            height=40
        )
        
        self.botao_consultar_evento = ft.ElevatedButton(
            text="🔍 CONSULTAR EVENTO",
            icon=ft.icons.SEARCH,
            bgcolor=ft.colors.BLUE_700,
            color=ft.colors.WHITE,
            height=40
        )
        
        # ✅ BOTÕES DE GERENCIAMENTO
        self.botao_gerenciar_documentos = ft.ElevatedButton(
            text="📁 DOCUMENTOS",
            icon=ft.icons.FOLDER_OPEN,
            bgcolor=ft.colors.ORANGE_700,
            color=ft.colors.WHITE,
            height=40,
            visible=False
        )
        
        self.botao_assinatura_digital = ft.ElevatedButton(
            text="🖊️ ASSINATURA DIGITAL",
            icon=ft.icons.EDIT_DOCUMENT,
            bgcolor=ft.colors.DEEP_PURPLE_700,
            color=ft.colors.WHITE,
            height=40,
            visible=False
        )
        
        self.botao_equipe = ft.ElevatedButton(
            text="👥 EQUIPE",
            icon=ft.icons.GROUP,
            bgcolor=ft.colors.TEAL_700,
            color=ft.colors.WHITE,
            height=40,
            visible=False
        )
        
        # ✅ MODO DE TRABALHO (NA PÁGINA INICIAL)
        self.radio_modo = ft.RadioGroup(
            content=ft.Row([
                ft.Radio(value="contrato", label="GERAR CONTRATO"),
                ft.Radio(value="recibo", label="GERAR RECIBO"),
            ], spacing=20),
            value=None
        )
        
        # ✅ CONFIGURAÇÕES DO CONTRATO (VISÍVEIS APENAS NO MODO CONTRATO)
        self.seletor_contratado = ft.Dropdown(
            label="",
            width=200,
            options=[
                ft.dropdown.Option("helvecio", "Helvécio"),
                ft.dropdown.Option("brunelly", "Brunelly"),
                ft.dropdown.Option("gabriel", "Gabriel")
            ],
            value="helvecio"
        )
        
        self.checkbox_som = ft.Checkbox(
            label="Com som",
            value=False
        )
        
        self.checkbox_lanche = ft.Checkbox(
            label="Com lanche", 
            value=False
        )
        
        # ✅ CAMPOS DO FORMULÁRIO (NA PÁGINA INICIAL)
        self.campo_nome = ft.TextField(
            label="Nome da Noiva",
            width=300,
            filled=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400,
            on_change=self._pesquisar_noivas_tempo_real
        )
        
        # ✅ CONTAINER PARA SUGESTÕES
        self.container_sugestoes = ft.Container(
            content=ft.Column([]),
            bgcolor=ft.colors.WHITE,
            border=ft.border.all(1, ft.colors.GREY_300),
            border_radius=5,
            padding=5,
            visible=False,
            width=300
        )
        
        self.campo_data = ft.TextField(
            label="Data",
            width=120,
            on_change=self._validar_data_digitada,
            filled=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        self.campo_hora = ft.TextField(
            label="Hora",
            width=100,
            on_change=format_hora_input,
            filled=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        self.campo_endereco = ft.TextField(
            label="Endereço",
            width=350,
            filled=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        self.campo_cidade = ft.TextField(
            label="Cidade",
            width=150,
            filled=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        self.campo_local = ft.TextField(
            label="Local da Cerimônia",
            width=300,
            filled=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        self.campo_formacao = ft.TextField(
            label="Formação Musical",
            width=200,
            filled=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        self.campo_rg = ft.TextField(
            label="RG",
            width=150,
            on_change=format_cpf_input,
            filled=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        self.campo_cpf = ft.TextField(
            label="CPF",
            width=150,
            on_change=format_cpf_input,
            filled=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        self.campo_telefone = ft.TextField(
            label="Telefone",
            width=150,
            on_change=format_phone_input,
            filled=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        self.campo_valor_contrato = ft.TextField(
            label="Valor do Contrato R$",
            width=180,
            filled=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        self.campo_valor_pago = ft.TextField(
            label="Valor Pago R$",
            width=180,
            filled=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        # ✅ BOTÃO GERAR (PÁGINA INICIAL)
        self.botao_gerar = ft.ElevatedButton(
            text="🎉 GERAR DOCUMENTO",
            icon=ft.icons.DESCRIPTION,
            bgcolor=ft.colors.GREEN_700,
            color=ft.colors.WHITE,
            height=50,
            width=300
        )
        
        # ✅ CONTROLES PARA CONSULTA DE EVENTO (DIÁLOGO)
        self.dropdown_noivas = ft.Dropdown(
            label="Selecione a noiva",
            width=400,
            options=[],
            filled=True,
            bgcolor=ft.colors.BLUE_50
        )
        
        # ✅ CONTAINER PARA BOTÕES DE STATUS (NOVO - ESSENCIAL)
        self.status_container = ft.Container(
            content=ft.Column([
                ft.Text("🎛️ GERENCIAR STATUS DO EVENTO", size=14, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700),
                ft.Column([
                    ft.Row([
                        self.botao_cancelar_evento,
                        self.botao_alterar_data,
                        self.botao_reativar_evento,
                    ], spacing=10),
                    ft.Row([
                        self.botao_equipe,
                        self.botao_gerenciar_documentos,
                        self.botao_assinatura_digital
                    ], spacing=10)
                ], spacing=10, alignment=ft.CrossAxisAlignment.START)
            ]),
            padding=15,
            bgcolor=ft.colors.WHITE,
            border=ft.border.all(1, ft.colors.BLUE_100),
            border_radius=10,
            visible=True  # Inicialmente oculto
        )
    
    def criar_conteudo_inicial(self):
        """Criar conteúdo para a página inicial (geração de documentos)"""
        return ft.Column([
            # ✅ MODO DE TRABALHO COM CONTRATADO AO LADO
            ft.Container(
                content=ft.Row([
                    # Coluna da esquerda: Seleção do tipo de documento
                    ft.Column([
                        ft.Text("SELECIONE O TIPO DE DOCUMENTO", size=14, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700),
                        self.radio_modo,
                    ], expand=2),
                    
                    # Coluna da direita: Configurações do contrato (só aparece quando contrato selecionado)
                    ft.Container(
                        content=ft.Row([
                            # Contratado
                            ft.Column([
                                ft.Text("Responsável:", size=12, color=ft.colors.GREY_700),
                                self.seletor_contratado
                            ]),
                            
                            # Opções adicionais
                            ft.Column([
                                ft.Text("", size=12, color=ft.colors.GREY_700),
                                ft.Column([
                                    self.checkbox_som,
                                    self.checkbox_lanche
                                ])
                            ])
                        ], spacing=20),
                        visible=False,
                        expand=3
                    )
                ], spacing=30),
                padding=15,
                bgcolor=ft.colors.WHITE,
                border=ft.border.all(1, ft.colors.BLUE_100),
                border_radius=10
            ),
            
            # ✅ FICHA DA NOIVA
            ft.Container(
                content=ft.Column([
                    ft.Text("DADOS DO CASAMENTO", size=14, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700),
                    
                    # ✅ LINHA 1: Nome da Noiva com pesquisa + Data + Hora
                    ft.Row([
                        # Container do campo nome com sugestões
                        ft.Column([
                            ft.Container(
                                content=self.campo_nome,
                                width=300
                            ),
                            self.container_sugestoes
                        ], spacing=0),
                        self.campo_data,
                        self.campo_hora
                    ], spacing=10),
                    
                    # Linha 2: Endereço, Cidade
                    ft.Row([
                        self.campo_endereco,
                        self.campo_cidade
                    ], spacing=10),
                    
                    # Linha 3: Local, Formação
                    ft.Row([
                        self.campo_local,
                        self.campo_formacao
                    ], spacing=10),
                    
                    # Linha 4: RG, CPF, Telefone
                    ft.Row([
                        self.campo_rg,
                        self.campo_cpf,
                        self.campo_telefone
                    ], spacing=10),
                    
                    # Linha 5: Valores
                    ft.Row([
                        self.campo_valor_contrato,
                        self.campo_valor_pago
                    ], spacing=10),
                ]),
                padding=15,
                bgcolor=ft.colors.WHITE,
                border=ft.border.all(1, ft.colors.BLUE_100),
                border_radius=10
            ),
            
            # ✅ BOTÃO GERAR
            ft.Container(
                content=ft.Row([
                    self.botao_gerar
                ], alignment=ft.MainAxisAlignment.CENTER),
                padding=20
            )
        ])
    
    def _pesquisar_noivas_tempo_real(self, e):
        """Pesquisar noivas em tempo real conforme digitação"""
        try:
            termo = e.control.value.strip() if hasattr(e, 'control') else self.campo_nome.value.strip()
            
            # Pesquisar a partir do primeiro caractere
            if len(termo) < 1:
                self.container_sugestoes.visible = False
                self.page.update()
                return
            
            # Carregar todas as noivas
            df = self.data_manager.carregar_dados()
            if df.empty:
                # ✅ MENSAGEM QUANDO NÃO HÁ DADOS NO BANCO
                self.container_sugestoes.content = ft.Column([
                    ft.Container(
                        content=ft.Row([
                            ft.Icon(ft.icons.INFO, size=16, color=ft.colors.ORANGE),
                            ft.Text("Nenhuma noiva cadastrada no sistema", size=12, color=ft.colors.GREY_600),
                        ]),
                        padding=10
                    )
                ])
                self.container_sugestoes.height = 45
                self.container_sugestoes.visible = True
                self.page.update()
                return
            
            # ✅ FILTRAR APENAS EVENTOS FUTUROS NO MODO RECIBO
            if self.modo_atual == "recibo":
                hoje = datetime.date.today()
                
                # Converter datas e filtrar eventos futuros
                df_filtrado = df.copy()
                df_filtrado['data'] = pd.to_datetime(df_filtrado['data'], errors='coerce')
                df_filtrado = df_filtrado.dropna(subset=['data'])
                df_filtrado = df_filtrado[df_filtrado['data'].dt.date >= hoje]
                
                # Aplicar filtro por nome nos eventos futuros
                noivas_filtradas = df_filtrado[
                    df_filtrado['nome'].str.lower().str.startswith(termo.lower())
                ].head(10)
                
                print(f"🔍 Modo RECIBO - Buscando em {len(noivas_filtradas)} eventos futuros")
            else:
                # No modo contrato, mostrar todas as noivas
                noivas_filtradas = df[
                    df['nome'].str.lower().str.startswith(termo.lower())
                ].head(10)
            
            # Criar lista de sugestões
            sugestoes = []
            for _, noiva in noivas_filtradas.iterrows():
                nome = noiva['nome']
                data = noiva.get('data', '')
                if hasattr(data, 'strftime'):
                    data_str = data.strftime('%d/%m/%Y')
                else:
                    data_str = str(data)
                
                btn_sugestao = ft.TextButton(
                    text=f"{nome} ({data_str})",
                    data=noiva.to_dict(),  # Armazenar todos os dados da noiva
                    on_click=self._selecionar_sugestao,
                    style=ft.ButtonStyle(
                        color=ft.colors.BLUE_700,
                        padding=ft.padding.symmetric(5, 10)
                    )
                )
                sugestoes.append(btn_sugestao)
            
            # Atualizar container de sugestões
            if sugestoes:
                self.container_sugestoes.content = ft.Column(sugestoes, spacing=2)
                self.container_sugestoes.height = None
                self.container_sugestoes.visible = True
            else:
                # ✅ MENSAGEM ESPECÍFICA PARA MODO RECIBO SEM EVENTOS FUTUROS
                if self.modo_atual == "recibo":
                    mensagem = f"Nenhum evento futuro encontrado para '{termo}'"
                else:
                    mensagem = f"Nenhuma noiva encontrada para '{termo}'"
                    
                self.container_sugestoes.content = ft.Column([
                    ft.Container(
                        content=ft.Row([
                            ft.Icon(ft.icons.SEARCH_OFF, size=16, color=ft.colors.GREY_500),
                            ft.Text(mensagem, size=12, color=ft.colors.GREY_600),
                        ]),
                        padding=10
                    )
                ])
                self.container_sugestoes.height = 45
                self.container_sugestoes.visible = True
                    
            self.page.update()
            
        except Exception as ex:
            print(f"❌ Erro na pesquisa em tempo real: {ex}")
            self.container_sugestoes.content = ft.Column([
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.icons.ERROR, size=16, color=ft.colors.RED),
                        ft.Text("Erro na pesquisa", size=12, color=ft.colors.GREY_600),
                    ]),
                    padding=10
                )
            ])
            self.container_sugestoes.height = 45
            self.container_sugestoes.visible = True
            self.page.update()
    
    def _selecionar_sugestao(self, e):
        """Selecionar uma sugestão da lista"""
        try:
            dados_noiva = e.control.data
            
            print(f"🔍 Dados da noiva selecionada: {dados_noiva}")
            
            # Preencher o campo nome
            self.campo_nome.value = dados_noiva.get('nome', '')
            
            # Preencher automaticamente os outros campos se disponíveis
            if self.modo_atual == "recibo":
                # No modo recibo, preencher apenas valor pago
                valor_pago = dados_noiva.get('valor_pago', '')
                if valor_pago:
                    self.campo_valor_pago.value = str(valor_pago)
                
                # ✅ CONVERTER TIMESTAMP PARA STRING E APLICAR VALIDAÇÃO
                data_evento = dados_noiva.get('data', '')
                if data_evento:
                    # Converter Timestamp para string no formato dd/mm/aaaa
                    if hasattr(data_evento, 'strftime'):
                        data_str = data_evento.strftime('%d/%m/%Y')
                    else:
                        data_str = str(data_evento)
                        try:
                            if '-' in data_str:
                                partes = data_str.split('-')
                                if len(partes) >= 3:
                                    data_str = f"{partes[2]}/{partes[1]}/{partes[0]}"
                        except:
                            pass
                    
                    # ✅ AGORA APLICAMOS A VALIDAÇÃO QUE DECIDE SE MOSTRA OU OCULTA A DATA
                    self.campo_data.value = data_str
                    self._validar_data_visualmente()  # ✅ ESTA LINHA DECIDIRÁ SE MOSTRA OU OCULTA
                    
            elif self.modo_atual == "contrato":
                # No modo contrato, preencher todos os campos
                data_evento = dados_noiva.get('data', '')
                if data_evento and hasattr(data_evento, 'strftime'):
                    self.campo_data.value = data_evento.strftime('%d/%m/%Y')
                else:
                    self.campo_data.value = str(data_evento) if data_evento else ''
                    
                self.campo_endereco.value = dados_noiva.get('endereco', '')
                self.campo_local.value = dados_noiva.get('local', '')
                self.campo_rg.value = dados_noiva.get('rg', '')
                self.campo_cpf.value = dados_noiva.get('cpf', '')
                self.campo_telefone.value = dados_noiva.get('telefone', '')
                self.campo_cidade.value = dados_noiva.get('cidade', '')
                self.campo_hora.value = dados_noiva.get('hora', '')
                self.campo_formacao.value = dados_noiva.get('formacao', '')
                self.campo_valor_contrato.value = str(dados_noiva.get('valor', ''))
            
            # Esconder sugestões
            self.container_sugestoes.visible = False
            
            self.page.update()
            
        except Exception as ex:
            print(f"❌ Erro ao selecionar sugestão: {ex}")
    
    def configurar_modo_formulario(self, modo):
        """Configurar modo do formulário na página inicial"""
        print(f"🔄 Modo selecionado: {modo}")
        
        # ✅ GUARDAR MODO ATUAL
        self.modo_atual = modo
        
        # ✅ LIMPAR CAMPOS ANTES DE CONFIGURAR O NOVO MODO
        self._limpar_campos_ao_mudar_modo()
        
        # Buscar o container das configurações
        container_config = None
        if len(self.page.controls) > 1:
            conteudo_principal = self.page.controls[1]  # Column principal
            if hasattr(conteudo_principal, 'controls') and len(conteudo_principal.controls) > 0:
                container_modo_trabalho = conteudo_principal.controls[0]
                if (hasattr(container_modo_trabalho, 'content') and 
                    hasattr(container_modo_trabalho.content, 'controls') and
                    len(container_modo_trabalho.content.controls) > 1):
                    
                    container_config = container_modo_trabalho.content.controls[1]
        
        # Configurar baseado no modo
        if modo == "contrato":
            print("🎉 Mostrando configurações do contrato...")
            
            # TORNAR O CONTAINER VISÍVEL
            if container_config:
                container_config.visible = True
            
            # ✅ CONFIGURAR CAMPO NOME PARA MODO CONTRATO (SEM LUPAS E SEM BUSCA)
            self.campo_nome.prefix = None
            self.campo_nome.prefix_text = None
            self.campo_nome.label = "Nome da Noiva"
            self.campo_nome.on_change = None
            
            # ✅ REMOVER VALIDAÇÃO VISUAL DE EVENTO PASSADO
            self.campo_data.border_color = ft.colors.BLUE_400
            self.campo_data.suffix_text = None
            self.campo_data.read_only = False
            
            # ✅ HABILITAR CAMPOS DO CONTRATO
            campos_habilitar = [
                self.campo_nome, self.campo_data, self.campo_endereco, 
                self.campo_local, self.campo_rg, self.campo_cpf, 
                self.campo_telefone, self.campo_cidade, self.campo_hora, 
                self.campo_formacao, self.campo_valor_contrato,
                self.seletor_contratado, self.checkbox_som, self.checkbox_lanche
            ]
            campos_desabilitar = [self.campo_valor_pago]
            
        else:  # modo recibo
            print("📄 Modo recibo - ocultando configurações...")
            
            # OCULTAR O CONTAINER
            if container_config:
                container_config.visible = False
            
            # ✅ CONFIGURAR CAMPO NOME PARA MODO RECIBO (COM LUPA E COM BUSCA)
            # Para a primeira vez, recriar o campo para forçar a exibição da lupa
            if not hasattr(self, '_campo_recriado') or not self._campo_recriado:
                self._recriar_campo_nome_com_lupa()
                self._campo_recriado = True
            else:
                # Para mudanças subsequentes, apenas atualizar
                self.campo_nome.prefix = ft.Icon(ft.icons.SEARCH, color=ft.colors.BLUE_400)
                self.campo_nome.label = "Nome da Noiva (Buscar)"
                self.campo_nome.on_change = self._pesquisar_noivas_tempo_real
            
            # ✅ HABILITAR APENAS CAMPOS DO RECIBO
            campos_habilitar = [self.campo_nome, self.campo_valor_pago]
            campos_desabilitar = [
                self.campo_endereco, self.campo_local, self.campo_rg,
                self.campo_cpf, self.campo_telefone, self.campo_cidade,
                self.campo_hora, self.campo_formacao, self.campo_valor_contrato,
                self.seletor_contratado, self.checkbox_som, self.checkbox_lanche
            ]
        
        # ✅ APLICAR CONFIGURAÇÕES AOS CAMPOS
        for campo in campos_habilitar:
            campo.disabled = False
            campo.bgcolor = ft.colors.BLUE_50
        
        for campo in campos_desabilitar:
            campo.disabled = True
            campo.bgcolor = ft.colors.GREY_100
        
        # ✅ HABILITAR BOTÃO GERAR
        self.botao_gerar.disabled = False
        self.botao_gerar.bgcolor = ft.colors.GREEN_700
        
        # ✅ ESCONDER SUGESTÕES AO MUDAR DE MODO
        self.container_sugestoes.visible = False
        
        # ✅ FOCO AUTOMÁTICO NO CAMPO DE BUSCA NO MODO RECIBO
        if modo == "recibo":
            self._focar_campo_busca()
        
        self.page.update()
        print("✅ Modo configurado e campos habilitados/desabilitados")
    
    def _validar_data_visualmente(self):
        """Validar visualmente se a data é passada (apenas modo recibo)"""
        try:
            if not self.campo_data.value:
                # Se não tem data, resetar aparência
                self.campo_data.border_color = ft.colors.BLUE_400
                self.campo_data.suffix_text = None
                self.campo_data.label = "Data"
                self.campo_valor_pago.disabled = False  # ✅ HABILITAR CAMPO
                self.campo_valor_pago.bgcolor = ft.colors.BLUE_50
                return False
                
            data_str = str(self.campo_data.value).strip()
            
            # Converter para objeto date
            if '/' in data_str:
                partes = data_str.split('/')
                if len(partes) == 3:
                    dia, mes, ano = partes
                    
                    dia = dia.strip()
                    mes = mes.strip()
                    ano = ano.strip()
                    
                    if len(ano) == 2:
                        ano = '20' + ano
                    
                    if dia.isdigit() and mes.isdigit() and ano.isdigit():
                        data_evento = datetime.date(int(ano), int(mes), int(dia))
                        hoje = datetime.date.today()
                        
                        if data_evento < hoje:
                            # ✅ EVENTO PASSADO - OCULTAR DATA E DESABILITAR VALOR PAGO
                            self.campo_data.border_color = ft.colors.ORANGE
                            self.campo_data.suffix_text = None
                            self.campo_data.value = "Finalizado"
                            self.campo_data.read_only = True
                            
                            # ✅ DESABILITAR CAMPO VALOR PAGO
                            self.campo_valor_pago.disabled = True
                            self.campo_valor_pago.bgcolor = ft.colors.GREY_100
                            self.campo_valor_pago.value = ""  # ✅ OPcional: limpar o valor
                            
                            print("🔍 Evento FINALIZADO - Data ocultada e Valor Pago desabilitado")
                            return True
                        else:
                            # Evento futuro - mostrar normalmente e habilitar campo
                            self.campo_data.value = data_str
                            self.campo_data.border_color = ft.colors.BLUE_400
                            self.campo_data.suffix_text = None
                            self.campo_data.read_only = True
                            
                            # ✅ HABILITAR CAMPO VALOR PAGO
                            self.campo_valor_pago.disabled = False
                            self.campo_valor_pago.bgcolor = ft.colors.BLUE_50
                            
                            return False
        except Exception as e:
            print(f"❌ Erro na validação visual da data: {e}")
            self.campo_data.border_color = ft.colors.RED
            self.campo_data.suffix_text = " (Erro)"
        
        return False
    
    def criar_conteudo_consulta_evento(self):
        """Criar conteúdo para o diálogo de consulta de evento"""
        # Criar campos somente leitura para exibição
        campo_nome_consulta = ft.TextField(
            label="Nome da Noiva", 
            width=300, 
            filled=True, 
            read_only=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        campo_data_consulta = ft.TextField(
            label="Data", 
            width=120, 
            filled=True, 
            read_only=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        campo_hora_consulta = ft.TextField(
            label="Hora", 
            width=100, 
            filled=True, 
            read_only=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        campo_endereco_consulta = ft.TextField(
            label="Endereço", 
            width=350, 
            filled=True, 
            read_only=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        campo_cidade_consulta = ft.TextField(
            label="Cidade", 
            width=150, 
            filled=True, 
            read_only=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        campo_local_consulta = ft.TextField(
            label="Local da Cerimônia", 
            width=300, 
            filled=True, 
            read_only=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        campo_formacao_consulta = ft.TextField(
            label="Formação Musical", 
            width=200, 
            filled=True, 
            read_only=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        campo_rg_consulta = ft.TextField(
            label="RG", 
            width=150, 
            filled=True, 
            read_only=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        campo_cpf_consulta = ft.TextField(
            label="CPF", 
            width=150, 
            filled=True, 
            read_only=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        campo_telefone_consulta = ft.TextField(
            label="Telefone", 
            width=150, 
            filled=True, 
            read_only=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        campo_valor_contrato_consulta = ft.TextField(
            label="Valor do Contrato R$", 
            width=180, 
            filled=True, 
            read_only=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        campo_valor_pago_consulta = ft.TextField(
            label="Valor Pago R$", 
            width=180, 
            filled=True, 
            read_only=True,
            border=ft.InputBorder.UNDERLINE,
            border_color=ft.colors.BLUE_400
        )
        
        # ✅ Container para exibir a equipe
        self.equipe_container = ft.Container(
            content=ft.Column([
                ft.Text("👥 EQUIPE DO EVENTO", size=14, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700),
                ft.Text("Nenhum membro na equipe", size=12, color=ft.colors.GREY_600),
            ]),
            padding=15,
            bgcolor=ft.colors.WHITE,
            border=ft.border.all(1, ft.colors.BLUE_100),
            border_radius=10,
            visible=False
        )
        
        # ✅ CONTAINER PARA EXIBIR O RESPONSÁVEL DO CONTRATO
        self.responsavel_container = ft.Container(
            content=ft.Column([
                ft.Text("📝 RESPONSÁVEL PELO CONTRATO", size=14, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700),
                ft.Text("Nenhum contrato gerado para este evento", size=12, color=ft.colors.GREY_600),
            ]),
            padding=15,
            bgcolor=ft.colors.WHITE,
            border=ft.border.all(1, ft.colors.BLUE_100),
            border_radius=10,
            visible=False
        )
        
        # Armazenar referências para preenchimento posterior
        self.campos_consulta = {
            'nome': campo_nome_consulta,
            'data': campo_data_consulta,
            'hora': campo_hora_consulta,
            'endereco': campo_endereco_consulta,
            'cidade': campo_cidade_consulta,
            'local': campo_local_consulta,
            'formacao': campo_formacao_consulta,
            'rg': campo_rg_consulta,
            'cpf': campo_cpf_consulta,
            'telefone': campo_telefone_consulta,
            'valor_contrato': campo_valor_contrato_consulta,
            'valor_pago': campo_valor_pago_consulta,
            'equipe_container': self.equipe_container
        }
        
        return ft.Column([
            # ✅ SELEÇÃO DE NOIVA
            ft.Container(
                content=ft.Column([
                    ft.Text("SELECIONE A NOIVA", size=14, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700),
                    self.dropdown_noivas
                ]),
                padding=15,
                bgcolor=ft.colors.WHITE,
                border=ft.border.all(1, ft.colors.BLUE_100),
                border_radius=10
            ),
            
            # ✅ FICHA DA NOIVA (PREECHIDA AUTOMATICAMENTE)
            ft.Container(
                content=ft.Column([
                    ft.Text("DADOS DO CASAMENTO", size=14, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700),
                    
                    # Linha 1: Nome, Data, Hora
                    ft.Row([
                        campo_nome_consulta,
                        campo_data_consulta,
                        campo_hora_consulta
                    ], spacing=10),
                    
                    # Linha 2: Endereço, Cidade
                    ft.Row([
                        campo_endereco_consulta,
                        campo_cidade_consulta
                    ], spacing=10),
                    
                    # Linha 3: Local, Formação
                    ft.Row([
                        campo_local_consulta,
                        campo_formacao_consulta
                    ], spacing=10),
                    
                    # Linha 4: RG, CPF, Telefone
                    ft.Row([
                        campo_rg_consulta,
                        campo_cpf_consulta,
                        campo_telefone_consulta
                    ], spacing=10),
                    
                    # Linha 5: Valores
                    ft.Row([
                        campo_valor_contrato_consulta,
                        campo_valor_pago_consulta
                    ], spacing=10),
                ]),
                padding=15,
                bgcolor=ft.colors.WHITE,
                border=ft.border.all(1, ft.colors.BLUE_100),
                border_radius=10
            ),
            
            # ✅ CONTAINER DE STATUS (NOVO - ESSENCIAL PARA OS BOTÕES)
            self.status_container,
            
            # ✅ EQUIPE DO EVENTO
            self.equipe_container,
            
            # ✅ RESPONSÁVEL PELO CONTRATO
            self.responsavel_container
        ], scroll=ft.ScrollMode.ADAPTIVE)
    
    def preencher_campos_consulta(self, dados):
        """Preencher campos de consulta com dados incluindo status"""
        try:
            print(f"🔧 UI Builder - Preenchendo campos para: {dados.get('nome', '')}")
            
            if not hasattr(self, 'campos_consulta'):
                print("❌ Campos de consulta não encontrados")
                return
            
            status = dados.get('status', 'ativo')
            id_casamento = dados.get('id')
            
            print(f"📊 Status: {status}, ID: {id_casamento}")
            
            # Preencher campos normais
            self.campos_consulta['nome'].value = dados.get('nome', '')
            self.campos_consulta['data'].value = dados.get('data', '')
            self.campos_consulta['local'].value = dados.get('local', '')
            self.campos_consulta['hora'].value = dados.get('hora', '')
            self.campos_consulta['formacao'].value = dados.get('formacao', '')
            self.campos_consulta['valor_contrato'].value = f"R$ {float(dados.get('valor', 0)):.2f}"
            self.campos_consulta['valor_pago'].value = f"R$ {float(dados.get('valor_pago', 0)):.2f}"
            self.campos_consulta['endereco'].value = dados.get('endereco', '')
            self.campos_consulta['rg'].value = dados.get('rg', '')
            self.campos_consulta['cpf'].value = dados.get('cpf', '')
            self.campos_consulta['telefone'].value = dados.get('telefone', '')
            self.campos_consulta['cidade'].value = dados.get('cidade', '')
            
            # ✅ ADICIONAR INDICADOR DE STATUS VISUAL
            if status != 'ativo':
                self.campos_consulta['nome'].border_color = ft.colors.RED if status == 'cancelado' else ft.colors.ORANGE
            else:
                self.campos_consulta['nome'].border_color = ft.colors.BLUE_400
            
            # ✅ MOSTRAR DATA ORIGINAL SE HOUVER
            data_original = dados.get('data_original')
            if data_original and status == 'alterado':
                self.campos_consulta['data'].suffix_text = f"(Anterior: {data_original})"
                self.campos_consulta['data'].border_color = ft.colors.ORANGE
            else:
                self.campos_consulta['data'].suffix_text = None
                self.campos_consulta['data'].border_color = ft.colors.BLUE_400
            
            # ✅ CONFIGURAR BOTÕES DE STATUS E ASSINATURA
            self._configurar_botoes_status(status, id_casamento)
            
            # ✅ GARANTIR QUE OS BOTÕES DE GERENCIAMENTO ESTEJAM VISÍVEIS
            self.botao_gerenciar_documentos.visible = True
            self.botao_equipe.visible = True
            self.botao_assinatura_digital.visible = True
            
            # ✅ ATRIBUIR DADOS AOS BOTÕES
            self.botao_gerenciar_documentos.data = dados
            self.botao_equipe.data = dados
            self.botao_assinatura_digital.data = dados
            
            # Carregar informações adicionais
            if id_casamento:
                self.carregar_equipe_consulta(id_casamento)
                self.carregar_responsavel_consulta(id_casamento)
                
            print(f"✅ UI Builder - Campos preenchidos! Botões ativados para ID: {id_casamento}")
            
            # ✅ FORÇAR ATUALIZAÇÃO DA PÁGINA
            self.page.update()
                
        except Exception as e:
            print(f"❌ Erro ao preencher campos de consulta: {e}")
            import traceback
            traceback.print_exc()
    def _configurar_botoes_status(self, status, id_casamento):
        """Configurar visibilidade dos botões baseado no status"""
        print(f"🔧 Configurando botões - Status: {status}, ID: {id_casamento}")
        
        if not id_casamento:
            # Se não tem ID, ocultar tudo
            if hasattr(self, 'status_container'):
                self.status_container.visible = False
                print("❌ Sem ID - Container de status oculto")
            return
            
        # ✅ GARANTIR QUE O CONTAINER EXISTA E ESTEJA VISÍVEL
        if hasattr(self, 'status_container'):
            self.status_container.visible = True
            
            # Configurar botões baseado no status
            if status == 'ativo':
                self.botao_cancelar_evento.visible = True
                self.botao_alterar_data.visible = True
                self.botao_reativar_evento.visible = False
                print("✅ Status ATIVO - Botões de cancelar/alterar visíveis")
            elif status == 'cancelado':
                self.botao_cancelar_evento.visible = False
                self.botao_alterar_data.visible = False
                self.botao_reativar_evento.visible = True
                print("✅ Status CANCELADO - Botão reativar visível")
            elif status == 'alterado':
                self.botao_cancelar_evento.visible = True
                self.botao_alterar_data.visible = True
                self.botao_reativar_evento.visible = False
                print("✅ Status ALTERADO - Botões de cancelar/alterar visíveis")
            
            # ✅ CORREÇÃO CRÍTICA: MOSTRAR BOTÃO DE ASSINATURA DIGITAL SEMPRE
            self.botao_assinatura_digital.visible = True
            print("✅ Botão de assinatura digital FORÇADO como visível")
            
            # ✅ ATUALIZAÇÃO VISUAL
            self.page.update()
            print("✅ Configuração de botões concluída e página atualizada")
    def carregar_equipe_consulta(self, id_casamento):
        """Carregar e exibir a equipe no modal de consulta"""
        try:
            if not id_casamento:
                self.equipe_container.visible = False
                return
                
            equipe = self.data_manager.carregar_equipe_casamento(id_casamento)
            
            if equipe.empty:
                self.equipe_container.content = ft.Column([
                    ft.Text("👥 EQUIPE DO EVENTO", size=14, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700),
                    ft.Text("Nenhum membro na equipe", size=12, color=ft.colors.GREY_600),
                ])
                self.equipe_container.visible = True
                return
            
            # Criar lista de membros
            membros_lista = ft.Column(spacing=5)
            
            for _, membro in equipe.iterrows():
                card_membro = ft.Card(
                    content=ft.Container(
                        content=ft.Column([
                            ft.Text(membro['nome'], size=13, weight=ft.FontWeight.BOLD),
                            ft.Row([
                                ft.Text(f"🎵 {membro.get('funcao', 'N/I')}", size=11),
                                ft.Text(f"📞 {membro.get('telefone', 'N/I')}", size=11),
                                ft.Text(f"💰 R$ {membro.get('cache', 0):.2f}", size=11),
                            ], wrap=True),
                            ft.Text(f"📝 {membro.get('observacoes', 'Sem observações')}", size=10, color=ft.colors.GREY),
                        ], spacing=3),
                        padding=10
                    ),
                    elevation=1,
                    margin=ft.margin.only(bottom=5)
                )
                membros_lista.controls.append(card_membro)
            
            self.equipe_container.content = ft.Column([
                ft.Text("👥 EQUIPE DO EVENTO", size=14, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700),
                ft.Text(f"Total: {len(equipe)} membros", size=12, color=ft.colors.GREY),
                ft.Divider(height=10),
                membros_lista
            ])
            self.equipe_container.visible = True
            
        except Exception as e:
            print(f"❌ Erro ao carregar equipe: {e}")
            self.equipe_container.visible = False
    
    def carregar_responsavel_consulta(self, id_casamento):
        """Carregar e exibir informações do responsável pelo contrato"""
        try:
            if not id_casamento:
                self.responsavel_container.visible = False
                return
                
            responsavel = self.data_manager.carregar_responsavel_contrato(id_casamento)
            
            if not responsavel:
                self.responsavel_container.content = ft.Column([
                    ft.Text("📝 RESPONSÁVEL PELO CONTRATO", size=14, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700),
                    ft.Text("Sem Informação", size=12, color=ft.colors.GREY_600),
                ])
                self.responsavel_container.visible = True
                return
            
            # Criar conteúdo para exibir as informações do responsável
            conteudo_responsavel = ft.Column([
                ft.Text("📝 RESPONSÁVEL PELO CONTRATO", size=14, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700),
                
                ft.Container(
                    content=ft.Column([
                        ft.Row([
                            ft.Icon(ft.icons.PERSON, color=ft.colors.BLUE_700),
                            ft.Text(responsavel['contratado_nome'], size=14, weight=ft.FontWeight.BOLD),
                        ]),
                        ft.Divider(height=10),
                        ft.Row([
                            ft.Column([
                                ft.Text("Tipo:", size=12, color=ft.colors.GREY_600),
                                ft.Text(responsavel['contratado_selecionado'].title(), size=12, weight=ft.FontWeight.BOLD),
                            ]),
                            ft.VerticalDivider(),
                            ft.Column([
                                ft.Text("Inclui Som:", size=12, color=ft.colors.GREY_600),
                                ft.Text("✅ Sim" if responsavel['incluir_som'] else "❌ Não", size=12),
                            ]),
                            ft.VerticalDivider(),
                            ft.Column([
                                ft.Text("Inclui Lanche:", size=12, color=ft.colors.GREY_600),
                                ft.Text("✅ Sim" if responsavel['incluir_lanche'] else "❌ Não", size=12),
                            ]),
                        ]),
                        ft.Container(height=5),
                        ft.Text(f"Contrato gerado em: {responsavel['criado_em']}", size=10, color=ft.colors.GREY_500),
                    ]),
                    padding=10,
                    bgcolor=ft.colors.BLUE_50,
                    border_radius=5
                )
            ])
            
            self.responsavel_container.content = conteudo_responsavel
            self.responsavel_container.visible = True
            
        except Exception as e:
            print(f"❌ Erro ao carregar responsável do contrato: {e}")
            self.responsavel_container.visible = False
    
    def preencher_formulario_geracao(self, dados):
        """Preencher formulário de geração com dados"""
        self.campo_nome.value = dados.get('nome', '')
        self.campo_data.value = dados.get('data', '')
        self.campo_local.value = dados.get('local', '')
        self.campo_hora.value = dados.get('hora', '')
        self.campo_formacao.value = dados.get('formacao', '')
        self.campo_valor_contrato.value = str(dados.get('valor', ''))
        self.campo_valor_pago.value = str(dados.get('valor_pago', ''))
        self.campo_endereco.value = dados.get('endereco', '')
        self.campo_rg.value = dados.get('rg', '')
        self.campo_cpf.value = dados.get('cpf', '')
        self.campo_telefone.value = dados.get('telefone', '')
        self.campo_cidade.value = dados.get('cidade', '')
        self.page.update()
    
    def obter_dados_formulario(self):
        """Obter dados do formulário de geração"""
        def parse_float(valor):
            try:
                return float(valor) if valor else 0
            except:
                return 0
        
        def validar_data(data_str):
            if not data_str or data_str == "Finalizado":  # ✅ TRATAR "FINALIZADO" COMO VAZIO
                return ""
            
            # ✅ CONVERTER PARA STRING SE FOR OUTRO TIPO
            if not isinstance(data_str, str):
                data_str = str(data_str)
                
            import re
            data_limpa = re.sub(r'[^\d]', '', data_str)
            if len(data_limpa) == 8:
                return f"{data_limpa[:2]}/{data_limpa[2:4]}/{data_limpa[4:]}"
            elif len(data_limpa) == 6:
                return f"{data_limpa[:2]}/{data_limpa[2:4]}/20{data_limpa[4:]}"
            return data_str
        
        # ✅ VALIDAR DATA ANTES DE RETORNAR
        data_campo = self.campo_data.value
        print(f"🔍 Campo data antes da validação: {data_campo}, Tipo: {type(data_campo)}")
        
        data_validada = validar_data(data_campo)
        print(f"🔍 Data validada: {data_validada}")
        
        # Processar checkboxes
        incluir_som = self.checkbox_som.value
        incluir_lanche = self.checkbox_lanche.value
        
        return {
            'nome': self.campo_nome.value or '',
            'data': data_validada,
            'local': self.campo_local.value or '',
            'hora': self.campo_hora.value or '',
            'formacao': self.campo_formacao.value or '',
            'valor': parse_float(self.campo_valor_contrato.value),
            'valor_pago': parse_float(self.campo_valor_pago.value),
            'endereco': self.campo_endereco.value or '',
            'rg': self.campo_rg.value or '',
            'cpf': self.campo_cpf.value or '',
            'telefone': self.campo_telefone.value or '',
            'cidade': self.campo_cidade.value or '',
            'contratado_selecionado': self.seletor_contratado.value or 'helvecio',
            'incluir_som': incluir_som,
            'incluir_lanche': incluir_lanche
        }
    
    def limpar_formulario_geracao(self):
        """Limpar formulário de geração completamente"""
        print("🧹 Limpando formulário de geração...")
        
        # ✅ LIMPAR TODOS OS CAMPOS
        campos_para_limpar = [
            self.campo_nome, self.campo_endereco, self.campo_local, 
            self.campo_rg, self.campo_cpf, self.campo_telefone, self.campo_cidade,
            self.campo_data, self.campo_hora, self.campo_formacao,
            self.campo_valor_contrato, self.campo_valor_pago
        ]
        
        for campo in campos_para_limpar:
            campo.value = ""
            campo.border_color = ft.colors.BLUE_400
            campo.suffix_text = None
        
        # ✅ RESETAR SELEÇÕES
        self.seletor_contratado.value = "helvecio"
        self.checkbox_som.value = False
        self.checkbox_lanche.value = False
        
        # ✅ DESABILITAR RADIO E CAMPOS
        self.radio_modo.value = None
        self.modo_atual = None
        
        # ✅ DESABILITAR TODOS OS CAMPOS NOVAMENTE
        self._desabilitar_todos_campos()
        
        # ✅ ESCONDER SUGESTÕES
        if hasattr(self, 'container_sugestoes'):
            self.container_sugestoes.visible = False
        
        self.page.update()
        print("✅ Formulário completamente limpo e campos desabilitados")

    def limpar_formulario_consulta(self):
        """Limpar formulário de consulta completamente"""
        print("🧹 Limpando formulário de consulta...")
        
        # Limpar campos de texto
        if hasattr(self, 'campos_consulta'):
            for campo in self.campos_consulta.values():
                if hasattr(campo, 'value'):
                    campo.value = ""
                if hasattr(campo, 'suffix_text'):
                    campo.suffix_text = None
                if hasattr(campo, 'border_color'):
                    campo.border_color = ft.colors.BLUE_400
        
        # Limpar dropdown
        if hasattr(self, 'dropdown_noivas'):
            self.dropdown_noivas.value = None
        
        # Ocultar botões de gerenciamento
        self.botao_gerenciar_documentos.visible = False
        self.botao_equipe.visible = False
        self.botao_assinatura_digital.visible = False
        
        # ✅ OCULTAR CONTAINER DE STATUS
        if hasattr(self, 'status_container'):
            self.status_container.visible = False
        
        # Ocultar equipe
        if hasattr(self, 'equipe_container'):
            self.equipe_container.visible = False
        
        # Ocultar responsável
        if hasattr(self, 'responsavel_container'):
            self.responsavel_container.visible = False
        
        print("✅ Formulário de consulta limpo")
    
    def _carregar_dados_iniciais(self):
        """Carregar dados iniciais para o dropdown de consulta"""
        # ✅ LIMPAR PRIMEIRO
        self.limpar_formulario_consulta()
        
        # Depois carregar as opções
        opcoes = self.data_manager.carregar_noivas_para_dropdown()
        self.dropdown_noivas.options = opcoes
        self.page.update()
    
    def mostrar_alerta(self, mensagem):
        """Mostrar alerta"""
        dlg = ft.AlertDialog(title=ft.Text(mensagem))
        dlg.open = True
        self.page.dialog = dlg
        self.page.update()
    
    def criar_controles_principais(self):
        """Retornar todos os controles"""
        return {
            # Botões superiores principais
            "botao_dashboard": self.botao_dashboard,
            "botao_calendario": self.botao_calendario,
            "botao_consultar_evento": self.botao_consultar_evento,

            # ✅ BOTÕES DE STATUS
            "botao_cancelar_evento": self.botao_cancelar_evento,
            "botao_alterar_data": self.botao_alterar_data,
            "botao_reativar_evento": self.botao_reativar_evento,
            
            # Botões secundários (consulta)
            "botao_gerenciar_documentos": self.botao_gerenciar_documentos,
            "botao_equipe": self.botao_equipe,
            "botao_assinatura_digital": self.botao_assinatura_digital,
            
            # Seleção (consulta)
            "dropdown_noivas": self.dropdown_noivas,
            
            # Modo (geração)
            "radio_modo": self.radio_modo,
            
            # Configurações do contrato (geração)
            "seletor_contratado": self.seletor_contratado,
            "checkbox_som": self.checkbox_som,
            "checkbox_lanche": self.checkbox_lanche,
            
            # Campos do formulário (geração)
            "campo_nome": self.campo_nome,
            "campo_data": self.campo_data,
            "campo_hora": self.campo_hora,
            "campo_endereco": self.campo_endereco,
            "campo_cidade": self.campo_cidade,
            "campo_local": self.campo_local,
            "campo_formacao": self.campo_formacao,
            "campo_rg": self.campo_rg,
            "campo_cpf": self.campo_cpf,
            "campo_telefone": self.campo_telefone,
            "campo_valor_contrato": self.campo_valor_contrato,
            "campo_valor_pago": self.campo_valor_pago,
            
            # Botão principal (geração)
            "botao_gerar": self.botao_gerar
        }
    
    def _validar_data_digitada(self, e):
        """Validar data quando o usuário digita manualmente (modo recibo)"""
        if self.modo_atual == "recibo":
            self._validar_data_visualmente()

    def _forcar_atualizacao_campo_nome(self):
        """Forçar atualização visual do campo nome para mostrar a lupa imediatamente"""
        try:
            # Salvar o valor atual
            valor_atual = self.campo_nome.value
            
            # Forçar uma atualização do controle
            self.campo_nome.value = ""
            self.page.update()
            
            # Restaurar o valor
            self.campo_nome.value = valor_atual
            self.page.update()
            
            print("✅ Campo nome atualizado com lupa visível")
            
        except Exception as e:
            print(f"❌ Erro ao forçar atualização do campo nome: {e}")

    def _desabilitar_todos_campos(self):
        """Desabilitar todos os campos do formulário inicialmente"""
        print("🔒 Desabilitando todos os campos...")
        
        campos_para_desabilitar = [
            self.campo_nome, self.campo_data, self.campo_hora, self.campo_endereco,
            self.campo_cidade, self.campo_local, self.campo_formacao, self.campo_rg,
            self.campo_cpf, self.campo_telefone, self.campo_valor_contrato, self.campo_valor_pago,
            self.seletor_contratado, self.checkbox_som, self.checkbox_lanche
        ]
        
        for campo in campos_para_desabilitar:
            campo.disabled = True
            campo.bgcolor = ft.colors.GREY_100
        
        # ✅ BOTÃO GERAR TAMBÉM DESABILITADO
        self.botao_gerar.disabled = True
        self.botao_gerar.bgcolor = ft.colors.GREY_400
        
        print("✅ Todos os campos desabilitados")

    def _desmarcar_modo(self):
        """Desmarcar modo e desabilitar todos os campos"""
        print("🔓 Desmarcando modo e desabilitando campos...")
        
        self.radio_modo.value = None
        self.modo_atual = None
        
        # ✅ DESABILITAR TODOS OS CAMPOS
        self._desabilitar_todos_campos()
        
        # ✅ LIMPAR CAMPOS
        self._limpar_campos_ao_mudar_modo()
        
        # ✅ OCULTAR CONFIGURAÇÕES DO CONTRATO
        container_config = None
        if len(self.page.controls) > 1:
            conteudo_principal = self.page.controls[1]
            if hasattr(conteudo_principal, 'controls') and len(conteudo_principal.controls) > 0:
                container_modo_trabalho = conteudo_principal.controls[0]
                if (hasattr(container_modo_trabalho, 'content') and 
                    hasattr(container_modo_trabalho.content, 'controls') and
                    len(container_modo_trabalho.content.controls) > 1):
                    
                    container_config = container_modo_trabalho.content.controls[1]
                    container_config.visible = False
        
        self.page.update()
        print("✅ Modo desmarcado e campos desabilitados")

    def _limpar_campos_ao_mudar_modo(self):
        """Limpar campos do formulário quando mudar de modo"""
        print("🧹 Limpando campos ao mudar de modo...")
        
        # Lista de todos os campos que devem ser limpos
        campos_para_limpar = [
            self.campo_nome,
            self.campo_data,
            self.campo_hora,
            self.campo_endereco,
            self.campo_cidade,
            self.campo_local,
            self.campo_formacao,
            self.campo_rg,
            self.campo_cpf,
            self.campo_telefone,
            self.campo_valor_contrato,
            self.campo_valor_pago
        ]
        
        # Limpar cada campo
        for campo in campos_para_limpar:
            campo.value = ""
            campo.border_color = ft.colors.BLUE_400
            campo.suffix_text = None
            campo.read_only = False  # Resetar para editável
        
        # Resetar checkboxes
        self.checkbox_som.value = False
        self.checkbox_lanche.value = False
        
        # Resetar seletor de contratado
        self.seletor_contratado.value = "helvecio"
        
        # Esconder sugestões
        self.container_sugestoes.visible = False
        
        print("✅ Campos limpos com sucesso")

    def _focar_campo_busca(self):
        """Focar no campo de busca"""
        try:
            self.campo_nome.focus()
            print("✅ Foco aplicado no campo de busca")
        except Exception as e:
            print(f"❌ Erro ao focar no campo de busca: {e}")
    
    def _recriar_campo_nome_com_lupa(self):
        """Recriar o campo nome com lupa para forçar atualização visual"""
        try:
            print("🔄 Recriando campo nome com lupa...")
            
            # Salvar o valor atual e configurações
            valor_atual = self.campo_nome.value
            label = self.campo_nome.label
            width = self.campo_nome.width
            filled = self.campo_nome.filled
            border = self.campo_nome.border
            border_color = self.campo_nome.border_color
            
            # Criar novo campo com lupa
            novo_campo = ft.TextField(
                label=label,
                value=valor_atual,
                width=width,
                filled=filled,
                border=border,
                border_color=border_color,
                prefix=ft.Icon(ft.icons.SEARCH, color=ft.colors.BLUE_400),
                on_change=self._pesquisar_noivas_tempo_real
            )
            
            # Substituir o campo antigo pelo novo
            self.campo_nome = novo_campo
            
            # Atualizar a interface
            self._atualizar_campo_nome_na_interface()
            
            print("✅ Campo nome recriado com lupa")
            
        except Exception as e:
            print(f"❌ Erro ao recriar campo nome: {e}")

    def _atualizar_campo_nome_na_interface(self):
        """Atualizar o campo nome na interface principal"""
        try:
            if len(self.page.controls) > 1:
                conteudo_principal = self.page.controls[1]  # Column principal
                if hasattr(conteudo_principal, 'controls') and len(conteudo_principal.controls) > 1:
                    container_ficha = conteudo_principal.controls[1]  # Container da ficha
                    if hasattr(container_ficha, 'content') and hasattr(container_ficha.content, 'controls'):
                        coluna_ficha = container_ficha.content
                        if len(coluna_ficha.controls) > 1:
                            linha_nome = coluna_ficha.controls[1]  # Linha do nome
                            if hasattr(linha_nome, 'controls') and len(linha_nome.controls) > 0:
                                coluna_nome = linha_nome.controls[0]  # Coluna do nome
                                if hasattr(coluna_nome, 'controls') and len(coluna_nome.controls) > 0:
                                    # Substituir o container antigo pelo novo
                                    container_antigo = coluna_nome.controls[0]
                                    novo_container = ft.Container(
                                        content=self.campo_nome,
                                        width=300
                                    )
                                    coluna_nome.controls[0] = novo_container
                                    
                                    print("✅ Interface atualizada com novo campo nome")
        except Exception as e:
            print(f"❌ Erro ao atualizar interface: {e}")