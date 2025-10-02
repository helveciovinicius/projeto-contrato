# data_manager.py
import sqlite3
import pandas as pd
import datetime
from datetime import datetime as dt

class DataManager:
    def __init__(self):
        self.arquivo_db = "casamentos.db"
        self.criar_tabelas()
    
    def criar_tabelas(self):
        """Criar todas as tabelas necessárias"""
        self._criar_tabela_casamentos()
        self._criar_tabela_equipe()
        self._criar_tabela_membros_salvos()
        self._criar_tabela_responsavel_contrato()
    
    def _criar_tabela_casamentos(self):
        """Criar tabela de casamentos se não existir"""
        conn = sqlite3.connect(self.arquivo_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS casamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                data TEXT,
                data_original TEXT,
                status TEXT DEFAULT 'ativo',
                local TEXT,
                hora TEXT,
                formacao TEXT,
                valor REAL,
                valor_pago REAL,
                rg TEXT,
                cpf TEXT,
                endereco TEXT,
                telefone TEXT,
                cidade TEXT,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Verificar e adicionar colunas se não existirem
        try:
            cursor.execute("ALTER TABLE casamentos ADD COLUMN data_original TEXT")
            print("✅ Coluna 'data_original' adicionada")
        except sqlite3.OperationalError:
            pass  # Coluna já existe
        
        try:
            cursor.execute("ALTER TABLE casamentos ADD COLUMN status TEXT DEFAULT 'ativo'")
            print("✅ Coluna 'status' adicionada")
        except sqlite3.OperationalError:
            pass  # Coluna já existe
        
        conn.commit()
        conn.close()
        print("✅ Tabela 'casamentos' verificada/criada")
    
    def _criar_tabela_equipe(self):
        """Criar tabela para gerenciar equipe dos casamentos"""
        conn = sqlite3.connect(self.arquivo_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS equipe_casamento (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_casamento INTEGER NOT NULL,
                nome TEXT NOT NULL,
                funcao TEXT,
                telefone TEXT,
                cache REAL DEFAULT 0,
                observacoes TEXT,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (id_casamento) REFERENCES casamentos (id)
            )
        ''')
        conn.commit()
        conn.close()
        print("✅ Tabela 'equipe_casamento' verificada/criada")
    
    def _criar_tabela_membros_salvos(self):
        """Criar tabela para membros salvos (reutilizáveis)"""
        conn = sqlite3.connect(self.arquivo_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS membros_salvos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                funcao TEXT,
                telefone TEXT,
                cache_padrao REAL DEFAULT 0,
                observacoes TEXT,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()
        print("✅ Tabela 'membros_salvos' verificada/criada")
    
    def _criar_tabela_responsavel_contrato(self):
        """Criar tabela para responsável do contrato"""
        conn = sqlite3.connect(self.arquivo_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS responsavel_contrato (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_casamento INTEGER NOT NULL,
                contratado_nome TEXT NOT NULL,
                contratado_selecionado TEXT NOT NULL,
                incluir_som BOOLEAN DEFAULT FALSE,
                incluir_lanche BOOLEAN DEFAULT FALSE,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (id_casamento) REFERENCES casamentos (id)
            )
        ''')
        conn.commit()
        conn.close()
        print("✅ Tabela 'responsavel_contrato' verificada/criada")
    
    def carregar_dados(self):
        """Carregar todos os dados do SQLite"""
        try:
            conn = sqlite3.connect(self.arquivo_db)
            query = "SELECT * FROM casamentos ORDER BY data ASC"
            df = pd.read_sql_query(query, conn)
            conn.close()
            
            # Converter data para datetime
            if 'data' in df.columns and not df.empty:
                df['data'] = pd.to_datetime(df['data'], format='%d/%m/%Y', errors='coerce')
                if df['data'].isna().any():
                    df['data'] = pd.to_datetime(df['data'], errors='coerce', dayfirst=True)
            
            print(f"✅ Dados carregados: {len(df)} registros")
            return df
            
        except Exception as e:
            print(f"❌ Erro ao carregar dados: {e}")
            return pd.DataFrame()
    
    def carregar_dados_com_status(self):
        """Carregar dados incluindo informações de status"""
        df = self.carregar_dados()
        
        if not df.empty:
            # Garantir que as colunas de status existam
            if 'status' not in df.columns:
                df['status'] = 'ativo'
            if 'data_original' not in df.columns:
                df['data_original'] = None
                
        return df
    
    def salvar_dados(self, dados):
        """Salvar novo registro no SQLite"""
        try:
            conn = sqlite3.connect(self.arquivo_db)
            cursor = conn.cursor()
            
            # Definir status e data original para novos registros
            status = dados.get('status', 'ativo')
            data_original = dados.get('data_original', dados.get('data', ''))
            
            query = '''
            INSERT INTO casamentos 
            (nome, data, data_original, status, local, hora, formacao, valor, valor_pago, rg, cpf, endereco, telefone, cidade)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
            
            cursor.execute(query, (
                dados.get('nome', ''),
                dados.get('data', ''),
                data_original,
                status,
                dados.get('local', ''),
                dados.get('hora', ''),
                dados.get('formacao', ''),
                float(dados.get('valor', 0)),
                float(dados.get('valor_pago', 0)),
                dados.get('rg', ''),
                dados.get('cpf', ''),
                dados.get('endereco', ''),
                dados.get('telefone', ''),
                dados.get('cidade', '')
            ))
            
            # Obter o ID do registro inserido
            id_inserido = cursor.lastrowid
            
            conn.commit()
            conn.close()
            print(f"✅ Dados salvos com sucesso no SQLite! ID: {id_inserido}")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao salvar dados: {e}")
            return False
    
    def _formatar_data_para_exibicao(self, data):
        """Converter data para formato dd/mm/aaaa para exibição"""
        if pd.isna(data) or data is None:
            return ""
        
        try:
            if hasattr(data, 'strftime'):
                return data.strftime('%d/%m/%Y')
            else:
                data_dt = pd.to_datetime(data, errors='coerce')
                if pd.notna(data_dt):
                    return data_dt.strftime('%d/%m/%Y')
                return str(data)
        except:
            return str(data)
    
    def carregar_noivas_para_dropdown(self):
        """Carregar noivas para o dropdown ordenadas por data (mais antigas primeiro)"""
        import flet as ft
        df = self.carregar_dados_com_status()
        
        opcoes = []
        
        if not df.empty and 'data' in df.columns:
            # Garantir que a coluna de data está no formato correto
            df_copy = df.copy()
            df_copy['data'] = pd.to_datetime(df_copy['data'], errors='coerce')
            df_copy = df_copy.dropna(subset=['data'])
            
            # ✅ ORDENAR POR DATA (CRESCENTE - MAIS ANTIGAS PRIMEIRO)
            df_ordenado = df_copy.sort_values('data', ascending=True)
            
            for _, row in df_ordenado.iterrows():
                nome = row.get('nome', '')
                data = row.get('data', '')
                id_noiva = row.get('id', '')
                status = row.get('status', 'ativo')
                
                data_formatada = self._formatar_data_para_exibicao(data)
                
                # Adicionar indicador de status no dropdown
                if status == 'cancelado':
                    texto_opcao = f"❌ {data_formatada} - {nome} (CANCELADO)"
                elif status == 'alterado':
                    texto_opcao = f"📅 {data_formatada} - {nome} (REMARCADO)"
                else:
                    texto_opcao = f"{data_formatada} - {nome}"
                
                opcoes.append(ft.dropdown.Option(
                    key=texto_opcao, 
                    text=texto_opcao,
                    data=id_noiva
                ))
        
        print(f"✅ Opções carregadas no dropdown: {len(opcoes)} (ordenadas por data)")
        return opcoes
    
    def buscar_dados_por_id(self, id_noiva):
        """Buscar dados por ID com verificação robusta"""
        try:
            print(f"🔍 Buscando dados por ID: {id_noiva}")
            
            if not id_noiva:
                print("❌ ID vazio fornecido")
                return None
            
            conn = sqlite3.connect(self.arquivo_db)
            cursor = conn.cursor()
            
            # Verificar se a tabela existe
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='casamentos'")
            if not cursor.fetchone():
                print("❌ Tabela 'casamentos' não existe!")
                conn.close()
                return None
            
            # Buscar o registro
            cursor.execute("SELECT * FROM casamentos WHERE id = ?", (int(id_noiva),))
            resultado = cursor.fetchone()
            conn.close()
            
            if resultado:
                # Converter para dicionário
                colunas = [desc[0] for desc in cursor.description]
                dados = dict(zip(colunas, resultado))
                print(f"✅ Dados encontrados para ID {id_noiva}: {dados['nome']}")
                return self._formatar_dados_linha(dados)
            else:
                print(f"❌ Nenhum registro encontrado para ID {id_noiva}")
                return None
                
        except Exception as e:
            print(f"❌ Erro ao buscar por ID {id_noiva}: {e}")
            return None
    
    def buscar_dados_noiva(self, nome_noiva):
        """Buscar dados por nome com busca flexível"""
        df = self.carregar_dados_com_status()
        
        if df.empty:
            print("❌ Nenhum dado encontrado no banco")
            return None
        
        # ✅ REMOVER INDICADORES DE STATUS DO NOME PARA BUSCA
        nome_limpo = nome_noiva
        if "(CANCELADO)" in nome_limpo:
            nome_limpo = nome_limpo.replace("(CANCELADO)", "").strip()
        elif "(DATA ALTERADA)" in nome_limpo:
            nome_limpo = nome_limpo.replace("(DATA ALTERADA)", "").strip()
        
        print(f"🔍 Buscando por: '{nome_limpo}' (original: '{nome_noiva}')")
        
        # Tentar busca exata primeiro
        mask_exata = df["nome"].str.upper().str.strip() == nome_limpo.upper().strip()
        linhas_exatas = df[mask_exata]
        
        if len(linhas_exatas) == 1:
            print(f"✅ Encontrado por busca exata: {nome_limpo}")
            return self._formatar_dados_linha(linhas_exatas.iloc[0])
        elif len(linhas_exatas) > 1:
            print(f"✅ Encontradas {len(linhas_exatas)} ocorrências exatas para {nome_limpo}")
            return self._formatar_dados_linha(linhas_exatas.iloc[0])
        
        # Tentar busca parcial
        mask_parcial = df["nome"].str.upper().str.contains(nome_limpo.upper(), na=False, regex=False)
        linhas_parciais = df[mask_parcial]
        
        if not linhas_parciais.empty:
            print(f"✅ Encontrado por busca parcial: {len(linhas_parciais)} resultados para {nome_limpo}")
            return self._formatar_dados_linha(linhas_parciais.iloc[0])
        
        print(f"❌ Nenhum dado encontrado para: {nome_limpo}")
        return None
    
    def carregar_eventos_futuros(self):
        """Carregar eventos futuros para o calendário (apenas ativos)"""
        df = self.carregar_dados_com_status()
        hoje = datetime.date.today()
        
        print(f"📅 Carregando eventos futuros - Hoje: {hoje}")
        print(f"📊 Total de registros no banco: {len(df)}")
        
        if not df.empty and 'data' in df.columns:
            # Filtrar apenas eventos ativos
            if 'status' in df.columns:
                df = df[df['status'] != 'cancelado']
                print(f"📋 Eventos ativos após filtro: {len(df)}")
            
            df = df.dropna(subset=['data'])
            print(f"📋 Registros com data válida: {len(df)}")
            
            # Converter datas
            df['data'] = pd.to_datetime(df['data'], errors='coerce')
            df = df.dropna(subset=['data'])
            print(f"📋 Registros após conversão de data: {len(df)}")
            
            # Filtrar eventos futuros
            eventos_futuros = df[df['data'].dt.date >= hoje]
            print(f"🎯 Eventos futuros encontrados: {len(eventos_futuros)}")
            
            if not eventos_futuros.empty:
                print("📝 Primeiros eventos futuros:")
                for i, (_, evento) in enumerate(eventos_futuros.head().iterrows()):
                    status = evento.get('status', 'ativo')
                    print(f"  {i+1}. {evento['nome']} - {evento['data'].strftime('%d/%m/%Y')} [{status}]")
            
            return eventos_futuros
        
        print("❌ Nenhum evento futuro encontrado ou dados inválidos")
        return pd.DataFrame()
    
    def _formatar_dados_linha(self, linha):
        """Formatar dados de uma linha para exibição incluindo status"""
        return {
            'id': linha.get('id', ''),
            'nome': str(linha["nome"]) if pd.notna(linha["nome"]) else "",
            'data': self._formatar_data_para_exibicao(linha["data"]) if 'data' in linha else "",
            'data_original': self._formatar_data_para_exibicao(linha.get("data_original")) if 'data_original' in linha else "",
            'status': str(linha["status"]) if 'status' in linha and pd.notna(linha["status"]) else "ativo",
            'local': str(linha["local"]) if 'local' in linha and pd.notna(linha["local"]) else "",
            'hora': self._formatar_hora(linha["hora"]) if 'hora' in linha else "",
            'formacao': str(linha["formacao"]) if 'formacao' in linha and pd.notna(linha["formacao"]) else "",
            'valor': float(linha["valor"]) if 'valor' in linha and pd.notna(linha["valor"]) else 0,
            'valor_pago': float(linha["valor_pago"]) if 'valor_pago' in linha and pd.notna(linha["valor_pago"]) else 0,
            'endereco': str(linha["endereco"]) if 'endereco' in linha and pd.notna(linha["endereco"]) else "",
            'rg': str(linha["rg"]) if 'rg' in linha and pd.notna(linha["rg"]) else "",
            'cpf': str(linha["cpf"]) if 'cpf' in linha and pd.notna(linha["cpf"]) else "",
            'telefone': str(linha["telefone"]) if 'telefone' in linha and pd.notna(linha["telefone"]) else "",
            'cidade': str(linha["cidade"]) if 'cidade' in linha and pd.notna(linha["cidade"]) else ""
        }
    
    def _formatar_hora(self, hora):
        """Formatar hora para exibição"""
        if pd.notna(hora):
            if hasattr(hora, 'strftime'):
                return hora.strftime('%H:%M')
            elif isinstance(hora, str):
                try:
                    if ':' in hora:
                        return hora
                    elif len(hora) == 4:
                        return f"{hora[:2]}:{hora[2:]}"
                except:
                    pass
                return hora
        return ""
    
    # MÉTODOS PARA GERENCIAR STATUS DE CASAMENTOS
    def cancelar_casamento(self, id_casamento, motivo=""):
        """Cancelar casamento (mudar status para 'cancelado')"""
        try:
            print(f"🔍 Tentando cancelar casamento ID: {id_casamento}")
            
            conn = sqlite3.connect(self.arquivo_db)
            cursor = conn.cursor()
            
            # Verificar se o casamento existe
            cursor.execute('SELECT id FROM casamentos WHERE id = ?', (id_casamento,))
            if not cursor.fetchone():
                print(f"❌ Casamento com ID {id_casamento} não encontrado")
                conn.close()
                return False
            
            cursor.execute('''
                UPDATE casamentos 
                SET status = 'cancelado'
                WHERE id = ?
            ''', (id_casamento,))
            
            conn.commit()
            conn.close()
            print(f"✅ Casamento {id_casamento} cancelado")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao cancelar casamento: {e}")
            return False
    
    def alterar_data_casamento(self, id_casamento, nova_data, motivo=""):
        """Alterar data do casamento mantendo a data original"""
        try:
            print(f"🔍 DEBUG: Tentando alterar data do casamento ID: {id_casamento}")
            
            conn = sqlite3.connect(self.arquivo_db)
            cursor = conn.cursor()
            
            # ✅ PRIMEIRO: Verificar se o ID existe na tabela
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='casamentos'")
            tabela_existe = cursor.fetchone()
            
            if not tabela_existe:
                print("❌ Tabela 'casamentos' não existe!")
                conn.close()
                return False
            
            # ✅ SEGUNDO: Listar todos os IDs disponíveis para debug
            cursor.execute("SELECT id, nome FROM casamentos ORDER BY id")
            todos_casamentos = cursor.fetchall()
            print(f"📋 IDs disponíveis no banco: {todos_casamentos}")
            
            # ✅ TERCEIRO: Buscar o casamento específico
            cursor.execute('SELECT id, data, data_original FROM casamentos WHERE id = ?', (id_casamento,))
            resultado = cursor.fetchone()
            
            if not resultado:
                print(f"❌ Casamento com ID {id_casamento} não encontrado!")
                print(f"📊 IDs disponíveis: {[row[0] for row in todos_casamentos]}")
                conn.close()
                return False
            
            id_encontrado, data_atual, data_original = resultado
            print(f"✅ Casamento encontrado: ID {id_encontrado}, Data atual: {data_atual}")
            
            # Se não tem data_original, usar a data atual como original
            if not data_original:
                data_original = data_atual
                print(f"📝 Definindo data original como: {data_original}")
            
            # Atualizar data e status
            cursor.execute('''
                UPDATE casamentos 
                SET data = ?, data_original = ?, status = 'alterado'
                WHERE id = ?
            ''', (nova_data, data_original, id_casamento))
            
            conn.commit()
            
            # ✅ VERIFICAR se a atualização foi bem-sucedida
            cursor.execute('SELECT data, status FROM casamentos WHERE id = ?', (id_casamento,))
            resultado_atualizado = cursor.fetchone()
            
            conn.close()
            
            if resultado_atualizado:
                nova_data_db, novo_status = resultado_atualizado
                print(f"✅ Data alterada com sucesso: {data_atual} -> {nova_data_db}")
                print(f"✅ Status atualizado para: {novo_status}")
                return True
            else:
                print("❌ Falha na verificação pós-atualização")
                return False
            
        except Exception as e:
            print(f"❌ Erro ao alterar data do casamento: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def reativar_casamento(self, id_casamento):
        """Reativar casamento cancelado"""
        try:
            print(f"🔍 Tentando reativar casamento ID: {id_casamento}")
            
            conn = sqlite3.connect(self.arquivo_db)
            cursor = conn.cursor()
            
            # Verificar se o casamento existe
            cursor.execute('SELECT id FROM casamentos WHERE id = ?', (id_casamento,))
            if not cursor.fetchone():
                print(f"❌ Casamento com ID {id_casamento} não encontrado")
                conn.close()
                return False
            
            cursor.execute('''
                UPDATE casamentos 
                SET status = 'ativo'
                WHERE id = ?
            ''', (id_casamento,))
            
            conn.commit()
            conn.close()
            print(f"✅ Casamento {id_casamento} reativado")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao reativar casamento: {e}")
            return False
    
    def obter_historico_alteracoes(self, id_casamento):
        """Obter histórico de alterações do casamento"""
        try:
            conn = sqlite3.connect(self.arquivo_db)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT data, data_original, status, criado_em 
                FROM casamentos 
                WHERE id = ?
            ''', (id_casamento,))
            
            resultado = cursor.fetchone()
            conn.close()
            
            if resultado:
                return {
                    'data_atual': resultado[0],
                    'data_original': resultado[1],
                    'status': resultado[2],
                    'criado_em': resultado[3]
                }
            return None
            
        except Exception as e:
            print(f"❌ Erro ao obter histórico: {e}")
            return None
    
    # MÉTODOS PARA GERENCIAR EQUIPE
    def carregar_equipe_casamento(self, id_casamento):
        """Carregar equipe de um casamento específico"""
        try:
            conn = sqlite3.connect(self.arquivo_db)
            query = "SELECT * FROM equipe_casamento WHERE id_casamento = ? ORDER BY nome"
            df = pd.read_sql_query(query, conn, params=[id_casamento])
            conn.close()
            return df
        except Exception as e:
            print(f"❌ Erro ao carregar equipe: {e}")
            return pd.DataFrame()
    
    def salvar_membro_equipe(self, id_casamento, dados_membro):
        """Salvar/editar membro da equipe"""
        try:
            conn = sqlite3.connect(self.arquivo_db)
            cursor = conn.cursor()
            
            if 'id' in dados_membro and dados_membro['id']:
                # Edição
                query = '''
                UPDATE equipe_casamento 
                SET nome=?, funcao=?, telefone=?, cache=?, observacoes=?
                WHERE id=? AND id_casamento=?
                '''
                cursor.execute(query, (
                    dados_membro['nome'], dados_membro['funcao'], dados_membro['telefone'],
                    dados_membro['cache'], dados_membro.get('observacoes', ''), 
                    dados_membro['id'], id_casamento
                ))
            else:
                # Inserção
                query = '''
                INSERT INTO equipe_casamento 
                (id_casamento, nome, funcao, telefone, cache, observacoes)
                VALUES (?, ?, ?, ?, ?, ?)
                '''
                cursor.execute(query, (
                    id_casamento, dados_membro['nome'], dados_membro['funcao'],
                    dados_membro['telefone'], dados_membro['cache'], dados_membro.get('observacoes', '')
                ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"❌ Erro ao salvar membro da equipe: {e}")
            return False
    
    def remover_membro_equipe(self, id_membro, id_casamento):
        """Remover membro da equipe"""
        try:
            conn = sqlite3.connect(self.arquivo_db)
            cursor = conn.cursor()
            
            query = "DELETE FROM equipe_casamento WHERE id=? AND id_casamento=?"
            cursor.execute(query, (id_membro, id_casamento))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"❌ Erro ao remover membro da equipe: {e}")
            return False
    
    # MÉTODOS PARA MEMBROS SALVOS (REUTILIZÁVEIS)
    def carregar_membros_salvos(self):
        """Carregar todos os membros salvos"""
        try:
            conn = sqlite3.connect(self.arquivo_db)
            query = "SELECT * FROM membros_salvos ORDER BY nome"
            df = pd.read_sql_query(query, conn)
            conn.close()
            return df
        except Exception as e:
            print(f"❌ Erro ao carregar membros salvos: {e}")
            return pd.DataFrame()
    
    def salvar_membro_permanente(self, dados_membro):
        """Salvar membro na lista de membros salvos"""
        try:
            conn = sqlite3.connect(self.arquivo_db)
            cursor = conn.cursor()
            
            if 'id' in dados_membro and dados_membro['id']:
                # Edição
                query = '''
                UPDATE membros_salvos 
                SET nome=?, funcao=?, telefone=?, cache_padrao=?, observacoes=?
                WHERE id=?
                '''
                cursor.execute(query, (
                    dados_membro['nome'], dados_membro['funcao'], dados_membro['telefone'],
                    dados_membro.get('cache_padrao', 0), dados_membro.get('observacoes', ''), 
                    dados_membro['id']
                ))
            else:
                # Inserção
                query = '''
                INSERT INTO membros_salvos 
                (nome, funcao, telefone, cache_padrao, observacoes)
                VALUES (?, ?, ?, ?, ?)
                '''
                cursor.execute(query, (
                    dados_membro['nome'], dados_membro['funcao'],
                    dados_membro['telefone'], dados_membro.get('cache_padrao', 0), 
                    dados_membro.get('observacoes', '')
                ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"❌ Erro ao salvar membro permanente: {e}")
            return False
    
    def remover_membro_salvo(self, id_membro):
        """Remover membro da lista de membros salvos"""
        try:
            conn = sqlite3.connect(self.arquivo_db)
            cursor = conn.cursor()
            
            query = "DELETE FROM membros_salvos WHERE id=?"
            cursor.execute(query, (id_membro,))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"❌ Erro ao remover membro salvo: {e}")
            return False
    
    # MÉTODOS PARA RESPONSÁVEL DO CONTRATO
    def salvar_responsavel_contrato(self, id_casamento, dados_responsavel):
        """Salvar informações do responsável pelo contrato"""
        try:
            conn = sqlite3.connect(self.arquivo_db)
            cursor = conn.cursor()
            
            # Verificar se já existe registro para este casamento
            cursor.execute('''
                SELECT id FROM responsavel_contrato WHERE id_casamento = ?
            ''', (id_casamento,))
            
            resultado = cursor.fetchone()
            
            if resultado:
                # Atualizar
                cursor.execute('''
                    UPDATE responsavel_contrato 
                    SET contratado_nome=?, contratado_selecionado=?, incluir_som=?, incluir_lanche=?
                    WHERE id_casamento=?
                ''', (
                    dados_responsavel['contratado_nome'],
                    dados_responsavel['contratado_selecionado'],
                    dados_responsavel.get('incluir_som', False),
                    dados_responsavel.get('incluir_lanche', False),
                    id_casamento
                ))
            else:
                # Inserir novo
                cursor.execute('''
                    INSERT INTO responsavel_contrato 
                    (id_casamento, contratado_nome, contratado_selecionado, incluir_som, incluir_lanche)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    id_casamento,
                    dados_responsavel['contratado_nome'],
                    dados_responsavel['contratado_selecionado'],
                    dados_responsavel.get('incluir_som', False),
                    dados_responsavel.get('incluir_lanche', False)
                ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"❌ Erro ao salvar responsável do contrato: {e}")
            return False

    def carregar_responsavel_contrato(self, id_casamento):
        """Carregar informações do responsável pelo contrato"""
        try:
            conn = sqlite3.connect(self.arquivo_db)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM responsavel_contrato WHERE id_casamento = ?
            ''', (id_casamento,))
            
            resultado = cursor.fetchone()
            conn.close()
            
            if resultado:
                return {
                    'id': resultado[0],
                    'id_casamento': resultado[1],
                    'contratado_nome': resultado[2],
                    'contratado_selecionado': resultado[3],
                    'incluir_som': bool(resultado[4]),
                    'incluir_lanche': bool(resultado[5]),
                    'criado_em': resultado[6]
                }
            return None
            
        except Exception as e:
            print(f"❌ Erro ao carregar responsável do contrato: {e}")
            return None
    
    # MÉTODOS DE DIAGNÓSTICO E DEBUG
    def listar_todos_casamentos(self):
        """Listar todos os casamentos para debug"""
        try:
            conn = sqlite3.connect(self.arquivo_db)
            cursor = conn.cursor()
            
            cursor.execute("SELECT id, nome, data, status FROM casamentos ORDER BY id")
            resultados = cursor.fetchall()
            conn.close()
            
            print("📋 TODOS OS CASAMENTOS NO BANCO:")
            for id_casamento, nome, data, status in resultados:
                print(f"   ID {id_casamento}: {nome} - {data} [{status}]")
            
            return resultados
        except Exception as e:
            print(f"❌ Erro ao listar casamentos: {e}")
            return []
    
    def verificar_estrutura_banco(self):
        """Verificar estrutura do banco de dados"""
        try:
            conn = sqlite3.connect(self.arquivo_db)
            cursor = conn.cursor()
            
            print("🔍 ESTRUTURA DO BANCO DE DADOS:")
            
            # Listar todas as tabelas
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tabelas = cursor.fetchall()
            print(f"📊 Tabelas: {[t[0] for t in tabelas]}")
            
            # Para cada tabela, mostrar colunas
            for tabela in tabelas:
                cursor.execute(f"PRAGMA table_info({tabela[0]})")
                colunas = cursor.fetchall()
                print(f"   {tabela[0]}: {[c[1] for c in colunas]}")
            
            conn.close()
            return True
        except Exception as e:
            print(f"❌ Erro ao verificar estrutura: {e}")
            return False