"""
Modelos de dados para o Mini ERP
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from database.db_connection import get_db

class BaseModel:
    """Classe base para todos os modelos"""
    
    @classmethod
    def get_by_id(cls, id: int) -> Optional[Dict[str, Any]]:
        """Busca um registro por ID"""
        conn = None
        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {cls.table_name} WHERE id = ?", (id,))
            result = cursor.fetchone()
            return dict(result) if result else None
        except Exception as e:
            print(f"Erro ao buscar registro por ID {id}: {e}")
            return None
        finally:
            if conn:
                conn.close()
    
    @classmethod
    def get_all(cls, limit: int = None, offset: int = 0) -> List[Dict[str, Any]]:
        """Busca todos os registros"""
        conn = None
        try:
            conn = get_db()
            cursor = conn.cursor()
            query = f"SELECT * FROM {cls.table_name}"
            params = []
            
            if limit:
                query += " LIMIT ? OFFSET ?"
                params.extend([limit, offset])
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar todos os registros: {e}")
            return []
        finally:
            if conn:
                conn.close()
    
    @classmethod
    def delete_by_id(cls, id: int) -> bool:
        """Deleta um registro por ID"""
        conn = None
        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute(f"DELETE FROM {cls.table_name} WHERE id = ?", (id,))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao deletar registro {id}: {e}")
            if conn:
                conn.rollback()
            return False
        finally:
            if conn:
                conn.close()

class User(BaseModel):
    """Modelo para usuários do sistema"""
    table_name = "users"
    
    @classmethod
    def create(cls, username: str, password: str, full_name: str, 
               email: str = None, role: str = "user") -> bool:
        """Cria um novo usuário"""
        import bcrypt
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            cursor.execute("""
                INSERT INTO users (username, password, full_name, email, role)
                VALUES (?, ?, ?, ?, ?)
            """, (username, password_hash.decode('utf-8'), full_name, email, role))
            conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao criar usuário: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def authenticate(cls, username: str, password: str) -> Optional[Dict[str, Any]]:
        """Autentica um usuário"""
        import bcrypt
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            user = cursor.fetchone()
            
            if user and bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
                return dict(user)
            return None
        except Exception as e:
            print(f"Erro na autenticação: {e}")
            return None
        finally:
            conn.close()
    
    @classmethod
    def update_password(cls, user_id: int, new_password: str) -> bool:
        """Atualiza a senha de um usuário"""
        import bcrypt
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            password_hash = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())
            cursor.execute("""
                UPDATE users SET password = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (password_hash.decode('utf-8'), user_id))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao atualizar senha: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()

class Client(BaseModel):
    """Modelo para clientes"""
    table_name = "clients"
    
    @classmethod
    def create(cls, name: str, cpf_cnpj: str, phone: str = None, 
               email: str = None, address: str = None, city: str = None, state: str = None) -> bool:
        """Cria um novo cliente"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO clients (full_name, document, phone, email, address, city, state)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (name, cpf_cnpj, phone, email, address, city, state))
            conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao criar cliente: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def update(cls, client_id: int, name: str = None, cpf_cnpj: str = None,
               phone: str = None, email: str = None, address: str = None, 
               city: str = None, state: str = None) -> bool:
        """Atualiza um cliente"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Construir query dinamicamente
            fields = []
            params = []
            
            if name is not None:
                fields.append("full_name = ?")
                params.append(name)
            if cpf_cnpj is not None:
                fields.append("document = ?")
                params.append(cpf_cnpj)
            if phone is not None:
                fields.append("phone = ?")
                params.append(phone)
            if email is not None:
                fields.append("email = ?")
                params.append(email)
            if address is not None:
                fields.append("address = ?")
                params.append(address)
            if city is not None:
                fields.append("city = ?")
                params.append(city)
            if state is not None:
                fields.append("state = ?")
                params.append(state)
            
            if fields:
                fields.append("updated_at = CURRENT_TIMESTAMP")
                params.append(client_id)
                
                query = f"UPDATE {cls.table_name} SET {', '.join(fields)} WHERE id = ?"
                cursor.execute(query, params)
                conn.commit()
                return cursor.rowcount > 0
            return False
        except Exception as e:
            print(f"Erro ao atualizar cliente: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def search(cls, term: str) -> List[Dict[str, Any]]:
        """Busca clientes por nome ou CPF/CNPJ"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM clients 
                WHERE full_name LIKE ? OR document LIKE ?
                ORDER BY full_name
            """, (f"%{term}%", f"%{term}%"))
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro na busca: {e}")
            return []
        finally:
            conn.close()

class Supplier(BaseModel):
    """Modelo para fornecedores"""
    table_name = "suppliers"
    
    @classmethod
    def create(cls, name: str, cpf_cnpj: str, phone: str = None, 
               email: str = None, address: str = None, city: str = None, state: str = None) -> bool:
        """Cria um novo fornecedor"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO suppliers (full_name, document, phone, email, address, city, state)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (name, cpf_cnpj, phone, email, address, city, state))
            conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao criar fornecedor: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def update(cls, supplier_id: int, name: str = None, cpf_cnpj: str = None,
               phone: str = None, email: str = None, address: str = None, 
               city: str = None, state: str = None) -> bool:
        """Atualiza um fornecedor"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Construir query dinamicamente
            fields = []
            params = []
            
            if name is not None:
                fields.append("full_name = ?")
                params.append(name)
            if cpf_cnpj is not None:
                fields.append("document = ?")
                params.append(cpf_cnpj)
            if phone is not None:
                fields.append("phone = ?")
                params.append(phone)
            if email is not None:
                fields.append("email = ?")
                params.append(email)
            if address is not None:
                fields.append("address = ?")
                params.append(address)
            if city is not None:
                fields.append("city = ?")
                params.append(city)
            if state is not None:
                fields.append("state = ?")
                params.append(state)
            
            if not fields:
                return False
            
            fields.append("updated_at = CURRENT_TIMESTAMP")
            params.append(supplier_id)
            
            query = f"UPDATE suppliers SET {', '.join(fields)} WHERE id = ?"
            cursor.execute(query, params)
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao atualizar fornecedor: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def search(cls, term: str) -> List[Dict[str, Any]]:
        """Busca fornecedores por nome ou documento"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM suppliers 
                WHERE full_name LIKE ? OR document LIKE ?
                ORDER BY full_name
            """, (f"%{term}%", f"%{term}%"))
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro na busca: {e}")
            return []
        finally:
            conn.close()

class Product(BaseModel):
    """Modelo para produtos"""
    table_name = "products"
    
    @classmethod
    def create(cls, code: str, description: str, category: str = None,
               supplier: str = None, cost_price: float = 0, sale_price: float = 0,
               quantity: int = 0, min_stock: int = 5) -> bool:
        """Cria um novo produto"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO products (code, description, category, supplier, 
                                    cost_price, sale_price, quantity, min_stock)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (code, description, category, supplier, cost_price, sale_price, quantity, min_stock))
            conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao criar produto: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def update_stock(cls, product_id: int, quantity: int) -> bool:
        """Atualiza a quantidade em estoque"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE products SET quantity = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (quantity, product_id))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao atualizar estoque: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def get_low_stock(cls) -> List[Dict[str, Any]]:
        """Retorna produtos com estoque baixo"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM products 
                WHERE quantity <= min_stock
                ORDER BY (quantity - min_stock)
            """)
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar estoque baixo: {e}")
            return []
        finally:
            conn.close()

class StockMovement(BaseModel):
    """Modelo para movimentações de estoque"""
    table_name = "stock_movements"
    
    @classmethod
    def create(cls, product_id: int, quantity: int, movement_type: str,
               user_id: int, description: str = None) -> bool:
        """Cria uma nova movimentação"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO stock_movements (product_id, quantity, type, user_id, description)
                VALUES (?, ?, ?, ?, ?)
            """, (product_id, quantity, movement_type, user_id, description))
            
            # Atualizar quantidade do produto
            if movement_type == "entrada":
                cursor.execute("""
                    UPDATE products SET quantity = quantity + ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (quantity, product_id))
            else:  # saida
                cursor.execute("""
                    UPDATE products SET quantity = quantity - ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (quantity, product_id))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao criar movimentação: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def get_by_product(cls, product_id: int) -> List[Dict[str, Any]]:
        """Busca movimentações de um produto"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT sm.*, p.description as product_name, u.full_name as user_name
                FROM stock_movements sm
                JOIN products p ON sm.product_id = p.id
                JOIN users u ON sm.user_id = u.id
                WHERE sm.product_id = ?
                ORDER BY sm.date DESC
            """, (product_id,))
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar movimentações: {e}")
            return []
        finally:
            conn.close()

class Finance(BaseModel):
    """Modelo para contas financeiras"""
    table_name = "finance"
    
    @classmethod
    def create(cls, description: str, finance_type: str, category: str,
               amount: float, due_date: str, user_id: int) -> bool:
        """Cria uma nova conta financeira"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO finance (description, type, category, amount, due_date, user_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (description, finance_type, category, amount, due_date, user_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao criar conta financeira: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def update_status(cls, finance_id: int, status: str) -> bool:
        """Atualiza o status de uma conta"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE finance SET status = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (status, finance_id))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao atualizar status: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def get_by_period(cls, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """Busca contas por período"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT f.*, u.full_name as user_name
                FROM finance f
                JOIN users u ON f.user_id = u.id
                WHERE f.due_date BETWEEN ? AND ?
                ORDER BY f.due_date
            """, (start_date, end_date))
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar contas por período: {e}")
            return []
        finally:
            conn.close()

class Log(BaseModel):
    """Modelo para logs do sistema"""
    table_name = "logs"
    
    @classmethod
    def create(cls, user_id: int, action: str, module: str) -> bool:
        """Cria um novo log"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO logs (user_id, action, module)
                VALUES (?, ?, ?)
            """, (user_id, action, module))
            conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao criar log: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def get_recent(cls, limit: int = 100) -> List[Dict[str, Any]]:
        """Busca logs recentes"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT l.*, u.full_name as user_name
                FROM logs l
                LEFT JOIN users u ON l.user_id = u.id
                ORDER BY l.timestamp DESC
                LIMIT ?
            """, (limit,))
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar logs: {e}")
            return []
        finally:
            conn.close()


class Banco(BaseModel):
    """Modelo para Bancos"""
    table_name = "bancos"
    
    @classmethod
    def create(cls, nome: str, agencia: str = None, conta: str = None, 
               saldo_inicial: float = 0, plano_conta_id: int = None) -> bool:
        """Cria um novo banco"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO bancos (nome, agencia, conta, saldo_inicial, plano_conta_id)
                VALUES (?, ?, ?, ?, ?)
            """, (nome, agencia, conta, saldo_inicial, plano_conta_id))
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
        """Busca todos os bancos com dados do plano de contas"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT b.*, pc.codigo, pc.descricao as conta_descricao, pc.tipo, pc.natureza
                FROM bancos b
                LEFT JOIN plano_contas pc ON b.plano_conta_id = pc.id
                WHERE b.ativo = 1
                ORDER BY b.nome
            """)
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar bancos: {e}")
            return []
        finally:
            conn.close()
    
    @classmethod
    def update(cls, id: int, nome: str = None, agencia: str = None, conta: str = None,
               saldo_inicial: float = None, plano_conta_id: int = None) -> bool:
        """Atualiza um banco"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Construir query dinamicamente
            fields = []
            values = []
            
            if nome is not None:
                fields.append("nome = ?")
                values.append(nome)
            if agencia is not None:
                fields.append("agencia = ?")
                values.append(agencia)
            if conta is not None:
                fields.append("conta = ?")
                values.append(conta)
            if saldo_inicial is not None:
                fields.append("saldo_inicial = ?")
                values.append(saldo_inicial)
            if plano_conta_id is not None:
                fields.append("plano_conta_id = ?")
                values.append(plano_conta_id)
            
            if not fields:
                return False
            
            fields.append("updated_at = CURRENT_TIMESTAMP")
            values.append(id)
            
            query = f"UPDATE bancos SET {', '.join(fields)} WHERE id = ?"
            cursor.execute(query, values)
            conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao atualizar banco: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @classmethod
    def delete(cls, id: int) -> bool:
        """Desativa um banco (soft delete)"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                UPDATE bancos 
                SET ativo = 0, updated_at = CURRENT_TIMESTAMP 
                WHERE id = ?
            """, (id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Erro ao desativar banco: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
