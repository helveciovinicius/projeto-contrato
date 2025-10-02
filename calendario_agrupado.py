# calendario_agrupado.py
import flet as ft
import pandas as pd
import calendar
import datetime
from datetime import datetime as dt
from data_manager import DataManager

class CalendarioAgrupado:
    def __init__(self, page, data_manager):
        self.page = page
        self.data_manager = data_manager
        self.dialogo = None
        self.ano_atual = datetime.date.today().year
        self.mes_atual = datetime.date.today().month
        self.eventos_cache = None
        
    def mostrar(self):
        """Mostrar calendário anual completo"""
        try:
            # Carregar todos os eventos uma vez
            self.eventos_cache = self.data_manager.carregar_dados()
            print(f"📅 Todos os eventos carregados: {len(self.eventos_cache)} registros")
            
            self.dialogo = ft.AlertDialog(
                modal=True,
                title=ft.Row([
                    ft.Text("📅 CALENDÁRIO ANUAL", size=20, weight=ft.FontWeight.BOLD, expand=True),
                    ft.IconButton(icon=ft.icons.CLOSE, on_click=self._fechar)
                ]),
                content=ft.Container(
                    content=self._criar_calendario_anual(),
                    width=1200,
                    height=800,
                    padding=20,
                ),
                actions_alignment=ft.MainAxisAlignment.END,
            )
            
            self.dialogo.open = True
            self.page.dialog = self.dialogo
            self.page.update()
            
        except Exception as e:
            print(f"❌ Erro ao abrir calendário anual: {e}")
            self._mostrar_erro(f"Erro ao carregar calendário: {str(e)}")
    
    def _criar_calendario_anual(self):
        """Criar calendário anual com todos os meses"""
        # Cabeçalho com navegação de anos
        cabecalho = ft.Container(
            content=ft.Row([
                ft.IconButton(
                    icon=ft.icons.ARROW_BACK,
                    on_click=lambda e: self._mudar_ano(-1),
                    tooltip="Ano anterior"
                ),
                ft.Text(
                    f"{self.ano_atual}",
                    size=24,
                    weight=ft.FontWeight.BOLD,
                    expand=True,
                    text_align=ft.TextAlign.CENTER
                ),
                ft.IconButton(
                    icon=ft.icons.ARROW_FORWARD,
                    on_click=lambda e: self._mudar_ano(1),
                    tooltip="Próximo ano"
                ),
            ]),
            padding=15,
            bgcolor=ft.colors.BLUE_50,
            border_radius=10
        )
        
        # Grid com todos os meses
        grid_meses = self._criar_grid_meses()
        
        # Legenda
        legenda = self._criar_legenda()
        
        # Estatísticas
        estatisticas = self._criar_estatisticas_anuais()
        
        return ft.Column([
            cabecalho,
            ft.Divider(),
            grid_meses,
            ft.Divider(),
            legenda,
            estatisticas
        ], scroll=ft.ScrollMode.AUTO)
    
    def _criar_grid_meses(self):
        """Criar grid com todos os 12 meses"""
        # 3 linhas de 4 meses
        grid = ft.Column(spacing=20)
        
        for linha in range(3):
            meses_linha = ft.Row(spacing=20)
            
            for coluna in range(4):
                numero_mes = linha * 4 + coluna + 1
                if numero_mes <= 12:
                    mes_widget = self._criar_mes(numero_mes)
                    meses_linha.controls.append(mes_widget)
            
            grid.controls.append(meses_linha)
        
        return grid
    
    def _criar_mes(self, numero_mes):
        """Criar widget de um mês específico com dias da semana no mesmo grid"""
        nome_mes_pt = self._obter_nome_mes_pt(numero_mes)
        
        # Cabeçalho do mês
        cabecalho_mes = ft.Container(
            content=ft.Text(
                nome_mes_pt,
                size=16,
                weight=ft.FontWeight.BOLD,
                color=ft.colors.BLUE_700,
                text_align=ft.TextAlign.CENTER
            ),
            padding=10,
            bgcolor=ft.colors.BLUE_100,
            border_radius=5
        )
        
        # ✅ AGORA: Criar um grid único que inclui dias da semana E dias do mês
        grid_completo = self._criar_grid_completo_mes(numero_mes)
        
        return ft.Container(
            content=ft.Column([
                cabecalho_mes,
                grid_completo
            ], spacing=5),
            width=280,
            border=ft.border.all(1, ft.colors.GREY_300),
            border_radius=10,
            padding=5
        )
        
    
    def _criar_grid_dias_mes(self, numero_mes):
        """Criar grid de dias para um mês específico com alinhamento correto"""
        # ✅ CORRIGIDO: Usar Segunda-feira como primeiro dia (firstweekday=0)
        cal = calendar.Calendar(firstweekday=0)  # Segunda = 0, Domingo = 6
        semanas = cal.monthdayscalendar(self.ano_atual, numero_mes)
        
        # Obter eventos deste mês
        eventos_mes = self._filtrar_eventos_mes(numero_mes, self.ano_atual)
        
        grid = ft.Column(spacing=2)
        
        for semana in semanas:
            linha_semana = ft.Row(spacing=2)
            
            for dia in semana:
                if dia == 0:
                    # Dia vazio (fora do mês) - manter célula vazia para alinhamento
                    celula = ft.Container(
                        width=28,
                        height=28,
                        bgcolor=ft.colors.TRANSPARENT
                    )
                else:
                    # Dia do mês
                    data = datetime.date(self.ano_atual, numero_mes, dia)
                    eventos_dia = eventos_mes.get(data, [])
                    
                    celula = self._criar_celula_dia(dia, eventos_dia, data)
                
                linha_semana.controls.append(celula)
            
            grid.controls.append(linha_semana)
        
        return grid
    
    def _criar_celula_dia(self, dia, eventos_dia, data):
        """Criar célula do dia com eventos"""
        hoje = datetime.date.today()
        
        # Determinar cores baseadas na data
        if data == hoje:
            bgcolor = ft.colors.BLUE_100
            cor_texto = ft.colors.BLUE_700
            borda = ft.border.all(2, ft.colors.BLUE_700)
        elif data < hoje:
            bgcolor = ft.colors.GREY_100
            cor_texto = ft.colors.GREY_600
            borda = ft.border.all(1, ft.colors.GREY_400)
        else:
            bgcolor = ft.colors.WHITE
            cor_texto = ft.colors.BLACK
            borda = ft.border.all(1, ft.colors.GREY_300)
        
        # Conteúdo da célula
        conteudo = ft.Column([
            # Número do dia
            ft.Container(
                content=ft.Text(
                    str(dia),
                    size=10,
                    weight=ft.FontWeight.BOLD,
                    color=cor_texto
                ),
                alignment=ft.alignment.top_left,
                padding=1
            )
        ], spacing=0)
        
        # Adicionar indicador de eventos
        if eventos_dia:
            # Usar cor diferente para eventos passados vs futuros
            if data < hoje:
                cor_indicador = ft.colors.GREY_500
            else:
                # Cor baseada no nome da noiva para diferenciar visualmente
                cores = [ft.colors.GREEN, ft.colors.BLUE, ft.colors.PURPLE, 
                        ft.colors.ORANGE, ft.colors.PINK, ft.colors.TEAL]
                cor_index = hash(eventos_dia[0]['nome']) % len(cores)
                cor_indicador = cores[cor_index]
            
            indicador = ft.Container(
                width=20,
                height=4,
                bgcolor=cor_indicador,
                border_radius=2
            )
            conteudo.controls.append(indicador)
            
            # Tooltip com informações
            tooltip_text = f"{data.strftime('%d/%m/%Y')}\n"
            for evento in eventos_dia[:2]:  # Mostrar até 2 eventos no tooltip
                tooltip_text += f"• {evento['nome']}\n"
            if len(eventos_dia) > 2:
                tooltip_text += f"... +{len(eventos_dia) - 2} mais"
            
            tooltip = tooltip_text.strip()
        else:
            tooltip = f"{data.strftime('%d/%m/%Y')}"
        
        return ft.Container(
            content=conteudo,
            width=28,
            height=28,
            bgcolor=bgcolor,
            border=borda,
            border_radius=3,
            padding=2,
            on_click=lambda e, d=data, ed=eventos_dia: self._mostrar_detalhes_dia(d, ed) if ed else None,
            tooltip=tooltip
        )
    
    # calendario_agrupado.py - MODIFICAR método _filtrar_eventos_mes
    def _filtrar_eventos_mes(self, numero_mes, ano):
        """Filtrar eventos para um mês e ano específicos, excluindo cancelados"""
        eventos_mes = {}
        
        if self.eventos_cache.empty:
            return eventos_mes
        
        for _, evento in self.eventos_cache.iterrows():
            try:
                # ✅ PULAR EVENTOS CANCELADOS
                if evento.get('status') == 'cancelado':
                    continue
                    
                data_evento = evento['data']
                if hasattr(data_evento, 'date'):
                    data = data_evento.date()
                else:
                    data = pd.to_datetime(data_evento).date()
                
                # Verificar se é do mês e ano especificados
                if data.year == ano and data.month == numero_mes:
                    if data not in eventos_mes:
                        eventos_mes[data] = []
                    
                    eventos_mes[data].append({
                        'nome': evento['nome'],
                        'hora': evento.get('hora', ''),
                        'local': evento.get('local', ''),
                        'cidade': evento.get('cidade', ''),
                        'formacao': evento.get('formacao', ''),
                        'valor': evento.get('valor', 0),
                        'status': evento.get('status', 'ativo')  # ✅ INCLUIR STATUS
                    })
                    
            except Exception as e:
                continue
        
        # Ordenar eventos por hora dentro de cada dia
        for data in eventos_mes:
            eventos_mes[data].sort(key=lambda x: x.get('hora', ''))
        
        return eventos_mes
    def _obter_nome_mes_pt(self, numero_mes):
        """Obter nome do mês em português"""
        meses_pt = [
            "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
            "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
        ]
        return meses_pt[numero_mes - 1] if 1 <= numero_mes <= 12 else f"Mês {numero_mes}"
    
    def _criar_legenda(self):
        """Criar legenda de cores"""
        return ft.Container(
            content=ft.Row([
                ft.Container(
                    content=ft.Row([
                        ft.Container(width=15, height=15, bgcolor=ft.colors.BLUE_100, border_radius=3),
                        ft.Text("Hoje", size=12)
                    ]),
                    padding=5
                ),
                ft.Container(
                    content=ft.Row([
                        ft.Container(width=15, height=15, bgcolor=ft.colors.GREY_100, border_radius=3),
                        ft.Text("Passado", size=12)
                    ]),
                    padding=5
                ),
                ft.Container(
                    content=ft.Row([
                        ft.Container(width=15, height=15, bgcolor=ft.colors.WHITE, border=ft.border.all(1, ft.colors.GREY_300), border_radius=3),
                        ft.Text("Futuro", size=12)
                    ]),
                    padding=5
                ),
                ft.Container(
                    content=ft.Row([
                        ft.Container(width=20, height=4, bgcolor=ft.colors.GREEN, border_radius=2),
                        ft.Text("Eventos", size=12)
                    ]),
                    padding=5
                ),
            ], wrap=True),
            padding=10,
            bgcolor=ft.colors.GREY_50,
            border_radius=5
        )
    
    def _criar_estatisticas_anuais(self):
        """Criar estatísticas do ano"""
        total_eventos = 0
        eventos_passados = 0
        eventos_futuros = 0
        valor_total = 0
        
        hoje = datetime.date.today()
        
        for mes in range(1, 13):
            eventos_mes = self._filtrar_eventos_mes(mes, self.ano_atual)
            for data, eventos in eventos_mes.items():
                total_eventos += len(eventos)
                if data < hoje:
                    eventos_passados += len(eventos)
                else:
                    eventos_futuros += len(eventos)
                
                for evento in eventos:
                    valor_total += evento.get('valor', 0)
        
        return ft.Container(
            content=ft.Row([
                ft.Container(
                    content=ft.Column([
                        ft.Text("Total de Eventos", size=12, color=ft.colors.GREY_600),
                        ft.Text(str(total_eventos), size=16, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=10,
                    bgcolor=ft.colors.BLUE_50,
                    border_radius=10
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Text("Eventos Passados", size=12, color=ft.colors.GREY_600),
                        ft.Text(str(eventos_passados), size=16, weight=ft.FontWeight.BOLD, color=ft.colors.GREY_700)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=10,
                    bgcolor=ft.colors.GREY_100,
                    border_radius=10
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Text("Eventos Futuros", size=12, color=ft.colors.GREY_600),
                        ft.Text(str(eventos_futuros), size=16, weight=ft.FontWeight.BOLD, color=ft.colors.GREEN_700)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=10,
                    bgcolor=ft.colors.GREEN_50,
                    border_radius=10
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Text("Valor Total R$", size=12, color=ft.colors.GREY_600),
                        ft.Text(f"{valor_total:,.2f}", size=16, weight=ft.FontWeight.BOLD, color=ft.colors.PURPLE_700)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=10,
                    bgcolor=ft.colors.PURPLE_50,
                    border_radius=10
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_EVENLY),
            padding=10
        )
    
    def _mostrar_detalhes_dia(self, data, eventos_dia):
        """Mostrar detalhes dos eventos de um dia específico com links clicáveis"""
        data_formatada = data.strftime('%d/%m/%Y')
        
        conteudo = ft.Column([
            ft.Text(f"📅 Eventos do dia {data_formatada}", size=18, weight=ft.FontWeight.BOLD),
            ft.Text(f"Total: {len(eventos_dia)} evento(s)", size=14, color=ft.colors.GREY),
            ft.Divider()
        ])
        
        for evento in eventos_dia:
            # Determinar cor baseada na data
            hoje = datetime.date.today()
            if data < hoje:
                cor_titulo = ft.colors.GREY_600
                icone_cor = ft.colors.GREY_500
            else:
                cor_titulo = ft.colors.BLUE_700
                icone_cor = ft.colors.BLUE_500
            
            # ✅ NOME DA NOIVA CLICÁVEL
            nome_noiva_clicavel = ft.TextButton(
                content=ft.Text(
                    evento['nome'], 
                    size=16, 
                    weight=ft.FontWeight.BOLD, 
                    color=cor_titulo
                ),
                on_click=lambda e, ev=evento: self._abrir_consultar_evento(ev),
                tooltip="Clique para consultar dados completos desta noiva"
            )
            
            card_evento = ft.Card(
                content=ft.Container(
                    content=ft.Column([
                        nome_noiva_clicavel,  # ✅ AGORA CLICÁVEL
                        ft.Row([
                            ft.Icon(ft.icons.ACCESS_TIME, size=14, color=icone_cor),
                            ft.Text(f"Hora: {evento.get('hora', 'Não informada')}", size=12),
                        ]),
                        ft.Row([
                            ft.Icon(ft.icons.LOCATION_ON, size=14, color=icone_cor),
                            ft.Text(f"Local: {evento.get('local', 'Não informado')}", size=12),
                        ]),
                        ft.Row([
                            ft.Icon(ft.icons.LOCATION_CITY, size=14, color=icone_cor),
                            ft.Text(f"Cidade: {evento.get('cidade', 'Não informada')}", size=12),
                        ]),
                        ft.Row([
                            ft.Icon(ft.icons.MUSIC_NOTE, size=14, color=icone_cor),
                            ft.Text(f"Formação: {evento.get('formacao', 'Não informada')}", size=12),
                        ]),
                        ft.Row([
                            ft.Icon(ft.icons.ATTACH_MONEY, size=14, color=icone_cor),
                            ft.Text(f"Valor: R$ {evento.get('valor', 0):,.2f}", size=12),
                        ]),
                    ], spacing=5),
                    padding=15
                ),
                elevation=3
            )
            conteudo.controls.append(card_evento)
        
        dlg_detalhes = ft.AlertDialog(
            title=ft.Row([
                ft.Text(f"Detalhes do Dia {data_formatada}", expand=True),
                ft.IconButton(icon=ft.icons.CLOSE, on_click=lambda e: self._fechar_detalhes())
            ]),
            content=ft.Container(
                content=conteudo,
                width=600,  # ✅ Aumentei a largura para melhor visualização
                height=500,
                padding=10
            ),
            actions=[ft.TextButton("Fechar", on_click=lambda e: self._fechar_detalhes())]
        )
        
        dlg_detalhes.open = True
        self.page.dialog = dlg_detalhes
        self.page.update()
        self.dialogo_detalhes = dlg_detalhes
    
    def _mudar_ano(self, delta):
        """Mudar ano atual"""
        self.ano_atual += delta
        
        # Recarregar calendário
        self.dialogo.content = ft.Container(
            content=self._criar_calendario_anual(),
            width=1200,
            height=800,
            padding=20,
        )
        self.page.update()
    
    def _fechar_detalhes(self):
        """Fechar diálogo de detalhes"""
        if hasattr(self, 'dialogo_detalhes'):
            self.dialogo_detalhes.open = False
            self.page.update()
    
    def _fechar(self, e):
        """Fechar calendário principal"""
        self.dialogo.open = False
        self.page.update()
    
    def _mostrar_erro(self, mensagem):
        """Mostrar mensagem de erro"""
        dlg = ft.AlertDialog(
            title=ft.Text("❌ Erro"),
            content=ft.Text(mensagem),
            actions=[ft.TextButton("OK", on_click=lambda e: self._fechar_erro())]
        )
        dlg.open = True
        self.page.dialog = dlg
        self.page.update()
    
    def _fechar_erro(self):
        """Fechar diálogo de erro"""
        if self.page.dialog:
            self.page.dialog.open = False
            self.page.update()
            
    def _criar_grid_completo_mes(self, numero_mes):
        """Criar grid completo com dias da semana E dias do mês no mesmo alinhamento"""
        # Usar Segunda como primeiro dia para compatibilidade
        cal = calendar.Calendar(firstweekday=0)  # Segunda = 0, Domingo = 6
        semanas = cal.monthdayscalendar(self.ano_atual, numero_mes)
        
        # Obter eventos deste mês
        eventos_mes = self._filtrar_eventos_mes(numero_mes, self.ano_atual)
        
        grid_completo = ft.Column(spacing=2)
        
        # ✅ LINHA 1: DIAS DA SEMANA - no MESMO grid que os dias
        dias_semana_pt = ['S', 'T', 'Q', 'Q', 'S', 'S', 'D']  # Segunda a Domingo
        
        linha_dias_semana = ft.Row(spacing=2)
        for dia_semana in dias_semana_pt:
            celula_dia_semana = ft.Container(
                content=ft.Text(
                    dia_semana, 
                    size=10, 
                    weight=ft.FontWeight.BOLD, 
                    text_align=ft.TextAlign.CENTER,
                    color=ft.colors.BLUE_700
                ),
                width=28,
                height=28,
                bgcolor=ft.colors.BLUE_50,
                border_radius=3,
                alignment=ft.alignment.center
            )
            linha_dias_semana.controls.append(celula_dia_semana)
        
        grid_completo.controls.append(linha_dias_semana)
        
        # ✅ LINHAS 2+: DIAS DO MÊS - no MESMO grid
        for semana in semanas:
            linha_semana = ft.Row(spacing=2)
            
            for dia in semana:
                if dia == 0:
                    # Dia vazio (fora do mês)
                    celula = ft.Container(
                        width=28,
                        height=28,
                        bgcolor=ft.colors.TRANSPARENT
                    )
                else:
                    # Dia do mês
                    data = datetime.date(self.ano_atual, numero_mes, dia)
                    eventos_dia = eventos_mes.get(data, [])
                    
                    celula = self._criar_celula_dia(dia, eventos_dia, data)
                
                linha_semana.controls.append(celula)
            
            grid_completo.controls.append(linha_semana)
        
        return grid_completo
    

    def _abrir_consultar_evento(self, evento):
        """Abrir interface de Consultar Evento com dados da noiva"""
        try:
            print(f"🔍 Buscando dados para: {evento['nome']}")
            
            # Fechar o diálogo de detalhes do dia
            self._fechar_detalhes()
            
            # Buscar dados completos da noiva
            dados_completos = self.data_manager.buscar_dados_noiva(evento['nome'])
            
            if dados_completos:
                print(f"✅ Dados encontrados para: {dados_completos['nome']}")
                self._mostrar_consultar_evento_com_dados(dados_completos)
            else:
                print(f"❌ Nenhum dado encontrado para: {evento['nome']}")
                self._mostrar_mensagem(f"❌ Nenhum dado completo encontrado para {evento['nome']}")
                
        except Exception as e:
            print(f"❌ Erro ao abrir consultar evento: {e}")
            self._mostrar_mensagem(f"❌ Erro ao carregar dados: {str(e)}")

    def _mostrar_consultar_evento_com_dados(self, dados_noiva):
        """Mostrar interface de Consultar Evento com dados preenchidos"""
        try:
            # Importar AppManager para acessar o método de consulta
            from app_manager import AppManager
            
            # Criar conteúdo similar ao do Consultar Evento
            conteudo = self._criar_conteudo_consulta_preenchido(dados_noiva)
            
            dialog_consulta = ft.AlertDialog(
                modal=True,
                title=ft.Row([
                    ft.Text("🔍 CONSULTAR EVENTO", size=18, weight=ft.FontWeight.BOLD, expand=True),
                    ft.IconButton(icon=ft.icons.CLOSE, on_click=lambda e: self._fechar_dialogo_consulta())
                ]),
                content=ft.Container(
                    content=conteudo,
                    width=800,
                    height=600,
                    padding=10
                ),
                actions=[
                    ft.TextButton("Fechar", on_click=lambda e: self._fechar_dialogo_consulta())
                ]
            )
            
            dialog_consulta.open = True
            self.page.dialog = dialog_consulta
            self.page.update()
            self.dialogo_consulta = dialog_consulta
            
        except Exception as e:
            print(f"❌ Erro ao mostrar consultar evento: {e}")
            self._mostrar_mensagem(f"❌ Erro ao abrir consulta: {str(e)}")

    def _criar_conteudo_consulta_preenchido(self, dados_noiva):
        """Criar conteúdo da consulta com dados preenchidos"""
        # Criar campos somente leitura similares ao Consultar Evento
        campos = {
            'nome': ft.TextField(label="Nome da Noiva", value=dados_noiva.get('nome', ''), read_only=True, width=300),
            'data': ft.TextField(label="Data", value=dados_noiva.get('data', ''), read_only=True, width=120),
            'hora': ft.TextField(label="Hora", value=dados_noiva.get('hora', ''), read_only=True, width=100),
            'endereco': ft.TextField(label="Endereço", value=dados_noiva.get('endereco', ''), read_only=True, width=350),
            'cidade': ft.TextField(label="Cidade", value=dados_noiva.get('cidade', ''), read_only=True, width=150),
            'local': ft.TextField(label="Local da Cerimônia", value=dados_noiva.get('local', ''), read_only=True, width=300),
            'formacao': ft.TextField(label="Formação Musical", value=dados_noiva.get('formacao', ''), read_only=True, width=200),
            'rg': ft.TextField(label="RG", value=dados_noiva.get('rg', ''), read_only=True, width=150),
            'cpf': ft.TextField(label="CPF", value=dados_noiva.get('cpf', ''), read_only=True, width=150),
            'telefone': ft.TextField(label="Telefone", value=dados_noiva.get('telefone', ''), read_only=True, width=150),
            'valor_contrato': ft.TextField(label="Valor do Contrato R$", value=f"R$ {float(dados_noiva.get('valor', 0)):.2f}", read_only=True, width=180),
            'valor_pago': ft.TextField(label="Valor Pago R$", value=f"R$ {float(dados_noiva.get('valor_pago', 0)):.2f}", read_only=True, width=180),
        }
        
        # Carregar equipe se disponível
        equipe_container = self._criar_equipe_consulta(dados_noiva.get('id'))
        
        # Carregar responsável pelo contrato se disponível
        responsavel_container = self._criar_responsavel_consulta(dados_noiva.get('id'))
        
        return ft.Column([
            # Ficha da Noiva
            ft.Container(
                content=ft.Column([
                    ft.Text("DADOS DO CASAMENTO", size=14, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700),
                    
                    # Linha 1: Nome, Data, Hora
                    ft.Row([campos['nome'], campos['data'], campos['hora']], spacing=10),
                    
                    # Linha 2: Endereço, Cidade
                    ft.Row([campos['endereco'], campos['cidade']], spacing=10),
                    
                    # Linha 3: Local, Formação
                    ft.Row([campos['local'], campos['formacao']], spacing=10),
                    
                    # Linha 4: RG, CPF, Telefone
                    ft.Row([campos['rg'], campos['cpf'], campos['telefone']], spacing=10),
                    
                    # Linha 5: Valores
                    ft.Row([campos['valor_contrato'], campos['valor_pago']], spacing=10),
                ]),
                padding=15,
                bgcolor=ft.colors.WHITE,
                border=ft.border.all(1, ft.colors.BLUE_100),
                border_radius=10
            ),
            
            # Equipe do Evento
            equipe_container,
            
            # Responsável pelo Contrato
            responsavel_container,
            
        ], scroll=ft.ScrollMode.ADAPTIVE)

    def _criar_equipe_consulta(self, id_casamento):
        """Criar container da equipe para consulta"""
        if not id_casamento:
            return ft.Container(visible=False)
        
        try:
            equipe = self.data_manager.carregar_equipe_casamento(id_casamento)
            
            if equipe.empty:
                conteudo = ft.Column([
                    ft.Text("👥 EQUIPE DO EVENTO", size=14, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700),
                    ft.Text("Nenhum membro na equipe", size=12, color=ft.colors.GREY_600),
                ])
            else:
                membros_lista = ft.Column(spacing=5)
                for _, membro in equipe.iterrows():
                    card_membro = ft.Card(
                        content=ft.Container(
                            content=ft.Column([
                                ft.Text(membro['nome'], size=13, weight=ft.FontWeight.BOLD),
                                ft.Row([
                                    ft.Text(f"🎵 {membro.get('funcao', 'N/I')}", size=11),
                                    ft.Text(f"📞 {membro.get('telefone', 'N/I')}", size=11),
                                    ft.Text(f"💵 R$ {membro.get('cache', 0):.2f}", size=11),
                                ], wrap=True),
                                ft.Text(f"📝 {membro.get('observacoes', 'Sem observações')}", size=10, color=ft.colors.GREY),
                            ], spacing=3),
                            padding=10
                        ),
                        elevation=1
                    )
                    membros_lista.controls.append(card_membro)
                
                conteudo = ft.Column([
                    ft.Text("👥 EQUIPE DO EVENTO", size=14, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700),
                    ft.Text(f"Total: {len(equipe)} membros", size=12, color=ft.colors.GREY),
                    ft.Divider(height=10),
                    membros_lista
                ])
            
            return ft.Container(
                content=conteudo,
                padding=15,
                bgcolor=ft.colors.WHITE,
                border=ft.border.all(1, ft.colors.BLUE_100),
                border_radius=10,
                visible=True
            )
            
        except Exception as e:
            print(f"❌ Erro ao carregar equipe: {e}")
            return ft.Container(visible=False)

    def _criar_responsavel_consulta(self, id_casamento):
        """Criar container do responsável para consulta"""
        if not id_casamento:
            return ft.Container(visible=False)
        
        try:
            responsavel = self.data_manager.carregar_responsavel_contrato(id_casamento)
            
            if not responsavel:
                conteudo = ft.Column([
                    ft.Text("📝 RESPONSÁVEL PELO CONTRATO", size=14, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700),
                    ft.Text("Nenhum contrato gerado para este evento", size=12, color=ft.colors.GREY_600),
                ])
            else:
                conteudo = ft.Column([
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
            
            return ft.Container(
                content=conteudo,
                padding=15,
                bgcolor=ft.colors.WHITE,
                border=ft.border.all(1, ft.colors.BLUE_100),
                border_radius=10,
                visible=True
            )
            
        except Exception as e:
            print(f"❌ Erro ao carregar responsável: {e}")
            return ft.Container(visible=False)
        
    def _fechar_dialogo_consulta(self):
        """Fechar diálogo de consulta"""
        if hasattr(self, 'dialogo_consulta'):
            self.dialogo_consulta.open = False
            self.page.update()

    def _mostrar_mensagem(self, mensagem):
        """Mostrar mensagem simples"""
        dlg = ft.AlertDialog(title=ft.Text(mensagem))
        dlg.open = True
        self.page.dialog = dlg
        self.page.update()