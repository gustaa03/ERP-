"""
Modelos de dados para Módulos Financeiros
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from database.db_connection import get_db

# Classe Fornecedor removida - usar database.models.Supplier em vez disso

class ContaPagar:
    """Modelo para Contas a Pagar"""
    
    @classmethod
    def create(cls, fornecedor_id: int, descricao: str, numero_documento: str,
               data_emissao: str, data_vencimento: str, valor_original: float,
               juros_multa: float = 0, situacao: str = 'em_aberto',
               banco_id: int = None, observacoes: str = None, 
               conta_contabil_id: int = None) -> bool:
        """Cria uma nova conta a pagar"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO contas_pagar (fornecedor_id, descricao, numero_documento,
                                        data_emissao, data_vencimento, valor_original,
                                        juros_multa, situacao, banco_id, observacoes, conta_contabil_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (fornecedor_id, descricao, numero_documento, data_emissao, 
                  data_vencimento, valor_original, juros_multa, situacao,
                  banco_id, observacoes, conta_contabil_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao criar conta a pagar: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def get_all(cls, situacao: str = None) -> List[Dict[str, Any]]:
        """Busca todas as contas a pagar"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            query = """
                SELECT cp.*, f.full_name as fornecedor_nome, b.nome as banco_nome,
                       pc.descricao as conta_contabil_desc
                FROM contas_pagar cp
                LEFT JOIN suppliers f ON cp.fornecedor_id = f.id
                LEFT JOIN bancos b ON cp.banco_id = b.id
                LEFT JOIN plano_contas pc ON cp.conta_contabil_id = pc.id
            """
            params = []
            
            if situacao:
                query += " WHERE cp.situacao = ?"
                params.append(situacao)
            
            query += " ORDER BY cp.data_vencimento DESC"
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar contas a pagar: {e}")
            return []
        finally:
            conn.close()
    
    @classmethod
    def get_by_id(cls, id: int) -> Optional[Dict[str, Any]]:
        """Busca conta a pagar por ID"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT cp.*, f.full_name as fornecedor_nome, b.nome as banco_nome,
                       pc.descricao as conta_contabil_desc
                FROM contas_pagar cp
                LEFT JOIN suppliers f ON cp.fornecedor_id = f.id
                LEFT JOIN bancos b ON cp.banco_id = b.id
                LEFT JOIN plano_contas pc ON cp.conta_contabil_id = pc.id
                WHERE cp.id = ?
            """, (id,))
            result = cursor.fetchone()
            return dict(result) if result else None
        except Exception as e:
            print(f"Erro ao buscar conta a pagar: {e}")
            return None
        finally:
            conn.close()
    
    @classmethod
    def update(cls, id: int, **kwargs) -> bool:
        """Atualiza conta a pagar"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Construir query dinamicamente
            fields = []
            values = []
            for key, value in kwargs.items():
                if value is not None:
                    fields.append(f"{key} = ?")
                    values.append(value)
            
            if not fields:
                return False
            
            values.append(id)
            query = f"UPDATE contas_pagar SET {', '.join(fields)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
            
            cursor.execute(query, values)
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao atualizar conta a pagar: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def delete(cls, id: int) -> bool:
        """Exclui conta a pagar"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("DELETE FROM contas_pagar WHERE id = ?", (id,))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao excluir conta a pagar: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def pagar(cls, id: int, data_pagamento: str, valor_pago: float,
              forma_pagamento: str = None, banco_id: int = None,
              juros_multa: float = 0, observacoes: str = None) -> bool:
        """Registra pagamento de conta"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE contas_pagar 
                SET situacao = 'pago', data_pagamento = ?, valor_pago = ?,
                    forma_pagamento = ?, banco_id = ?, juros_multa = ?,
                    observacoes_pagamento = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (data_pagamento, valor_pago, forma_pagamento, banco_id, 
                  juros_multa, observacoes, id))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao pagar conta: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()

class ContaReceber:
    """Modelo para Contas a Receber"""
    
    @classmethod
    def create(cls, cliente_id: int, descricao: str, numero_nf: str,
               data_emissao: str, data_vencimento: str, valor_original: float,
               desconto_abatimento: float = 0, situacao: str = 'em_aberto',
               banco_id: int = None, observacoes: str = None, 
               conta_contabil_id: int = None) -> bool:
        """Cria uma nova conta a receber"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO contas_receber (cliente_id, descricao, numero_nf,
                                          data_emissao, data_vencimento, valor_original,
                                          desconto_abatimento, situacao, banco_id, observacoes, conta_contabil_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (cliente_id, descricao, numero_nf, data_emissao, 
                  data_vencimento, valor_original, desconto_abatimento, situacao,
                  banco_id, observacoes, conta_contabil_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao criar conta a receber: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def get_all(cls, situacao: str = None) -> List[Dict[str, Any]]:
        """Busca todas as contas a receber"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            query = """
                SELECT cr.*, c.full_name as cliente_nome, b.nome as banco_nome,
                       pc.descricao as conta_contabil_desc
                FROM contas_receber cr
                LEFT JOIN clients c ON cr.cliente_id = c.id
                LEFT JOIN bancos b ON cr.banco_id = b.id
                LEFT JOIN plano_contas pc ON cr.conta_contabil_id = pc.id
            """
            params = []
            
            if situacao:
                query += " WHERE cr.situacao = ?"
                params.append(situacao)
            
            query += " ORDER BY cr.data_vencimento DESC"
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar contas a receber: {e}")
            return []
        finally:
            conn.close()
    
    @classmethod
    def get_by_id(cls, id: int) -> Optional[Dict[str, Any]]:
        """Busca conta a receber por ID"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT cr.*, c.full_name as cliente_nome, b.nome as banco_nome,
                       pc.descricao as conta_contabil_desc
                FROM contas_receber cr
                LEFT JOIN clients c ON cr.cliente_id = c.id
                LEFT JOIN bancos b ON cr.banco_id = b.id
                LEFT JOIN plano_contas pc ON cr.conta_contabil_id = pc.id
                WHERE cr.id = ?
            """, (id,))
            result = cursor.fetchone()
            return dict(result) if result else None
        except Exception as e:
            print(f"Erro ao buscar conta a receber: {e}")
            return None
        finally:
            conn.close()
    
    @classmethod
    def update(cls, id: int, **kwargs) -> bool:
        """Atualiza conta a receber"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Construir query dinamicamente
            fields = []
            values = []
            for key, value in kwargs.items():
                if value is not None:
                    fields.append(f"{key} = ?")
                    values.append(value)
            
            if not fields:
                return False
            
            values.append(id)
            query = f"UPDATE contas_receber SET {', '.join(fields)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
            
            cursor.execute(query, values)
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao atualizar conta a receber: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def delete(cls, id: int) -> bool:
        """Exclui conta a receber"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("DELETE FROM contas_receber WHERE id = ?", (id,))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao excluir conta a receber: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def receber(cls, id: int, data_recebimento: str, valor_recebido: float,
                forma_recebimento: str = None, banco_id: int = None,
                desconto_abatimento: float = 0, observacoes: str = None) -> bool:
        """Registra recebimento de conta"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE contas_receber 
                SET situacao = 'recebido', data_recebimento = ?, valor_recebido = ?,
                    forma_recebimento = ?, banco_id = ?, desconto_abatimento = ?,
                    observacoes_recebimento = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (data_recebimento, valor_recebido, forma_recebimento, banco_id, 
                  desconto_abatimento, observacoes, id))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao receber conta: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()


class BaixaTitulo:
    """Modelo para Baixa de Títulos"""
    
    @classmethod
    def create(cls, titulo_id: int, tipo_titulo: str, data_baixa: str,
               valor_baixa: float, banco_id: int, forma_pagamento: str,
               juros_multa: float = 0, desconto: float = 0,
               usuario_id: int = None, observacoes: str = None) -> bool:
        """Cria uma nova baixa de título"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO baixa_titulos (titulo_id, tipo_titulo, data_baixa, valor_baixa,
                                         banco_id, forma_pagamento, juros_multa, desconto,
                                         usuario_id, observacoes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (titulo_id, tipo_titulo, data_baixa, valor_baixa, banco_id,
                  forma_pagamento, juros_multa, desconto, usuario_id, observacoes))
            conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao criar baixa de título: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def get_all(cls, tipo_titulo: str = None) -> List[Dict[str, Any]]:
        """Busca todas as baixas de título"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            query = """
                SELECT bt.*, b.nome as banco_nome, u.username as usuario_nome
                FROM baixa_titulos bt
                LEFT JOIN bancos b ON bt.banco_id = b.id
                LEFT JOIN users u ON bt.usuario_id = u.id
            """
            params = []
            
            if tipo_titulo:
                query += " WHERE bt.tipo_titulo = ?"
                params.append(tipo_titulo)
            
            query += " ORDER BY bt.data_baixa DESC"
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar baixas de título: {e}")
            return []
        finally:
            conn.close()
    
    @classmethod
    def get_by_titulo(cls, titulo_id: int, tipo_titulo: str) -> List[Dict[str, Any]]:
        """Busca baixas por título"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT bt.*, b.nome as banco_nome, u.username as usuario_nome
                FROM baixa_titulos bt
                LEFT JOIN bancos b ON bt.banco_id = b.id
                LEFT JOIN users u ON bt.usuario_id = u.id
                WHERE bt.titulo_id = ? AND bt.tipo_titulo = ?
                ORDER BY bt.data_baixa DESC
            """, (titulo_id, tipo_titulo))
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar baixas por título: {e}")
            return []
        finally:
            conn.close()
    
    @classmethod
    def delete(cls, id: int) -> bool:
        """Exclui baixa de título e reverte status da conta"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Primeiro, buscar informações da baixa antes de excluir
            cursor.execute("""
                SELECT titulo_id, tipo_titulo FROM baixa_titulos WHERE id = ?
            """, (id,))
            baixa_info = cursor.fetchone()
            
            if not baixa_info:
                return False
            
            titulo_id = baixa_info['titulo_id']
            tipo_titulo = baixa_info['tipo_titulo']
            
            # Excluir movimento bancário correspondente (se existir)
            cursor.execute("""
                DELETE FROM conciliacao_bancaria 
                WHERE documento = ? AND descricao LIKE ?
            """, (f"Título {titulo_id}", f"%Título {titulo_id}%"))
            
            # Excluir a baixa
            cursor.execute("DELETE FROM baixa_titulos WHERE id = ?", (id,))
            
            # Reverter status da conta para permitir nova baixa
            if tipo_titulo == 'pagar':
                cursor.execute("""
                    UPDATE contas_pagar 
                    SET situacao = 'pendente', 
                        data_pagamento = NULL, 
                        valor_pago = NULL,
                        forma_pagamento = NULL,
                        banco_id = NULL,
                        juros_multa = 0,
                        observacoes_pagamento = NULL,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (titulo_id,))
            elif tipo_titulo == 'receber':
                cursor.execute("""
                    UPDATE contas_receber 
                    SET situacao = 'pendente',
                        data_recebimento = NULL,
                        valor_recebido = NULL,
                        forma_recebimento = NULL,
                        banco_id = NULL,
                        desconto_abatimento = 0,
                        observacoes_recebimento = NULL,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (titulo_id,))
            
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao excluir baixa de título: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()

class ConciliacaoBancaria:
    """Modelo para Conciliação Bancária (movido de contabilidade_models.py)"""
    
    @classmethod
    def create(cls, banco_id: int, data_movimento: str, descricao: str, valor: float, 
               tipo: str, documento: str = None, observacoes: str = None) -> bool:
        """Cria um novo movimento de conciliação"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO conciliacao_bancaria 
                (banco_id, data_movimento, descricao, valor, tipo, documento, observacoes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (banco_id, data_movimento, descricao, valor, tipo, documento, observacoes))
            conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao criar movimento: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def get_by_banco(cls, banco_id: int, data_inicio: str = None, data_fim: str = None) -> List[Dict[str, Any]]:
        """Busca movimentos por banco"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            query = """
                SELECT c.*, b.nome as banco_nome
                FROM conciliacao_bancaria c
                JOIN bancos b ON c.banco_id = b.id
                WHERE c.banco_id = ?
            """
            params = [banco_id]
            
            if data_inicio:
                query += " AND c.data_movimento >= ?"
                params.append(data_inicio)
            
            if data_fim:
                query += " AND c.data_movimento <= ?"
                params.append(data_fim)
            
            query += " ORDER BY c.data_movimento DESC"
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar movimentos: {e}")
            return []
        finally:
            conn.close()
    
    @classmethod
    def get_saldo_banco(cls, banco_id: int) -> float:
        """Calcula saldo atual do banco baseado nas baixas de títulos (movimentações reais)"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Buscar saldo inicial
            cursor.execute("SELECT saldo_inicial FROM bancos WHERE id = ?", (banco_id,))
            banco = cursor.fetchone()
            saldo_inicial = banco['saldo_inicial'] if banco else 0
            
            # Calcular todas as baixas de títulos (entradas e saídas)
            cursor.execute("""
                SELECT 
                    SUM(CASE WHEN tipo_titulo = 'receber' THEN valor_baixa ELSE 0 END) as entradas,
                    SUM(CASE WHEN tipo_titulo = 'pagar' THEN valor_baixa ELSE 0 END) as saidas
                FROM baixa_titulos 
                WHERE banco_id = ?
            """, (banco_id,))
            
            result = cursor.fetchone()
            entradas = result['entradas'] or 0
            saidas = result['saidas'] or 0
            
            return saldo_inicial + entradas - saidas
        except Exception as e:
            print(f"Erro ao calcular saldo: {e}")
            return 0
        finally:
            conn.close()
    
    @classmethod
    def get_detalhamento_saldo_banco(cls, banco_id: int) -> dict:
        """Retorna detalhamento do saldo bancário atual (baseado em movimentações reais)"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Buscar saldo inicial
            cursor.execute("SELECT saldo_inicial FROM bancos WHERE id = ?", (banco_id,))
            banco = cursor.fetchone()
            saldo_inicial = banco['saldo_inicial'] if banco else 0
            
            # Calcular baixas (movimentações reais)
            cursor.execute("""
                SELECT 
                    SUM(CASE WHEN tipo_titulo = 'receber' THEN valor_baixa ELSE 0 END) as entradas_reais,
                    SUM(CASE WHEN tipo_titulo = 'pagar' THEN valor_baixa ELSE 0 END) as saidas_reais
                FROM baixa_titulos 
                WHERE banco_id = ?
            """, (banco_id,))
            
            result = cursor.fetchone()
            entradas_reais = result['entradas_reais'] or 0
            saidas_reais = result['saidas_reais'] or 0
            
            # Calcular saldo atual
            saldo_atual = saldo_inicial + entradas_reais - saidas_reais
            
            return {
                'saldo_inicial': saldo_inicial,
                'entradas_reais': entradas_reais,
                'saidas_reais': saidas_reais,
                'saldo_atual': saldo_atual
            }
            
        except Exception as e:
            print(f"Erro ao calcular detalhamento do saldo: {e}")
            return {
                'saldo_inicial': 0,
                'entradas_reais': 0,
                'saidas_reais': 0,
                'saldo_atual': 0
            }
        finally:
            conn.close()
    
    @classmethod
    def conciliar(cls, id: int) -> bool:
        """Marca movimento como conciliado"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE conciliacao_bancaria 
                SET status = 'conciliado', updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (id,))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao conciliar movimento: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
