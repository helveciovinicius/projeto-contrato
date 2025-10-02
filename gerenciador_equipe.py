
import flet as ft
import pandas as pd
from utils.formatadores import format_phone_input

class GerenciadorEquipe:
    def __init__(self, page, data_manager, dados_noiva):
        self.page = page
        self.data_manager = data_manager
        self.dados_noiva = dados_noiva
        self.dialog_aberto = None
        self.controles_formulario = {}  # Para armazenar referências aos controles
        
    def mostrar(self):
        self._carregar_dados()
        self._criar_dialog()
        
    def _carregar_dados(self):
        self.equipe = self.data_manager.carregar_equipe_casamento(self.dados_noiva['id'])
        self.membros_salvos = self.data_manager.carregar_membros_salvos()
        
    def _criar_dialog(self):
        titulo = ft.Text(f"👥 Gerenciar Equipe - {self.dados_noiva['nome']}", size=20, weight=ft.FontWeight.BOLD)
        
        # Botões principais
        botoes_principais = ft.Row([
            ft.ElevatedButton(
                "➕ Adicionar Membro", 
                on_click=lambda e: self._abrir_form_membro(),
                bgcolor=ft.colors.GREEN,
                color=ft.colors.WHITE
            ),
            ft.ElevatedButton(
                "💾 Gerenciar Membros Salvos", 
                on_click=lambda e: self._abrir_gerenciador_salvos(),
                bgcolor=ft.colors.PURPLE,
                color=ft.colors.WHITE
            ),
        ], alignment=ft.MainAxisAlignment.CENTER)
        
        # Lista de membros da equipe
        self.lista_membros = self._criar_lista_membros()
        
        conteudo = ft.Column([
            titulo,
            ft.Text(f"📅 {self.dados_noiva['data']} 🕒 {self.dados_noiva.get('hora', '')}", size=14),
            ft.Text(f"📍 {self.dados_noiva.get('local', 'Local não informado')}", size=12),
            botoes_principais,
            ft.Divider(),
            ft.Text("Membros da Equipe:", size=16, weight=ft.FontWeight.BOLD),
            self.lista_membros
        ], scroll=ft.ScrollMode.ADAPTIVE, height=500)
        
        self.dialog_aberto = ft.AlertDialog(
            title=ft.Row([
                ft.Text("Gerenciar Equipe", expand=True),
                ft.IconButton(icon=ft.icons.CLOSE, on_click=lambda e: self._fechar_dialog())
            ]),
            content=ft.Container(content=conteudo, width=800, height=600),
            actions=[
                ft.TextButton("Fechar", on_click=lambda e: self._fechar_dialog())
            ]
        )
        
        self.page.dialog = self.dialog_aberto
        self.dialog_aberto.open = True
        self.page.update()
        
    def _criar_lista_membros(self):
        if self.equipe.empty:
            return ft.Container(
                content=ft.Column([
                    ft.Icon(ft.icons.PEOPLE_OUTLINE, size=48, color=ft.colors.GREY_400),
                    ft.Text("Nenhum membro na equipe", size=16, color=ft.colors.GREY_600),
                    ft.Text("Clique em 'Adicionar Membro' para começar", size=12, color=ft.colors.GREY_500)
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                padding=40,
                alignment=ft.alignment.center
            )
        
        lista = ft.ListView(expand=True, spacing=10)
        for _, membro in self.equipe.iterrows():
            card = self._criar_card_membro(membro)
            lista.controls.append(card)
            
        return lista
    
    def _criar_card_membro(self, membro):
        return ft.Card(
            content=ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Text(membro['nome'], size=16, weight=ft.FontWeight.BOLD, expand=True),
                        ft.Row([
                            ft.IconButton(
                                icon=ft.icons.EDIT,
                                icon_size=20,
                                on_click=lambda e, m=membro: self._editar_membro(m)
                            ),
                            ft.IconButton(
                                icon=ft.icons.DELETE,
                                icon_size=20,
                                icon_color=ft.colors.RED,
                                on_click=lambda e, m=membro: self._confirmar_exclusao(m)
                            )
                        ])
                    ]),
                    ft.Text(f"🎵 {membro.get('funcao', 'Função não definida')}"),
                    ft.Text(f"📞 {membro.get('telefone', 'Telefone não informado')}"),
                    ft.Text(f"💵 R$ {membro.get('cache', 0):.2f}"),
                    ft.Text(f"📝 {membro.get('observacoes', 'Nenhuma observação')}"),
                ], spacing=5),
                padding=15
            ),
            elevation=3
        )
    
    def _abrir_form_membro(self, e=None, membro=None):
        """Abrir formulário para adicionar/editar membro"""
        titulo = "Editar Membro" if membro else "Adicionar Membro"
        
        # Limpar controles anteriores
        self.controles_formulario = {}
        
        # Campos do formulário
        campo_nome = ft.TextField(
            label="Nome do Membro", 
            value=membro['nome'] if membro else "", 
            width=350,
            autofocus=True
        )
        self.controles_formulario['nome'] = campo_nome
        
        campo_funcao = ft.Dropdown(
            label="Função",
            options=[
                ft.dropdown.Option("Cantora"),
                ft.dropdown.Option("Cantor"),
                ft.dropdown.Option("Tecladista"),
                ft.dropdown.Option("Violinista"),
                ft.dropdown.Option("Saxofonista"),
                ft.dropdown.Option("Outro")
            ],
            width=250,
            value=membro['funcao'] if membro else None
        )
        self.controles_formulario['funcao'] = campo_funcao
        
        campo_telefone = ft.TextField(
            label="Telefone", 
            value=membro['telefone'] if membro else "", 
            width=250,
            on_change=format_phone_input
        )
        self.controles_formulario['telefone'] = campo_telefone
        
        campo_cache = ft.TextField(
            label="Cache (R$)", 
            value=str(membro['cache']) if membro and membro['cache'] else "0",
            width=200
        )
        self.controles_formulario['cache'] = campo_cache
        
        campo_observacoes = ft.TextField(
            label="Observações", 
            value=membro['observacoes'] if membro else "",
            multiline=True,
            min_lines=2,
            max_lines=4,
            width=350
        )
        self.controles_formulario['observacoes'] = campo_observacoes
        
        # Seção de importação de membros salvos (apenas para adição, não para edição)
        secao_importacao = None
        if not membro and not self.membros_salvos.empty:
            opcoes_membros = [ft.dropdown.Option("Selecione um membro salvo...")]
            for _, membro_salvo in self.membros_salvos.iterrows():
                opcoes_membros.append(ft.dropdown.Option(
                    key=str(membro_salvo['id']),
                    text=f"{membro_salvo['nome']} - {membro_salvo['funcao']}"
                ))
            
            dropdown_membros = ft.Dropdown(
                label="Importar membro salvo",
                options=opcoes_membros,
                width=350,
                on_change=lambda e: self._importar_membro_formulario(e)
            )
            self.controles_formulario['importar'] = dropdown_membros
            
            secao_importacao = ft.Column([
                ft.Divider(),
                ft.Text("📥 Importar de membros salvos", size=14, weight=ft.FontWeight.BOLD),
                ft.Text("Selecione um membro para preencher automaticamente:", size=12),
                dropdown_membros
            ])
        
        def salvar_membro(e):
            if not campo_nome.value:
                self._mostrar_mensagem("❌ Nome do membro é obrigatório!")
                campo_nome.focus()
                return
                
            dados = {
                'nome': campo_nome.value,
                'funcao': campo_funcao.value,
                'telefone': campo_telefone.value,
                'cache': float(campo_cache.value or 0),
                'observacoes': campo_observacoes.value
            }
            
            if membro:
                dados['id'] = membro['id']
            
            sucesso = self.data_manager.salvar_membro_equipe(self.dados_noiva['id'], dados)
            if sucesso:
                self._fechar_dialog_atual()
                self._carregar_dados()
                self._criar_dialog()
                self._mostrar_mensagem_sucesso(f"✅ {dados['nome']} foi adicionado à equipe!")
            else:
                self._mostrar_mensagem("❌ Erro ao salvar membro!")
        
        # Construir conteúdo do formulário
        conteudo_controls = [
            ft.Text(titulo, size=18, weight=ft.FontWeight.BOLD),
            ft.Container(height=10),
            campo_nome,
            ft.Row([
                campo_funcao,
                campo_telefone,
                campo_cache
            ]),
            campo_observacoes,
        ]
        
        # Adicionar seção de importação se disponível
        if secao_importacao:
            conteudo_controls.append(secao_importacao)
        
        # Adicionar botões
        conteudo_controls.extend([
            ft.Container(height=20),
            ft.Row([
                ft.ElevatedButton("💾 Salvar", on_click=salvar_membro),
                ft.TextButton("❌ Cancelar", on_click=self._fechar_dialog_atual)
            ])
        ])
        
        conteudo = ft.Column(conteudo_controls, scroll=ft.ScrollMode.ADAPTIVE)
        
        self._abrir_dialog_secundario(conteudo, width=800, height=500)
    
    def _importar_membro_formulario(self, e):
        """Importar dados de membro salvo para o formulário"""
        if e.control.value and e.control.value != "Selecione um membro salvo...":
            try:
                membro_id = int(e.control.value)
                membro_salvo = self.membros_salvos[self.membros_salvos['id'] == membro_id].iloc[0]
                
                # Preencher os campos usando os controles armazenados
                if 'nome' in self.controles_formulario:
                    self.controles_formulario['nome'].value = membro_salvo['nome']
                
                if 'funcao' in self.controles_formulario:
                    self.controles_formulario['funcao'].value = membro_salvo['funcao']
                
                if 'telefone' in self.controles_formulario:
                    self.controles_formulario['telefone'].value = membro_salvo['telefone']
                
                if 'cache' in self.controles_formulario:
                    self.controles_formulario['cache'].value = str(membro_salvo['cache_padrao'])
                
                if 'observacoes' in self.controles_formulario:
                    obs_existente = self.controles_formulario['observacoes'].value or ""
                    if "Importado de membros salvos" not in obs_existente:
                        nova_obs = f"{obs_existente}\nImportado de membros salvos".strip()
                        self.controles_formulario['observacoes'].value = nova_obs
                
                # Resetar o dropdown de importação
                if 'importar' in self.controles_formulario:
                    self.controles_formulario['importar'].value = "Selecione um membro salvo..."
                
                self.page.update()
                self._mostrar_mensagem(f"✅ Dados de {membro_salvo['nome']} importados com sucesso!")
                
            except Exception as ex:
                print(f"Erro ao importar membro: {ex}")
                self._mostrar_mensagem("❌ Erro ao importar dados do membro!")
    
    def _abrir_gerenciador_salvos(self, e=None):
        """Abrir gerenciador de membros salvos"""
        gerenciador = GerenciadorMembrosSalvos(self.page, self.data_manager)
        gerenciador.mostrar()
    
    def _editar_membro(self, membro):
        self._abrir_form_membro(None, membro)
    
    def _confirmar_exclusao(self, membro):
        def confirmar(e):
            sucesso = self.data_manager.remover_membro_equipe(membro['id'], self.dados_noiva['id'])
            if sucesso:
                self._fechar_dialog_atual()
                self._carregar_dados()
                self._criar_dialog()
                self._mostrar_mensagem_sucesso(f"✅ {membro['nome']} foi removido da equipe!")
            else:
                self._mostrar_mensagem("❌ Erro ao remover membro!")
        
        conteudo = ft.Column([
            ft.Text("Confirmar Exclusão", size=18, weight=ft.FontWeight.BOLD),
            ft.Text(f"Tem certeza que deseja remover {membro['nome']} da equipe?"),
            ft.Row([
                ft.ElevatedButton("Sim, Remover", on_click=confirmar, color=ft.colors.RED),
                ft.TextButton("Cancelar", on_click=self._fechar_dialog_atual)
            ])
        ])
        
        self._abrir_dialog_secundario(conteudo)
    
    def _abrir_dialog_secundario(self, conteudo, width=500, height=400):
        """Abrir diálogo secundário"""
        dialog = ft.AlertDialog(
            content=ft.Container(
                content=conteudo,
                width=width,
                height=height,
                padding=20
            )
        )
        self.page.dialog = dialog
        dialog.open = True
        self.page.update()
        self.dialog_secundario = dialog
    
    def _fechar_dialog_atual(self, e=None):
        """Fechar diálogo atual (secundário)"""
        if hasattr(self, 'dialog_secundario'):
            self.dialog_secundario.open = False
        self.page.update()
    
    def _fechar_dialog(self, e=None):
        """Fechar diálogo principal"""
        if self.dialog_aberto:
            self.dialog_aberto.open = False
        self.page.update()
    
    def _mostrar_mensagem(self, mensagem):
        """Mostrar mensagem de snackbar"""
        self.page.show_snack_bar(ft.SnackBar(
            content=ft.Text(mensagem),
            bgcolor=ft.colors.RED_400
        ))
    
    def _mostrar_mensagem_sucesso(self, mensagem):
        """Mostrar mensagem de sucesso com feedback visual melhorado"""
        self.page.show_snack_bar(ft.SnackBar(
            content=ft.Row([
                ft.Icon(ft.icons.CHECK_CIRCLE, color=ft.colors.WHITE),
                ft.Text(mensagem, color=ft.colors.WHITE),
            ]),
            bgcolor=ft.colors.GREEN_400,
            duration=3000
        ))

class GerenciadorMembrosSalvos:
    def __init__(self, page, data_manager):
        self.page = page
        self.data_manager = data_manager
        self.dialog_aberto = None
        self.controles_formulario = {}
        
    def mostrar(self):
        self._carregar_dados()
        self._criar_dialog()
        
    def _carregar_dados(self):
        self.membros_salvos = self.data_manager.carregar_membros_salvos()
        
    def _criar_dialog(self):
        titulo = ft.Text("💾 Gerenciar Membros Salvos", size=20, weight=ft.FontWeight.BOLD)
        
        # Botão adicionar
        botao_adicionar = ft.ElevatedButton(
            "➕ Adicionar Membro Salvo", 
            on_click=self._abrir_form_membro,
            bgcolor=ft.colors.GREEN,
            color=ft.colors.WHITE
        )
        
        # Lista de membros salvos
        self.lista_membros = self._criar_lista_membros()
        
        conteudo = ft.Column([
            titulo,
            botao_adicionar,
            ft.Divider(),
            ft.Text("Membros Salvos:", weight=ft.FontWeight.BOLD),
            self.lista_membros
        ], scroll=ft.ScrollMode.ADAPTIVE, height=500)
        
        self.dialog_aberto = ft.AlertDialog(
            title=ft.Row([
                ft.Text("Membros Salvos", expand=True),
                ft.IconButton(icon=ft.icons.CLOSE, on_click=lambda e: self._fechar_dialog())
            ]),
            content=ft.Container(content=conteudo, width=700, height=550),
            actions=[
                ft.TextButton("Fechar", on_click=lambda e: self._fechar_dialog())
            ]
        )
        
        self.page.dialog = self.dialog_aberto
        self.dialog_aberto.open = True
        self.page.update()
        
    def _criar_lista_membros(self):
        if self.membros_salvos.empty:
            return ft.Container(
                content=ft.Column([
                    ft.Icon(ft.icons.PERSON_ADD_DISABLED, size=48, color=ft.colors.GREY_400),
                    ft.Text("Nenhum membro salvo", size=16, color=ft.colors.GREY_600),
                    ft.Text("Clique em 'Adicionar Membro Salvo' para começar", size=12, color=ft.colors.GREY_500)
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                padding=40,
                alignment=ft.alignment.center
            )
        
        lista = ft.ListView(expand=True, spacing=10)
        for _, membro in self.membros_salvos.iterrows():
            card = self._criar_card_membro(membro)
            lista.controls.append(card)
            
        return lista
    
    def _criar_card_membro(self, membro):
        return ft.Card(
            content=ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Text(membro['nome'], size=16, weight=ft.FontWeight.BOLD, expand=True),
                        ft.Row([
                            ft.IconButton(
                                icon=ft.icons.EDIT,
                                icon_size=20,
                                on_click=lambda e, m=membro: self._editar_membro(m)
                            ),
                            ft.IconButton(
                                icon=ft.icons.DELETE,
                                icon_size=20,
                                icon_color=ft.colors.RED,
                                on_click=lambda e, m=membro: self._confirmar_exclusao(m)
                            )
                        ])
                    ]),
                    ft.Text(f"🎵 {membro.get('funcao', 'Função não definida')}"),
                    ft.Text(f"📞 {membro.get('telefone', 'Telefone não informado')}"),
                    ft.Text(f"💵 R$ {membro.get('cache_padrao', 0):.2f}"),
                    ft.Text(f"📝 {membro.get('observacoes', 'Nenhuma observação')}"),
                ], spacing=5),
                padding=15
            ),
            elevation=3
        )
    
    def _abrir_form_membro(self, e=None, membro=None):
        """Abrir formulário para adicionar/editar membro salvo"""
        titulo = "Editar Membro Salvo" if membro else "Adicionar Membro Salvo"
        
        # Limpar controles anteriores
        self.controles_formulario = {}
        
        # Campos do formulário
        campo_nome = ft.TextField(
            label="Nome", 
            value=membro['nome'] if membro else "", 
            width=350,
            autofocus=True
        )
        self.controles_formulario['nome'] = campo_nome
        
        campo_funcao = ft.Dropdown(
            label="Função",
            options=[
                ft.dropdown.Option("Cantora"),
                ft.dropdown.Option("Cantor"),
                ft.dropdown.Option("Tecladista"),
                ft.dropdown.Option("Violinista"),
                ft.dropdown.Option("Saxofonista"),
                ft.dropdown.Option("Outro")
            ],
            width=250,
            value=membro['funcao'] if membro else None
        )
        self.controles_formulario['funcao'] = campo_funcao
        
        campo_telefone = ft.TextField(
            label="Telefone", 
            value=membro['telefone'] if membro else "", 
            width=250,
            on_change=format_phone_input
        )
        self.controles_formulario['telefone'] = campo_telefone
        
        campo_cache = ft.TextField(
            label="Cache Padrão (R$)", 
            value=str(membro['cache_padrao']) if membro and membro['cache_padrao'] else "0",
            width=200
        )
        self.controles_formulario['cache'] = campo_cache
        
        campo_observacoes = ft.TextField(
            label="Observações", 
            value=membro['observacoes'] if membro else "",
            multiline=True,
            min_lines=2,
            max_lines=4,
            width=350
        )
        self.controles_formulario['observacoes'] = campo_observacoes
        
        def salvar_membro(e):
            if not campo_nome.value:
                self._mostrar_mensagem("❌ Nome do membro é obrigatório!")
                campo_nome.focus()
                return
                
            dados = {
                'nome': campo_nome.value,
                'funcao': campo_funcao.value,
                'telefone': campo_telefone.value,
                'cache_padrao': float(campo_cache.value or 0),
                'observacoes': campo_observacoes.value
            }
            
            if membro:
                dados['id'] = membro['id']
            
            sucesso = self.data_manager.salvar_membro_permanente(dados)
            if sucesso:
                self._fechar_dialog_atual()
                self._carregar_dados()
                self._criar_dialog()
                self._mostrar_mensagem_sucesso(f"✅ {dados['nome']} foi salvo na lista de membros!")
            else:
                self._mostrar_mensagem("❌ Erro ao salvar membro!")
        
        conteudo = ft.Column([
            ft.Text(titulo, size=18, weight=ft.FontWeight.BOLD),
            ft.Container(height=10),
            campo_nome,
            ft.Row([
                campo_funcao,
                campo_telefone,
                campo_cache
            ]),
            campo_observacoes,
            ft.Container(height=20),
            ft.Row([
                ft.ElevatedButton("💾 Salvar", on_click=salvar_membro),
                ft.TextButton("❌ Cancelar", on_click=self._fechar_dialog_atual)
            ])
        ], scroll=ft.ScrollMode.ADAPTIVE)
        
        self._abrir_dialog_secundario(conteudo, width=600, height=450)
    
    def _editar_membro(self, membro):
        self._abrir_form_membro(None, membro)
    
    def _confirmar_exclusao(self, membro):
        def confirmar(e):
            sucesso = self.data_manager.remover_membro_salvo(membro['id'])
            if sucesso:
                self._fechar_dialog_atual()
                self._carregar_dados()
                self._criar_dialog()
                self._mostrar_mensagem_sucesso(f"✅ {membro['nome']} foi removido dos membros salvos!")
            else:
                self._mostrar_mensagem("❌ Erro ao remover membro!")
        
        conteudo = ft.Column([
            ft.Text("Confirmar Exclusão", size=18, weight=ft.FontWeight.BOLD),
            ft.Text(f"Tem certeza que deseja remover {membro['nome']} dos membros salvos?"),
            ft.Row([
                ft.ElevatedButton("Sim, Remover", on_click=confirmar, color=ft.colors.RED),
                ft.TextButton("Cancelar", on_click=self._fechar_dialog_atual)
            ])
        ])
        
        self._abrir_dialog_secundario(conteudo)
    
    def _abrir_dialog_secundario(self, conteudo, width=500, height=400):
        """Abrir diálogo secundário"""
        dialog = ft.AlertDialog(
            content=ft.Container(
                content=conteudo,
                width=width,
                height=height,
                padding=20
            )
        )
        self.page.dialog = dialog
        dialog.open = True
        self.page.update()
        self.dialog_secundario = dialog
    
    def _fechar_dialog_atual(self, e=None):
        """Fechar diálogo atual (secundário)"""
        if hasattr(self, 'dialog_secundario'):
            self.dialog_secundario.open = False
        self.page.update()
    
    def _fechar_dialog(self, e=None):
        """Fechar diálogo principal"""
        if self.dialog_aberto:
            self.dialog_aberto.open = False
        self.page.update()
    
    def _mostrar_mensagem(self, mensagem):
        """Mostrar mensagem de snackbar"""
        self.page.show_snack_bar(ft.SnackBar(
            content=ft.Text(mensagem),
            bgcolor=ft.colors.RED_400
        ))
    
    def _mostrar_mensagem_sucesso(self, mensagem):
        """Mostrar mensagem de sucesso com feedback visual melhorado"""
        self.page.show_snack_bar(ft.SnackBar(
            content=ft.Row([
                ft.Icon(ft.icons.CHECK_CIRCLE, color=ft.colors.WHITE),
                ft.Text(mensagem, color=ft.colors.WHITE),
            ]),
            bgcolor=ft.colors.GREEN_400,
            duration=3000
        ))
