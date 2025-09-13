"""
Modelos de dados para Contabilidade
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from database.db_connection import get_db

class PlanoContas:
    """Modelo para Plano de Contas"""
    
    @classmethod
    def create(cls, codigo: str, descricao: str, tipo: str, natureza: str, nivel: int = 1, conta_pai_id: int = None) -> bool:
        """Cria uma nova conta no plano de contas"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO plano_contas (codigo, descricao, tipo, natureza, nivel, conta_pai_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (codigo, descricao, tipo, natureza, nivel, conta_pai_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao criar conta: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def get_all(cls) -> List[Dict[str, Any]]:
        """Busca todas as contas"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM plano_contas 
                WHERE ativo = 1 
                ORDER BY codigo
            """)
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar contas: {e}")
            return []
        finally:
            conn.close()
    
    @classmethod
    def get_by_tipo(cls, tipo: str) -> List[Dict[str, Any]]:
        """Busca contas por tipo"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM plano_contas 
                WHERE tipo = ? AND ativo = 1 
                ORDER BY codigo
            """, (tipo,))
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar contas por tipo: {e}")
            return []
        finally:
            conn.close()
    
    @classmethod
    def get_by_id(cls, id: int) -> Optional[Dict[str, Any]]:
        """Busca conta por ID"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM plano_contas WHERE id = ?", (id,))
            result = cursor.fetchone()
            return dict(result) if result else None
        except Exception as e:
            print(f"Erro ao buscar conta: {e}")
            return None
        finally:
            conn.close()
    
    @classmethod
    def update(cls, id: int, codigo: str, descricao: str, tipo: str, natureza: str) -> bool:
        """Atualiza uma conta"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE plano_contas 
                SET codigo = ?, descricao = ?, tipo = ?, natureza = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (codigo, descricao, tipo, natureza, id))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao atualizar conta: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def delete(cls, id: int) -> bool:
        """Desativa uma conta"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE plano_contas 
                SET ativo = 0, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (id,))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao desativar conta: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()

class Banco:
    """Modelo para Bancos"""
    
    @classmethod
    def create(cls, codigo: str, nome: str, agencia: str = None, conta: str = None, saldo_inicial: float = 0) -> bool:
        """Cria um novo banco"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO bancos (codigo, nome, agencia, conta, saldo_inicial)
                VALUES (?, ?, ?, ?, ?)
            """, (codigo, nome, agencia, conta, saldo_inicial))
            conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao criar banco: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def get_all(cls) -> List[Dict[str, Any]]:
        """Busca todos os bancos"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM bancos 
                WHERE ativo = 1 
                ORDER BY nome
            """)
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar bancos: {e}")
            return []
        finally:
            conn.close()
    
    @classmethod
    def get_by_id(cls, id: int) -> Optional[Dict[str, Any]]:
        """Busca banco por ID"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM bancos WHERE id = ?", (id,))
            result = cursor.fetchone()
            return dict(result) if result else None
        except Exception as e:
            print(f"Erro ao buscar banco: {e}")
            return None
        finally:
            conn.close()

class ConciliacaoBancaria:
    """Modelo para Conciliação Bancária"""
    
    @classmethod
    def create(cls, banco_id: int, data_movimento: str, descricao: str, valor: float, 
               tipo: str, documento: str = None, observacoes: str = None) -> bool:
        """Cria um novo movimento de conciliação e atualiza saldo do banco"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Determinar status baseado no tipo de movimento
            if tipo == "saida":
                status = "Pago"
            elif tipo == "entrada":
                status = "Recebido"
            else:
                status = "pendente"
            
            cursor.execute("""
                INSERT INTO conciliacao_bancaria 
                (banco_id, data_movimento, descricao, valor, tipo, documento, observacoes, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (banco_id, data_movimento, descricao, valor, tipo, documento, observacoes, status))
            
            conn.commit()
            
            # Atualizar saldo do banco após commit (em conexão separada)
            cls.update_saldo_banco(banco_id)
            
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
        """Calcula saldo atual do banco"""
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
    def conciliar(cls, movimento_id: int) -> bool:
        """Marca um movimento como conciliado"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE conciliacao_bancaria 
                SET status = 'conciliado', data_conciliacao = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (movimento_id,))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao conciliar movimento: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def desconciliar(cls, movimento_id: int) -> bool:
        """Marca um movimento como não conciliado"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE conciliacao_bancaria 
                SET status = 'pendente', data_conciliacao = NULL
                WHERE id = ?
            """, (movimento_id,))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao desconciliar movimento: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def delete(cls, movimento_id: int) -> bool:
        """Exclui um movimento e atualiza saldo do banco"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Buscar banco_id antes de excluir
            cursor.execute("SELECT banco_id FROM conciliacao_bancaria WHERE id = ?", (movimento_id,))
            result = cursor.fetchone()
            
            if not result:
                return False
            
            banco_id = result['banco_id']
            
            # Excluir movimento
            cursor.execute("DELETE FROM conciliacao_bancaria WHERE id = ?", (movimento_id,))
            
            conn.commit()
            
            # Atualizar saldo do banco após commit (em conexão separada)
            cls.update_saldo_banco(banco_id)
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao excluir movimento: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def update_saldo_banco(cls, banco_id: int) -> bool:
        """Atualiza o saldo do banco baseado nos movimentos conciliados"""
        # REMOVIDO: Este método estava incorretamente alterando o saldo_inicial
        # O saldo_inicial deve permanecer fixo, apenas o saldo_atual é calculado
        # O cálculo do saldo é feito dinamicamente em get_saldo_banco()
        return True