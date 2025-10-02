# app_manager.py
import flet as ft
import pandas as pd
import os
import subprocess
import sys
import datetime
from document_manager import DocumentManager
from data_manager import DataManager
from ui_builder import UIBuilder
from dashboard import Dashboard
from gerenciador_equipe import GerenciadorEquipe
from calendario_agrupado import CalendarioAgrupado

class AppManager:
    def __init__(self, page: ft.Page):
        self.page = page
        self.data_manager = DataManager()
        self.document_manager = DocumentManager()
        self.ui_builder = UIBuilder(page, self.data_manager)
        self.dashboard = Dashboard(page, self.data_manager)
        self.calendario = CalendarioAgrupado(page, self.data_manager)
        
        self.modo_atual = None
        self.noiva_selecionada = None
        self.id_selecionado = None
        self.dados_noiva_atual = None
        self.conteudo_consulta_atual = None

    def iniciar_aplicacao(self):
        self._configurar_pagina()
        self._criar_interface()
        
    def _configurar_pagina(self):
        self.page.title = "Sistema de Gestão de Casamentos"
        self.page.window.width = 900
        self.page.window.height = 850
        self.page.window.min_width = 800
        self.page.window.min_height = 700
        self.page.padding = 20
        self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.scroll = ft.ScrollMode.ADAPTIVE
        
        self.page.appbar = ft.AppBar(
            title=ft.Text("💍 SISTEMA DE GESTÃO DE CASAMENTOS", size=18, weight=ft.FontWeight.BOLD),
            center_title=True,
            bgcolor=ft.colors.BLUE_700,
        )
    
    def _criar_interface(self):
        controles = self.ui_builder.criar_controles_principais()
        
        self._configurar_eventos(controles)
        
        conteudo_inicial = self.ui_builder.criar_conteudo_inicial()
        
        container_botoes = ft.Container(
            content=ft.Row([
                controles["botao_dashboard"],
                controles["botao_calendario"],
                controles["botao_consultar_evento"]
            ], alignment=ft.MainAxisAlignment.SPACE_EVENLY),
            padding=10,
            bgcolor=ft.colors.GREY_100,
            border_radius=10
        )
        
        self.page.add(
            container_botoes,
            conteudo_inicial
        )
    
    def _configurar_eventos(self, controles):
        """Configurar eventos"""
        controles["botao_dashboard"].on_click = lambda e: self.dashboard.mostrar()
        controles["botao_calendario"].on_click = self._mostrar_calendario
        controles["botao_consultar_evento"].on_click = self._mostrar_consultar_evento
        controles["botao_gerenciar_documentos"].on_click = self._gerenciar_documentos
        controles["botao_equipe"].on_click = self._gerenciar_equipe
        controles["botao_assinatura_digital"].on_click = self._enviar_assinatura_digital
        
        # Eventos de status
        controles["botao_cancelar_evento"].on_click = self._cancelar_evento
        controles["botao_alterar_data"].on_click = self._alterar_data_evento
        controles["botao_reativar_evento"].on_click = self._reativar_evento
        
        # Modo de trabalho
        controles["radio_modo"].on_change = self._mudar_modo
        
        # Geração de documentos
        controles["botao_gerar"].on_click = self._gerar_documento
        controles["dropdown_noivas"].on_change = self._preencher_dados_consulta

    def _mudar_modo(self, e):
        """Mudar modo baseado na seleção do radio button"""
        modo = e.control.value
        
        if not modo:
            # Modo desmarcado - desabilitar tudo
            self.modo_atual = None
            return
            
        self.modo_atual = modo
        self.ui_builder.configurar_modo_formulario(modo)

    def _mostrar_calendario(self, e):
        """Mostrar calendário de eventos agrupados"""
        self.calendario.mostrar()
        
    def _mostrar_consultar_evento(self, e):
        """Mostrar interface de consulta de evento como diálogo"""
        self._criar_dialogo_consulta()

    def _criar_dialogo_consulta(self):
        """Criar diálogo para consulta de evento"""
        self.ui_builder._carregar_dados_iniciais()
        
        conteudo_consulta = self.ui_builder.criar_conteudo_consulta_evento()
        
        self.conteudo_consulta_atual = conteudo_consulta
        
        def fechar_e_limpar(e):
            """Fechar diálogo e limpar seleção"""
            self._limpar_selecao_consulta()
            if self.page.dialog:
                self.page.dialog.open = False
            self.page.update()
        
        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Row([
                ft.Text("Consultar Evento", size=18, weight=ft.FontWeight.BOLD, expand=True),
                ft.IconButton(icon=ft.icons.CLOSE, on_click=fechar_e_limpar)
            ]),
            content=ft.Container(
                content=conteudo_consulta,
                width=1000,
                height=1000,
                padding=10
            ),
            actions=[
                ft.TextButton("Fechar", on_click=fechar_e_limpar)
            ]
        )
        
        dialog.open = True
        self.page.dialog = dialog
        self.page.update()

    def _limpar_selecao_consulta(self):
        """Limpar seleção e campos da consulta"""
        print("🧹 Limpando seleção da consulta...")
        
        # Limpar variáveis
        self.id_selecionado = None
        self.noiva_selecionada = None
        self.dados_noiva_atual = None
        
        # Limpar campos da interface de consulta
        if hasattr(self.ui_builder, 'limpar_formulario_consulta'):
            self.ui_builder.limpar_formulario_consulta()
        
        print("✅ Seleção da consulta limpa")

    def _preencher_dados_consulta(self, e):
        """Preencher formulário de consulta quando selecionar uma noiva"""
        print("=== DEBUG: _preencher_dados_consulta chamada ===")
        
        if e.control.value:
            print(f"Valor selecionado: {e.control.value}")
            
            selected_value = e.control.value
            
            # Extrair nome corretamente removendo indicadores de status
            nome_noiva = selected_value
            
            # Remover emojis e indicadores de status
            if "❌" in nome_noiva:
                partes = nome_noiva.split('❌')
                if len(partes) > 1:
                    nome_noiva = partes[1].strip()
            elif "📅" in nome_noiva:
                partes = nome_noiva.split('📅')
                if len(partes) > 1:
                    nome_noiva = partes[1].strip()
            
            # Remover indicadores de status entre parênteses
            if "(CANCELADO)" in nome_noiva:
                nome_noiva = nome_noiva.replace("(CANCELADO)", "").strip()
            elif "(DATA ALTERADA)" in nome_noiva:
                nome_noiva = nome_noiva.replace("(DATA ALTERADA)", "").strip()
            
            # Extrair apenas o nome (remover data se ainda houver)
            if ' - ' in nome_noiva:
                partes = nome_noiva.split(' - ')
                if len(partes) >= 2:
                    nome_noiva = partes[1].strip()
            
            print(f"Buscando dados para: '{nome_noiva}'")
            
            # Obter o ID do dropdown
            if hasattr(e.control, 'options'):
                for opcao in e.control.options:
                    if opcao.key == selected_value and hasattr(opcao, 'data') and opcao.data:
                        self.id_selecionado = opcao.data
                        print(f"✅ ID obtido do dropdown: {self.id_selecionado}")
                        break
            
            dados = self.data_manager.buscar_dados_noiva(nome_noiva)
            
            if dados:
                print(f"✅ Dados encontrados: {dados['nome']})") # Corrigido aqui
                print(f"📊 Dados completos: {dados}")
                
                self.dados_noiva_atual = dados
                self.noiva_selecionada = nome_noiva
                
                # Garantir que temos o ID correto
                if not self.id_selecionado and 'id' in dados:
                    self.id_selecionado = dados['id']
                    print(f"✅ ID obtido dos dados: {self.id_selecionado}")
                
                self._preencher_campos_consulta(dados)
                
                # ✅ CORREÇÃO: MOSTRAR TODOS OS BOTÕES DE GERENCIAMENTO
                self.ui_builder.botao_gerenciar_documentos.visible = True
                self.ui_builder.botao_equipe.visible = True
                self.ui_builder.botao_assinatura_digital.visible = True  # ✅ ESTA LINHA PODE ESTAR FALTANDO
                
                self.ui_builder.botao_gerenciar_documentos.data = dados
                self.ui_builder.botao_equipe.data = dados
                self.ui_builder.botao_assinatura_digital.data = dados
                self.ui_builder.status_container.visible = True # Adicionar esta linha para mostrar o container
                
            else:
                self.ui_builder.status_container.visible = False # Ocultar o container se não houver dados
                print("❌ Nenhum dado encontrado!")
                self.ui_builder.botao_gerenciar_documentos.visible = False
                self.ui_builder.botao_equipe.visible = False
                self.ui_builder.botao_assinatura_digital.visible = False
        else:
            self.ui_builder.botao_gerenciar_documentos.visible = False
            self.ui_builder.botao_equipe.visible = False
            self.ui_builder.botao_assinatura_digital.visible = False
            self.ui_builder.status_container.visible = False # Adicionado para ocultar o container se não houver dados
        
        self.page.update()

    def _preencher_campos_consulta(self, dados):
        """Preencher os campos do formulário de consulta com os dados"""
        try:
            print(f"🔧 Preenchendo campos de consulta para: {dados.get('nome', '')}")
            
            if hasattr(self.ui_builder, 'preencher_campos_consulta'):
                self.ui_builder.preencher_campos_consulta(dados)
            else:
                self._preencher_campos_recursivamente(dados)
                
            print("✅ Campos preenchidos com sucesso!")
            
        except Exception as e:
            print(f"❌ Erro ao preencher campos de consulta: {e}")

    def _preencher_campos_recursivamente(self, dados):
        """Preencher campos recursivamente (método alternativo)"""
        if not hasattr(self, 'conteudo_consulta_atual') or not self.conteudo_consulta_atual:
            return
            
        text_fields = self._buscar_controles_por_tipo(self.conteudo_consulta_atual, ft.TextField)
        
        for field in text_fields:
            if hasattr(field, 'label') and field.label:
                if field.label == "Nome da Noiva":
                    field.value = dados.get('nome', '')
                elif field.label == "Data":
                    field.value = dados.get('data', '')
                elif field.label == "Hora":
                    field.value = dados.get('hora', '')
                elif field.label == "Endereço":
                    field.value = dados.get('endereco', '')
                elif field.label == "Cidade":
                    field.value = dados.get('cidade', '')
                elif field.label == "Local da Cerimônia":
                    field.value = dados.get('local', '')
                elif field.label == "Formação Musical":
                    field.value = dados.get('formacao', '')
                elif field.label == "RG":
                    field.value = dados.get('rg', '')
                elif field.label == "CPF":
                    field.value = dados.get('cpf', '')
                elif field.label == "Telefone":
                    field.value = dados.get('telefone', '')
                elif field.label == "Valor do Contrato R$":
                    field.value = f"R$ {float(dados.get('valor', 0)):.2f}"
                elif field.label == "Valor Pago R$":
                    field.value = f"R$ {float(dados.get('valor_pago', 0)):.2f}"

    def _buscar_controles_por_tipo(self, controle, tipo):
        """Buscar controles por tipo recursivamente"""
        controles = []
        
        if isinstance(controle, tipo):
            controles.append(controle)
        
        if hasattr(controle, 'controls'):
            for sub_controle in controle.controls:
                controles.extend(self._buscar_controles_por_tipo(sub_controle, tipo))
        
        if hasattr(controle, 'content') and controle.content:
            controles.extend(self._buscar_controles_por_tipo(controle.content, tipo))
        
        return controles

    def _gerenciar_documentos(self, e):
        """Abrir gerenciador de documentos"""
        print("=== DEBUG: _gerenciar_documentos chamada ===")
        
        dados_noiva = None
        
        if hasattr(e.control, 'data') and e.control.data:
            dados_noiva = e.control.data
            print("✅ Dados obtidos do botão")
        
        elif self.dados_noiva_atual:
            dados_noiva = self.dados_noiva_atual
            print("✅ Dados obtidos dos dados atuais")
        
        elif self.noiva_selecionada:
            dados_noiva = self.data_manager.buscar_dados_noiva(self.noiva_selecionada)
            print("✅ Dados obtidos por busca")
        
        if dados_noiva:
            print(f"✅ Mostrando documentos para: {dados_noiva['nome']}")
            self._mostrar_interface_documentos(dados_noiva)
        else:
            print("❌ Nenhum dado da noiva encontrado!")
            self.ui_builder.mostrar_alerta("❌ Nenhuma noiva selecionada ou dados não encontrados!")

    def _mostrar_interface_documentos(self, dados_noiva):
        """Mostrar interface de gerenciamento de documentos"""
        try:
            documentos = self.document_manager.listar_documentos_noiva(
                dados_noiva['nome'], dados_noiva.get('id', '')
            )
            
            conteudo = ft.Column([
                ft.Text(f"📁 Documentos - {dados_noiva['nome']}", size=18, weight=ft.FontWeight.BOLD),
                ft.Text(f"Total: {len(documentos)} documentos encontrados"),
                ft.Divider()
            ])
            
            if documentos:
                for doc in documentos:
                    if doc.get('formato') == 'pdf' or 'PDF' in doc['tipo']:
                        icone = ft.Icon(ft.icons.PICTURE_AS_PDF, color=ft.colors.RED)
                        cor_titulo = ft.colors.RED
                    else:
                        icone = ft.Icon(ft.icons.DESCRIPTION, color=ft.colors.BLUE)
                        cor_titulo = ft.colors.BLUE
                    
                    linha_documento = ft.ListTile(
                        leading=icone,
                        title=ft.Text(doc['tipo'], weight=ft.FontWeight.BOLD, color=cor_titulo),
                        subtitle=ft.Column([
                            ft.Text(doc['nome_arquivo'], size=12),
                            ft.Text(f"Modificado: {doc['modificacao'].strftime('%d/%m/%Y %H:%M')}", size=10, color=ft.colors.GREY)
                        ]),
                        trailing=ft.Row([
                            ft.IconButton(
                                icon=ft.icons.OPEN_IN_NEW,
                                icon_color=ft.colors.GREEN,
                                tooltip="Abrir documento",
                                on_click=lambda e, caminho=doc['caminho']: self._abrir_documento(caminho)
                            ),
                            ft.IconButton(
                                icon=ft.icons.FOLDER_OPEN,
                                icon_color=ft.colors.BLUE,
                                tooltip="Abrir local do arquivo",
                                on_click=lambda e, caminho=doc['caminho']: self._abrir_pasta_arquivo(caminho)
                            ),
                        ], tight=True)
                    )
                    conteudo.controls.append(linha_documento)
            else:
                conteudo.controls.append(
                    ft.Container(
                        content=ft.Column([
                            ft.Icon(ft.icons.DESCRIPTION, size=48, color=ft.colors.GREY_400),
                            ft.Text("Nenhum documento encontrado", size=16, color=ft.colors.GREY_600),
                            ft.Text("Gere contratos ou recibos para ver os documentos aqui", size=12, color=ft.colors.GREY_500)
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
                        padding=20,
                        alignment=ft.alignment.center
                    )
                )
            
            dialogo_documentos = ft.AlertDialog(
                modal=True,
                title=ft.Row([
                    ft.Text("Gerenciador de Documentos", size=18, weight=ft.FontWeight.BOLD, expand=True),
                    ft.IconButton(icon=ft.icons.CLOSE, on_click=lambda e: self._fechar_dialogo_secundario())
                ]),
                content=ft.Container(
                    content=conteudo,
                    width=700,
                    height=500,
                    padding=10
                ),
                actions=[
                    ft.TextButton("Fechar", on_click=lambda e: self._fechar_dialogo_secundario())
                ]
            )
            
            self.page.dialog = dialogo_documentos
            dialogo_documentos.open = True
            self.page.update()
            
        except Exception as e:
            print(f"❌ Erro ao mostrar interface de documentos: {e}")
            self.ui_builder.mostrar_alerta("❌ Erro ao carregar documentos!")

    def _abrir_documento(self, caminho):
        """Abrir documento com o programa padrão do sistema"""
        try:
            if sys.platform == "win32":
                os.startfile(caminho)
            elif sys.platform == "darwin":
                subprocess.run(['open', caminho], check=True)
            else:
                subprocess.run(['xdg-open', caminho], check=True)
        except Exception as e:
            print(f"❌ Erro ao abrir documento: {e}")
            self.ui_builder.mostrar_alerta("❌ Não foi possível abrir o documento!")

    def _abrir_pasta_arquivo(self, caminho):
        """Abrir a pasta onde o arquivo está localizado"""
        try:
            pasta = os.path.dirname(caminho)
            if sys.platform == "win32":
                os.startfile(pasta)
            elif sys.platform == "darwin":
                subprocess.run(['open', pasta], check=True)
            else:
                subprocess.run(['xdg-open', pasta], check=True)
        except Exception as e:
            print(f"❌ Erro ao abrir pasta: {e}")
            self.ui_builder.mostrar_alerta("❌ Não foi possível abrir a pasta do arquivo!")

    def _gerenciar_equipe(self, e):
        """Abrir gerenciador de equipe"""
        dados_noiva = e.control.data if hasattr(e.control, 'data') else self.dados_noiva_atual
        if dados_noiva:
            gerenciador = GerenciadorEquipe(self.page, self.data_manager, dados_noiva)
            gerenciador.mostrar_dialogo()
        else:
            self.ui_builder.mostrar_alerta("❌ Nenhuma noiva selecionada!")

    def _enviar_assinatura_digital(self, e):
        """Enviar contrato para assinatura digital"""
        if not self.dados_noiva_atual:
            self.ui_builder.mostrar_alerta("❌ Nenhum evento selecionado!")
            return

        def confirmar_envio(e):
            sucesso, mensagem = self.document_manager.enviar_para_assinatura(self.dados_noiva_atual)
            self._fechar_dialogo()
            if sucesso:
                self.ui_builder.mostrar_alerta(mensagem)
            else:
                self.ui_builder.mostrar_alerta("❌ Erro ao enviar para assinatura digital")
        
        # Diálogo de confirmação com informações do Sandbox
        dialogo_confirmacao = ft.AlertDialog(
            title=ft.Text("🖊️ Assinatura Digital (Sandbox)"),
            content=ft.Column([
                ft.Text(f"Enviar contrato de {self.dados_noiva_atual['nome']} para assinatura digital?"),
                ft.Container(
                    content=ft.Column([
                        ft.Text("🔧 MODO SANDBOX ATIVADO", size=12, weight=ft.FontWeight.BOLD, color=ft.colors.ORANGE),
                        ft.Text("• Ambiente de testes", size=10),
                        ft.Text("• Use emails de teste", size=10),
                        ft.Text("• Nenhum email real será enviado", size=10),
                    ]),
                    padding=10,
                    bgcolor=ft.colors.ORANGE_50,
                    border_radius=5
                )
            ]),
            actions=[
                ft.TextButton("Sim, Enviar para Teste", on_click=confirmar_envio),
                ft.TextButton("Cancelar", on_click=lambda e: self._fechar_dialogo())
            ]
        )
        
        self.page.dialog = dialogo_confirmacao
        dialogo_confirmacao.open = True
        self.page.update()

    def _gerar_documento(self, e):
        """Gerar documento baseado no modo atual"""
        if not self.modo_atual:
            self.ui_builder.mostrar_alerta("⚠️ Selecione um modo primeiro!")
            return
            
        dados_formulario = self.ui_builder.obter_dados_formulario()
        
        if self.modo_atual == "recibo":
            evento_passado = self.ui_builder._validar_data_visualmente()
            
            if not self._validar_evento_futuro(dados_formulario):
                self.ui_builder.mostrar_alerta("❌ TRANSAÇÃO NÃO PERMITIDA PARA EVENTOS FINALIZADOS")
                return
        
        sucesso = False
        if self.modo_atual == "contrato":
            sucesso = self.document_manager.gerar_contrato(dados_formulario)
            if sucesso:
                self.data_manager.salvar_dados(dados_formulario)
                self.ui_builder.mostrar_alerta("✅ CONTRATO GERADO COM SUCESSO!")
        else:
            sucesso = self.document_manager.gerar_recibo(dados_formulario)
            if sucesso:
                self.ui_builder.mostrar_alerta("✅ RECIBO GERADO COM SUCESSO!")
        
        if sucesso:
            self.ui_builder.limpar_formulario_geracao()

    def _validar_evento_futuro(self, dados):
        """Validar se o evento é futuro (para recibos)"""
        try:
            if not dados.get('data'):
                return True
            
            if not dados['data'] and self.ui_builder.campo_data.suffix_text == "Finalizado":
                return False
                
            data_evento = self._converter_data_string_para_date(dados['data'])
            hoje = datetime.date.today()
            
            return data_evento > hoje
            
        except Exception as e:
            print(f"❌ Erro ao validar data do evento: {e}")
            return True

    def _converter_data_string_para_date(self, data_str):
        """Converter string de data para objeto date"""
        try:
            if not data_str:
                return datetime.date.today()
            
            data_str = data_str.strip()
            
            formatos = ['%d/%m/%Y', '%d/%m/%y', '%d-%m-%Y', '%d-%m-%y']
            
            for formato in formatos:
                try:
                    return datetime.datetime.strptime(data_str, formato).date()
                except ValueError:
                    continue
            
            return datetime.datetime.strptime(data_str, '%d/%m/%Y').date()
            
        except Exception as e:
            print(f"❌ Erro ao converter data: {data_str} - {e}")
            return datetime.date.today()

    def _fechar_dialogo(self):
        """Fechar diálogo atual e limpar seleção"""
        if self.page.dialog:
            self.page.dialog.open = False
            
            # Limpar seleção e campos ao fechar
            self._limpar_selecao_consulta()
            
        self.page.update()

    # MÉTODOS PARA GERENCIAR STATUS
    def _cancelar_evento(self, e):
        """Cancelar evento selecionado"""
        print(f"🔍 _cancelar_evento chamado - ID: {self.id_selecionado}")
        
        if not self.id_selecionado:
            self.ui_builder.mostrar_alerta("❌ Nenhum evento selecionado!")
            return
        
        def confirmar_cancelamento(e):
            print(f"🔍 Confirmando cancelamento do ID: {self.id_selecionado}")
            sucesso = self.data_manager.cancelar_casamento(self.id_selecionado)
            if sucesso:
                self._fechar_dialogo()
                self.ui_builder.mostrar_alerta("✅ Evento cancelado com sucesso!")
                # Recarregar dados atualizados
                if self.noiva_selecionada:
                    dados_atualizados = self.data_manager.buscar_dados_noiva(self.noiva_selecionada)
                    if dados_atualizados:
                        self.ui_builder.preencher_campos_consulta(dados_atualizados)
            else:
                self.ui_builder.mostrar_alerta("❌ Erro ao cancelar evento!")
        
        dialogo_confirmacao = ft.AlertDialog(
            title=ft.Text("Confirmar Cancelamento"),
            content=ft.Text(f"Tem certeza que deseja cancelar o evento de {self.noiva_selecionada}?"),
            actions=[
                ft.TextButton("Sim, Cancelar", on_click=confirmar_cancelamento),
                ft.TextButton("Manter Ativo", on_click=lambda e: self._fechar_dialogo())
            ]
        )
        
        self.page.dialog = dialogo_confirmacao
        dialogo_confirmacao.open = True
        self.page.update()

    def _alterar_data_evento(self, e):
        """Alterar data do evento selecionado com validação e máscara"""
        print(f"🔍 _alterar_data_evento chamado - ID: {self.id_selecionado}")
        
        if not self.id_selecionado:
            self.ui_builder.mostrar_alerta("❌ Nenhum evento selecionado!")
            return
        
        # Verificar se o ID existe no banco
        def verificar_id_existe():
            try:
                dados_verificados = self.data_manager.buscar_dados_por_id(self.id_selecionado)
                if dados_verificados:
                    print(f"✅ ID {self.id_selecionado} verificado no banco: {dados_verificados['nome']})") # Corrigido aqui
                    return True
                else:
                    print(f"❌ ID {self.id_selecionado} não encontrado no banco!")
                    # Tentar buscar pelo nome como fallback
                    if self.noiva_selecionada:
                        print(f"🔍 Tentando buscar pelo nome: {self.noiva_selecionada}")
                        dados_por_nome = self.data_manager.buscar_dados_noiva(self.noiva_selecionada)
                        if dados_por_nome and 'id' in dados_por_nome:
                            novo_id = dados_por_nome['id']
                            print(f"✅ Encontrado pelo nome! Novo ID: {novo_id}")
                            self.id_selecionado = novo_id
                            self.dados_noiva_atual = dados_por_nome
                            return True
                return False
            except Exception as ex:
                print(f"❌ Erro ao verificar ID: {ex}")
                return False
        
        if not verificar_id_existe():
            self.ui_builder.mostrar_alerta(f"❌ Evento não encontrado no banco de dados! (ID: {self.id_selecionado})")
            return
        
        # Campo de data com máscara e validação
        campo_nova_data = ft.TextField(
            label="Nova Data",
            value=self.dados_noiva_atual.get('data', ''),
            width=200,
            hint_text="dd/mm/aaaa",
            on_change=lambda e: self._aplicar_mascara_data(e),
            max_length=10,
        )
        
        # Container para mensagem de erro
        mensagem_erro = ft.Container(
            content=ft.Text("", color=ft.colors.RED, size=12),
            padding=ft.padding.only(top=5),
            visible=False
        )
        
        def validar_data_formatada(data_str):
            """Validar se a data está no formato correto e é válida"""
            try:
                if not data_str or len(data_str.strip()) < 10:
                    return False, "Data incompleta. Use dd/mm/aaaa"
                
                # Verificar formato dd/mm/aaaa
                if len(data_str) != 10 or data_str.count('/') != 2:
                    return False, "Formato inválido. Use dd/mm/aaaa"
                
                partes = data_str.split('/')
                dia, mes, ano = partes
                
                # Verificar se são números
                if not (dia.isdigit() and mes.isdigit() and ano.isdigit()):
                    return False, "Use apenas números e barras"
                
                dia_int, mes_int, ano_int = int(dia), int(mes), int(ano)
                
                # Validar ranges
                if ano_int < 2000 or ano_int > 2100:
                    return False, "Ano deve estar entre 2000 e 2100"
                
                if mes_int < 1 or mes_int > 12:
                    return False, "Mês deve estar entre 01 e 12"
                
                if dia_int < 1 or dia_int > 31:
                    return False, "Dia deve estar entre 01 e 31"
                
                # Validar dias do mês
                from datetime import date
                try:
                    data_inserida = date(ano_int, mes_int, dia_int)
                    return True, "✅ Data válida"
                except ValueError:
                    return False, "Data inválida para este mês/ano"
                
            except Exception as e:
                return False, f"Erro na validação: {str(e)}"
        
        def atualizar_estado_campo():
            """Atualizar aparência do campo baseado na validação"""
            data_str = campo_nova_data.value
            valido, mensagem = validar_data_formatada(data_str)
            
            if not data_str or len(data_str) == 0:
                campo_nova_data.border_color = ft.colors.BLUE_400
                campo_nova_data.suffix_text = None
                mensagem_erro.visible = False
            elif valido:
                campo_nova_data.border_color = ft.colors.GREEN
                campo_nova_data.suffix_text = "✓"
                mensagem_erro.content.value = "✅ Data válida"
                mensagem_erro.content.color = ft.colors.GREEN
                mensagem_erro.visible = True
            else:
                campo_nova_data.border_color = ft.colors.RED
                campo_nova_data.suffix_text = "!"
                mensagem_erro.content.value = mensagem
                mensagem_erro.content.color = ft.colors.RED
                mensagem_erro.visible = True
            
            self.page.update()
        
        def confirmar_alteracao(e):
            nova_data = campo_nova_data.value.strip()
            
            # Validar antes de confirmar
            valido, mensagem = validar_data_formatada(nova_data)
            
            if not nova_data:
                self.ui_builder.mostrar_alerta("❌ Informe a nova data!")
                campo_nova_data.focus()
                return
            
            if not valido:
                self.ui_builder.mostrar_alerta(f"❌ Data inválida!\n{mensagem}")
                campo_nova_data.focus()
                return
            
            # Confirmar com o usuário
            def executar_alteracao(e):
                print(f"🔧 Tentando alterar data para: {nova_data}, ID: {self.id_selecionado}")
                
                sucesso = self.data_manager.alterar_data_casamento(self.id_selecionado, nova_data)
                
                if sucesso:
                    print("✅ Data alterada com sucesso no banco de dados")
                    self._fechar_dialogo_secundario()
                    self.ui_builder.mostrar_alerta("✅ Data alterada com sucesso!")
                    
                    # Abrir automaticamente a interface de contrato
                    self._abrir_contrato_apos_alteracao(nova_data)
                    
                else:
                    print("❌ Falha ao alterar data no banco de dados")
                    self.ui_builder.mostrar_alerta("❌ Erro ao alterar data!")
            
            # Diálogo de confirmação
            dialogo_confirmacao = ft.AlertDialog(
                title=ft.Text("Confirmar Alteração de Data"),
                content=ft.Column([
                    ft.Text(f"Evento: {self.noiva_selecionada}"),
                    ft.Text(f"Data atual: {self.dados_noiva_atual.get('data', '')})"), # Corrigido aqui
                    ft.Text(f"Nova data: {nova_data}"),
                    ft.Container(height=10),
                    ft.Text("Deseja realmente alterar a data?", weight=ft.FontWeight.BOLD),
                    ft.Container(height=10),
                    ft.Text("📝 Após a alteração, será aberta a tela de contrato para gerar o novo documento.", 
                           size=12, color=ft.colors.BLUE, weight=ft.FontWeight.BOLD)
                ]),
                actions=[
                    ft.TextButton("✅ Sim, Alterar e Gerar Contrato", on_click=executar_alteracao),
                    ft.TextButton("❌ Cancelar", on_click=lambda e: self._fechar_dialogo_secundario())
                ]
            )
            
            self.page.dialog = dialogo_confirmacao
            dialogo_confirmacao.open = True
            self.page.update()
        
        # Configurar evento de mudança
        campo_nova_data.on_change = lambda e: atualizar_estado_campo()
        
        # Aplicar validação inicial
        atualizar_estado_campo()
        
        dialogo_alteracao = ft.AlertDialog(
            title=ft.Text("Alterar Data do Evento"),
            content=ft.Column([
                ft.Text(f"Evento: {self.noiva_selecionada}"),
                ft.Text(f"Data atual: {self.dados_noiva_atual.get('data', '')})"), # Corrigido aqui
                ft.Container(height=10),
                campo_nova_data,
                mensagem_erro,
                ft.Container(height=10),
                ft.Text("💡 Dica: Digite no formato dd/mm/aaaa", size=12, color=ft.colors.BLUE_GREY),
                ft.Text("Exemplo: 25/12/2024", size=12, color=ft.colors.GREY)
            ]),
            actions=[
                ft.ElevatedButton("✅ Confirmar Alteração", on_click=confirmar_alteracao),
                ft.TextButton("❌ Cancelar", on_click=lambda e: self._fechar_dialogo_secundario())
            ]
        )
        
        self.dialogo_alteracao = dialogo_alteracao
        self.page.dialog = dialogo_alteracao
        dialogo_alteracao.open = True
        self.page.update()

    def _aplicar_mascara_data(self, e):
        """Aplicar máscara de data em tempo real (dd/mm/aaaa)"""
        campo = e.control
        valor = campo.value
        
        # Remover tudo que não é número, mas manter barras existentes
        caracteres_permitidos = []
        for char in valor:
            if char.isdigit() or char == '/':
                caracteres_permitidos.append(char)
        
        valor_limpo = ''.join(caracteres_permitidos)
        
        # Remover barras extras
        partes = valor_limpo.split('/')
        numeros = ''.join(partes)
        
        # Aplicar máscara
        if len(numeros) <= 2:
            valor_formatado = numeros
        elif len(numeros) <= 4:
            valor_formatado = f"{numeros[:2]}/{numeros[2:]}"
        else:
            valor_formatado = f"{numeros[:2]}/{numeros[2:4]}/{numeros[4:8]}"
        
        # Atualizar valor apenas se mudou
        if valor != valor_formatado:
            campo.value = valor_formatado
            self.page.update()

    def _abrir_contrato_apos_alteracao(self, nova_data):
        """Abrir interface de contrato automaticamente após alterar data"""
        try:
            print(f"📝 Abrindo contrato após alteração de data: {nova_data}")
            
            # Fechar diálogo de consulta se estiver aberto
            if self.page.dialog:
                self.page.dialog.open = False
                self.page.update()
            
            # Mudar para o modo contrato
            self.radio_modo.value = "contrato"
            self.ui_builder.configurar_modo_formulario("contrato")
            
            # Preencher dados no formulário principal
            self.campo_nome.value = self.dados_noiva_atual.get('nome', '')
            self.campo_data.value = nova_data
            self.campo_hora.value = self.dados_noiva_atual.get('hora', '')
            self.campo_endereco.value = self.dados_noiva_atual.get('endereco', '')
            self.campo_cidade.value = self.dados_noiva_atual.get('cidade', '')
            self.campo_local.value = self.dados_noiva_atual.get('local', '')
            self.campo_formacao.value = self.dados_noiva_atual.get('formacao', '')
            self.campo_rg.value = self.dados_noiva_atual.get('rg', '')
            self.campo_cpf.value = self.dados_noiva_atual.get('cpf', '')
            self.campo_telefone.value = self.dados_noiva_atual.get('telefone', '')
            self.campo_valor_contrato.value = str(self.dados_noiva_atual.get('valor', ''))
            self.campo_valor_pago.value = str(self.dados_noiva_atual.get('valor_pago', ''))
            
            self.page.update()
            
            self.ui_builder.mostrar_alerta("📝 Preencha os detalhes e gere o novo contrato.")
            
        except Exception as e:
            print(f"❌ Erro ao abrir contrato após alteração: {e}")

    def _fechar_dialogo_secundario(self):
        """Fechar diálogo secundário (como o de alteração de data)"""
        if hasattr(self, 'dialogo_alteracao') and self.dialogo_alteracao:
            self.dialogo_alteracao.open = False
            self.page.update()

    def _reativar_evento(self, e):
        """Reativar evento cancelado"""
        if not self.id_selecionado:
            self.ui_builder.mostrar_alerta("❌ Nenhum evento selecionado!")
            return
        
        def confirmar_reativacao(e):
            sucesso = self.data_manager.reativar_casamento(self.id_selecionado)
            if sucesso:
                self._fechar_dialogo()
                self.ui_builder.mostrar_alerta("✅ Evento reativado com sucesso!")
                # Recarregar dados
                if self.noiva_selecionada:
                    dados_atualizados = self.data_manager.buscar_dados_noiva(self.noiva_selecionada)
                    if dados_atualizados:
                        self.ui_builder.preencher_campos_consulta(dados_atualizados)
            else:
                self.ui_builder.mostrar_alerta("❌ Erro ao reativar evento!")
        
        dialogo_confirmacao = ft.AlertDialog(
            title=ft.Text("Confirmar Reativação"),
            content=ft.Text(f"Tem certeza que deseja reativar o evento de {self.noiva_selecionada}?"),
            actions=[
                ft.TextButton("Sim, Reativar", on_click=confirmar_reativacao),
                ft.TextButton("Cancelar", on_click=lambda e: self._fechar_dialogo())
            ]
        )
        
        self.page.dialog = dialogo_confirmacao
        dialogo_confirmacao.open = True
        self.page.update()
