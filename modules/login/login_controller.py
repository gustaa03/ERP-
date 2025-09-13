"""
Controlador de Login Simplificado
"""
import bcrypt
from database.db_connection import get_db

class LoginController:
    """Controlador para operações de login"""
    
    def __init__(self):
        pass
    
    def login(self, username: str, password: str) -> dict:
        """
        Autentica um usuário
        
        Args:
            username: Nome de usuário
            password: Senha
            
        Returns:
            dict: Dados do usuário se autenticação for bem-sucedida, None caso contrário
        """
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Buscar usuário
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            user = cursor.fetchone()
            
            if user:
                # Verificar senha
                if bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
                    # Login bem-sucedido
                    user_dict = dict(user)
                    # Remover senha do retorno
                    del user_dict['password']
                    return user_dict
            
            return None
            
        except Exception as e:
            print(f"Erro na autenticação: {e}")
            return None
        finally:
            conn.close()
    
    def create_default_admin(self):
        """Cria usuário admin padrão se não existir"""
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Verificar se já existe admin
            cursor.execute("SELECT id FROM users WHERE username = 'admin'")
            if cursor.fetchone():
                return True
            
            # Criar admin padrão
            password_hash = bcrypt.hashpw("123".encode('utf-8'), bcrypt.gensalt())
            cursor.execute("""
                INSERT INTO users (username, password, full_name, email, role, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, ("admin", password_hash.decode('utf-8'), "Administrador", "admin@minierp.com", "admin", "2024-01-01 00:00:00"))
            
            conn.commit()
            print("✅ Usuário admin criado com sucesso!")
            return True
            
        except Exception as e:
            print(f"Erro ao criar admin: {e}")
            return False
        finally:
            conn.close()
    
    def logout(self, user_id: int):
        """Processa logout de um usuário"""
        print(f"Usuário {user_id} fez logout")