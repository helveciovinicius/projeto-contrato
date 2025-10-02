import flet as ft
import pandas as pd
import datetime
from datetime import datetime as dt
import time
import asyncio

class Dashboard:
    def __init__(self, page, data_manager):
        self.page = page
        self.data_manager = data_manager
        self.dialogo = None
        self.df = pd.DataFrame()
        self.df_filtrado = pd.DataFrame()
        self.categoria_ativa = "todos"
        
        # Controles de filtro
        self.filtro_nome = ft.TextField(
            label="Filtrar por nome",
            hint_text="Digite para buscar...",
            width=250,
            on_change=self._aplicar_filtros_debounce,
            autofocus=False
        )
        
        self.filtro_cidade = ft.Dropdown(
            label="Cidade",
            options=[],
            width=200,
            on_change=self._aplicar_filtros
        )
        
        self.filtro_ano = ft.Dropdown(
            label="Ano",
            options=[],
            width=150,
            on_change=self._aplicar_filtros
        )
        
        # Variáveis para controle
        self.ultima_busca = 0
        self.debounce_delay = 400
        self.foco_manual = False
    
    def mostrar(self):
        """Mostrar dashboard"""
        try:
            self.df = self.data_manager.carregar_dados()
            if self.df.empty:
                self._mostrar_erro("Nenhum dado encontrado no banco de dados.")
                return
                
            print(f"📊 Dashboard: {len(self.df)} registros carregados")
            
            self.df_filtrado = self.df.copy()
            self.categoria_ativa = "todos"
            
            self._atualizar_opcoes_filtros()
            
            self.dialogo = ft.AlertDialog(
                modal=True,
                title=ft.Row([
                    ft.Text("📊 DASHBOARD INTERATIVO", size=20, weight=ft.FontWeight.BOLD, expand=True),
                    ft.IconButton(icon=ft.icons.CLOSE, on_click=self._fechar)
                ]),
                content=ft.Container(
                    content=self._criar_conteudo(),
                    width=1200,
                    height=700,
                    padding=20,
                ),
                actions_alignment=ft.MainAxisAlignment.END,
            )
            
            self.dialogo.open = True
            self.page.dialog = self.dialogo
            self.page.update()
            
            self.page.run_task(self._focar_campo_busca)
            
        except Exception as e:
            print(f"❌ Erro ao abrir dashboard: {e}")
            self._mostrar_erro(f"Erro ao carregar dados: {str(e)}")
    
    async def _focar_campo_busca(self):
        """Focar no campo de busca após a renderização"""
        await asyncio.sleep(0.5)
        self.filtro_nome.focus()
        self.foco_manual = True
    
    def _atualizar_opcoes_filtros(self):
        """Atualizar opções dos filtros"""
        if self.df.empty:
            return
        
        try:
            # Cidades
            cidades = ["Todas"] + sorted(self.df['cidade'].dropna().astype(str).unique().tolist())
            self.filtro_cidade.options = [ft.dropdown.Option(c) for c in cidades]
            self.filtro_cidade.value = "Todas"
            
            # Anos
            if 'data' in self.df.columns and not self.df['data'].empty:
                self.df['data'] = pd.to_datetime(self.df['data'], errors='coerce')
                anos_validos = self.df['data'].dt.year.dropna().astype(int).unique()
                anos = ["Todos"] + sorted(anos_validos.tolist(), reverse=True)
                self.filtro_ano.options = [ft.dropdown.Option(str(a)) for a in anos]
                self.filtro_ano.value = "Todos"
            else:
                self.filtro_ano.options = [ft.dropdown.Option("Todos")]
                self.filtro_ano.value = "Todos"
                
        except Exception as e:
            print(f"❌ Erro ao atualizar filtros: {e}")
    
    def _criar_conteudo(self):
        """Criar conteúdo do dashboard"""
        return ft.Column([
            self._criar_filtros(),
            self._criar_estatisticas_interativas(),
            self._criar_tabela_listview()
        ], scroll=ft.ScrollMode.AUTO, expand=True)
    
    def _criar_filtros(self):
        """Criar seção de filtros"""
        return ft.Container(
            content=ft.Column([
                ft.Text("🎛️ Filtros em Tempo Real", size=16, weight=ft.FontWeight.BOLD),
                ft.Text("Digite para buscar - resultados atualizados automaticamente", size=12, color=ft.colors.GREY),
                ft.Row([  # ✅ TODOS OS FILTROS NA MESMA LINHA
                    # ✅ FILTRO NOME COM LUPA
                    ft.Container(
                        content=ft.Column([
                            ft.Row([
                                self.filtro_nome,
                                ft.IconButton(
                                    icon=ft.icons.SEARCH,
                                    icon_size=20,
                                    on_click=lambda e: self._aplicar_filtros()
                                )
                            ])
                        ]),
                        border=ft.border.all(1, ft.colors.BLUE_300),
                        border_radius=5,
                        padding=5
                    ),
                    
                    # ✅ FILTRO CIDADE
                    self.filtro_cidade,
                    
                    # ✅ FILTRO ANO
                    self.filtro_ano,
                    
                    # ✅ BOTÃO LIMPAR FILTROS
                    ft.ElevatedButton(
                        "Limpar Filtros", 
                        on_click=self._limpar_filtros, 
                        bgcolor=ft.colors.ORANGE, 
                        color=ft.colors.WHITE,
                        height=40  # ✅ MESMA ALTURA DOS CAMPOS
                    )
                ], 
                alignment=ft.MainAxisAlignment.START,  # ✅ ALINHAR À ESQUERDA
                spacing=10  # ✅ ESPAÇAMENTO ENTRE OS CONTROLES
                )
            ]),
            padding=10,
            bgcolor=ft.colors.GREY_50,
            border_radius=5
        )
    def _aplicar_filtros_debounce(self, e):
        """Aplicar filtros com debounce"""
        if self.foco_manual:
            self.filtro_nome.focus()
        
        agora = time.time() * 1000
        if agora - self.ultima_busca < self.debounce_delay:
            return
        
        self.ultima_busca = agora
        self._aplicar_filtros()
    
    def _aplicar_filtros(self, e=None):
        """Aplicar filtros em tempo real"""
        try:
            if self.df.empty:
                return
            
            self.df_filtrado = self.df.copy()
            
            # Aplicar filtro por nome
            if self.filtro_nome.value:
                nome = self.filtro_nome.value.lower().strip()
                if len(nome) >= 1:
                    self.df_filtrado = self.df_filtrado[
                        self.df_filtrado['nome'].str.lower().str.contains(nome, na=False)
                    ]
                    print(f"🔍 Buscando: '{nome}' - {len(self.df_filtrado)} resultados")
            
            # Aplicar filtro por cidade
            if self.filtro_cidade.value and self.filtro_cidade.value != "Todas":
                self.df_filtrado = self.df_filtrado[
                    self.df_filtrado['cidade'] == self.filtro_cidade.value
                ]
            
            # Aplicar filtro por ano
            if self.filtro_ano.value and self.filtro_ano.value != "Todos":
                try:
                    ano = int(self.filtro_ano.value)
                    self.df_filtrado['data'] = pd.to_datetime(self.df_filtrado['data'], errors='coerce')
                    self.df_filtrado = self.df_filtrado[
                        self.df_filtrado['data'].dt.year == ano
                    ]
                except (ValueError, AttributeError):
                    pass
            
            # Atualizar conteúdo
            self._atualizar_conteudo_dinamico()
            
        except Exception as e:
            print(f"❌ Erro ao aplicar filtros: {e}")
    
    def _atualizar_conteudo_dinamico(self):
        """Atualizar apenas as partes dinâmicas do dashboard"""
        try:
            # Criar novos controles dinâmicos
            novas_estatisticas = self._criar_estatisticas_interativas()
            nova_tabela = self._criar_tabela_listview()
            
            # Manter referência aos filtros existentes
            filtros_existentes = self.dialogo.content.content.controls[0]
            
            # Substituir apenas o conteúdo dinâmico
            self.dialogo.content.content.controls = [
                filtros_existentes,
                novas_estatisticas,
                nova_tabela
            ]
            
            self.page.update()
            
        except Exception as e:
            print(f"❌ Erro ao atualizar conteúdo: {e}")
            self.dialogo.content = ft.Container(
                content=self._criar_conteudo(),
                width=1200,
                height=700,
                padding=20,
            )
            self.page.update()
    
    def _filtrar_por_categoria(self, categoria):
        """Filtrar por categoria"""
        self.categoria_ativa = categoria
        self._aplicar_filtros()
    
    def _calcular_estatisticas(self):
        """Calcular estatísticas"""
        hoje = datetime.date.today()
        df = self.df_filtrado
        
            # ✅ FILTRAR APENAS EVENTOS ATIVOS
        if 'status' in df.columns:
            df = df[df['status'] != 'cancelado']
        
        if df.empty:
            return {'total': 0, 'futuros': 0, 'realizados': 0, 'valor_total': 0, 'valor_futuro': 0, 'valor_realizado': 0}
        
        total = len(df)
        
        try:
            if 'data' in df.columns and 'valor' in df.columns:
                df_copy = df.copy()
                
                if not pd.api.types.is_datetime64_any_dtype(df_copy['data']):
                    df_copy['data'] = pd.to_datetime(df_copy['data'], errors='coerce')
                
                df_copy = df_copy.dropna(subset=['data'])
                
                if df_copy.empty:
                    return {'total': total, 'futuros': 0, 'realizados': 0, 'valor_total': 0, 'valor_futuro': 0, 'valor_realizado': 0}
                
                df_copy['data_date'] = df_copy['data'].dt.date
                
                df_futuros = df_copy[df_copy['data_date'] > hoje]
                df_realizados = df_copy[df_copy['data_date'] <= hoje]
                
                futuros = len(df_futuros)
                realizados = len(df_realizados)
                
                valor_total = df_copy['valor'].sum() if not df_copy.empty else 0
                valor_futuro = df_futuros['valor'].sum() if not df_futuros.empty else 0
                valor_realizado = df_realizados['valor'].sum() if not df_realizados.empty else 0
                
            else:
                futuros = realizados = valor_total = valor_futuro = valor_realizado = 0
                
        except Exception as e:
            print(f"❌ Erro ao calcular estatísticas: {e}")
            futuros = realizados = valor_total = valor_futuro = valor_realizado = 0
        
        return {
            'total': total,
            'futuros': futuros,
            'realizados': realizados,
            'valor_total': valor_total if not pd.isna(valor_total) else 0,
            'valor_futuro': valor_futuro if not pd.isna(valor_futuro) else 0,
            'valor_realizado': valor_realizado if not pd.isna(valor_realizado) else 0
        }
    
    def _criar_estatisticas_interativas(self):
        """Criar estatísticas interativas"""
        stats = self._calcular_estatisticas()
        
        cor_todos = ft.colors.BLUE if self.categoria_ativa == "todos" else ft.colors.BLUE_GREY
        cor_futuros = ft.colors.GREEN if self.categoria_ativa == "futuros" else ft.colors.GREEN_300
        cor_realizados = ft.colors.BLUE if self.categoria_ativa == "realizados" else ft.colors.BLUE_300
        
        return ft.Container(
            content=ft.Column([
                ft.Text("📈 Estatísticas (Clique para filtrar)", size=16, weight=ft.FontWeight.BOLD),
                ft.Row([
                    ft.GestureDetector(
                        content=self._criar_card_interativo("Total", stats['total'], cor_todos, "Todos os Eventos"),
                        on_tap=lambda e: self._filtrar_por_categoria("todos")
                    ),
                    ft.GestureDetector(
                        content=self._criar_card_interativo("Futuros", stats['futuros'], cor_futuros, "Eventos Futuros"),
                        on_tap=lambda e: self._filtrar_por_categoria("futuros")
                    ),
                    ft.GestureDetector(
                        content=self._criar_card_interativo("Realizados", stats['realizados'], cor_realizados, "Eventos Realizados"),
                        on_tap=lambda e: self._filtrar_por_categoria("realizados")
                    ),
                    self._criar_card("Valor Total", f"R$ {stats['valor_total']:,.2f}", ft.colors.PURPLE),
                    self._criar_card("Valor Futuro", f"R$ {stats['valor_futuro']:,.2f}", ft.colors.GREEN),
                    self._criar_card("Valor Realizado", f"R$ {stats['valor_realizado']:,.2f}", ft.colors.BLUE),
                ], scroll=ft.ScrollMode.AUTO, wrap=True),
                
                ft.Container(
                    content=ft.Row([
                        ft.Icon(ft.icons.CIRCLE, color=self._get_cor_indicador(), size=12),
                        ft.Text(f"Exibindo: {self._get_texto_categoria()} ({len(self.df_filtrado)} registros)", 
                               size=12, color=ft.colors.GREY)
                    ]),
                    padding=ft.padding.only(top=10)
                )
            ]),
            padding=10
        )
    
    def _criar_tabela_listview(self):
        """Criar tabela de dados"""
        df_exibir = self.df_filtrado.copy()
        
        # ✅ ORDENAR POR DATA (CRESCENTE) - EVENTOS MAIS ANTIGOS PRIMEIRO
        if not df_exibir.empty and 'data' in df_exibir.columns:
            df_exibir['data'] = pd.to_datetime(df_exibir['data'], errors='coerce')
            df_exibir = df_exibir.sort_values('data', ascending=True)
        
        # Aplicar filtro de categoria
        if self.categoria_ativa == "futuros":
            hoje = datetime.date.today()
            df_exibir = df_exibir[df_exibir['data'].dt.date > hoje]
        elif self.categoria_ativa == "realizados":
            hoje = datetime.date.today()
            df_exibir = df_exibir[df_exibir['data'].dt.date <= hoje]
        
        if df_exibir.empty:
            return ft.Container(
                content=ft.Column([
                    ft.Text("📋 Tabela", size=16, weight=ft.FontWeight.BOLD),
                    ft.Text(f"Nenhum evento {self._get_texto_categoria().lower()} para exibir", color=ft.colors.GREY)
                ]),
                padding=10
            )
        
        # Cabeçalho
        cabecalho = ft.Container(
            content=ft.Row([
                ft.Container(ft.Text("Noiva", weight=ft.FontWeight.BOLD, size=14), width=250, padding=5),
                ft.Container(ft.Text("Data", weight=ft.FontWeight.BOLD, size=14), width=120, padding=5),
                ft.Container(ft.Text("Cidade", weight=ft.FontWeight.BOLD, size=14), width=150, padding=5),
                ft.Container(ft.Text("Valor", weight=ft.FontWeight.BOLD, size=14), width=120, padding=5),
                ft.Container(ft.Text("Status", weight=ft.FontWeight.BOLD, size=14), width=100, padding=5),
            ]),
            bgcolor=ft.colors.BLUE_GREY_100,
            padding=10,
            border_radius=5
        )
        
        # Linhas de dados
        linhas = []
        hoje = datetime.date.today()
        
        for _, row in df_exibir.iterrows():
            try:
                nome = str(row['nome']) if pd.notna(row.get('nome')) else "N/A"
                
                # Formatar data
                data_val = row.get('data')
                if pd.notna(data_val):
                    if hasattr(data_val, 'strftime'):
                        data = data_val.strftime('%d/%m/%Y')
                    else:
                        data_dt = pd.to_datetime(data_val, errors='coerce')
                        data = data_dt.strftime('%d/%m/%Y') if pd.notna(data_dt) else "N/A"
                else:
                    data = "N/A"
                
                cidade = str(row['cidade']) if pd.notna(row.get('cidade')) else "N/A"
                valor = f"R$ {float(row['valor']):,.2f}" if pd.notna(row.get('valor')) else "N/A"
                
                # Status
                try:
                    if pd.notna(data_val):
                        data_dt = pd.to_datetime(data_val, errors='coerce')
                        if pd.notna(data_dt):
                            data_date = data_dt.date()
                            status = "Futuro" if data_date > hoje else "Realizado"
                            cor_status = ft.colors.GREEN if status == "Futuro" else ft.colors.BLUE
                        else:
                            status = "Indefinido"
                            cor_status = ft.colors.GREY
                    else:
                        status = "Indefinido"
                        cor_status = ft.colors.GREY
                except:
                    status = "Indefinido"
                    cor_status = ft.colors.GREY
                
                linha = ft.Container(
                    content=ft.Row([
                        ft.Container(ft.Text(nome, size=12), width=250, padding=5),
                        ft.Container(ft.Text(data, size=12), width=120, padding=5),
                        ft.Container(ft.Text(cidade, size=12), width=150, padding=5),
                        ft.Container(ft.Text(valor, size=12), width=120, padding=5),
                        ft.Container(ft.Text(status, size=12, color=cor_status), width=100, padding=5),
                    ]),
                    padding=5,
                    border=ft.border.only(bottom=ft.border.BorderSide(1, ft.colors.GREY_200))
                )
                linhas.append(linha)
            except Exception as e:
                print(f"❌ Erro ao processar linha: {e}")
                continue
        
        return ft.Container(
            content=ft.Column([
                ft.Text(f"📋 {self._get_texto_categoria()} ({len(df_exibir)} registros)", 
                    size=16, weight=ft.FontWeight.BOLD),
                cabecalho,
                ft.Container(
                    content=ft.ListView(
                        controls=linhas,
                        height=400,
                        spacing=0,
                        padding=0
                    ),
                    border=ft.border.all(1, ft.colors.GREY_300),
                    border_radius=5
                )
            ]),
            padding=10
        )
    def _criar_card_interativo(self, titulo, valor, cor, tooltip):
        return ft.Container(
            content=ft.Column([
                ft.Text(titulo, size=11),
                ft.Text(str(valor), size=14, weight=ft.FontWeight.BOLD, color=cor)
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            padding=12,
            bgcolor=ft.colors.with_opacity(0.1, cor),
            border=ft.border.all(2, cor),
            border_radius=10,
            width=130,
            height=70,
            tooltip=tooltip
        )
    
    def _criar_card(self, titulo, valor, cor):
        return ft.Container(
            content=ft.Column([
                ft.Text(titulo, size=11),
                ft.Text(str(valor), size=14, weight=ft.FontWeight.BOLD, color=cor)
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            padding=12,
            bgcolor=ft.colors.with_opacity(0.1, cor),
            border_radius=10,
            width=130,
            height=70
        )
    
    def _get_cor_indicador(self):
        if self.categoria_ativa == "todos": return ft.colors.BLUE
        elif self.categoria_ativa == "futuros": return ft.colors.GREEN
        else: return ft.colors.BLUE
    
    def _get_texto_categoria(self):
        if self.categoria_ativa == "todos": return "Todos os eventos"
        elif self.categoria_ativa == "futuros": return "Eventos futuros"
        else: return "Eventos realizados"
    
    def _limpar_filtros(self, e):
        self.filtro_nome.value = ""
        self.filtro_cidade.value = "Todas"
        self.filtro_ano.value = "Todos"
        self.categoria_ativa = "todos"
        self.df_filtrado = self.df.copy()
        self._aplicar_filtros()
    
    def _mostrar_erro(self, mensagem):
        dlg = ft.AlertDialog(
            title=ft.Text("❌ Erro"),
            content=ft.Text(mensagem),
            actions=[ft.TextButton("OK", on_click=lambda e: self._fechar_erro())]
        )
        dlg.open = True
        self.page.dialog = dlg
        self.page.update()
    
    def _fechar_erro(self):
        if self.page.dialog:
            self.page.dialog.open = False
            self.page.update()
    
    def _fechar(self, e):
        self.dialogo.open = False
        self.page.update()