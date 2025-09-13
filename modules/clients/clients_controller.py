"""
Controlador do Módulo de Clientes
"""
from database.models import Client, Log
from utils.helpers import validate_cpf, validate_cnpj, validate_email, validate_phone
from utils.helpers import format_cpf, format_cnpj, format_phone, clean_string

class ClientsController:
    """Controlador para operações de clientes"""
    
    def __init__(self, current_user):
        self.current_user = current_user
    
    def create_client(self, name: str, cpf_cnpj: str, phone: str = None, 
                     email: str = None, address: str = None) -> dict:
        """
        Cria um novo cliente
        
        Args:
            name: Nome completo
            cpf_cnpj: CPF ou CNPJ
            phone: Telefone (opcional)
            email: E-mail (opcional)
            address: Endereço (opcional)
            
        Returns:
            dict: Resultado da operação
        """
        # Validar dados obrigatórios
        if not name or not cpf_cnpj:
            return {
                'success': False,
                'message': 'Nome e CPF/CNPJ são obrigatórios.'
            }
        
        # Limpar e validar dados
        name = clean_string(name)
        cpf_cnpj = clean_string(cpf_cnpj)
        
        # Validar CPF/CNPJ
        import re
        numbers = re.sub(r'[^0-9]', '', cpf_cnpj)
        
        if len(numbers) == 11:
            if not validate_cpf(numbers):
                return {
                    'success': False,
                    'message': 'CPF inválido.'
                }
        elif len(numbers) == 14:
            if not validate_cnpj(numbers):
                return {
                    'success': False,
                    'message': 'CNPJ inválido.'
                }
        else:
            return {
                'success': False,
                'message': 'CPF deve ter 11 dígitos ou CNPJ deve ter 14 dígitos.'
            }
        
        # Validar email se fornecido
        if email:
            email = clean_string(email)
            if not validate_email(email):
                return {
                    'success': False,
                    'message': 'E-mail inválido.'
                }
        
        # Validar telefone se fornecido
        if phone:
            phone = clean_string(phone)
            if not validate_phone(phone):
                return {
                    'success': False,
                    'message': 'Telefone inválido.'
                }
        
        # Limpar endereço se fornecido
        if address:
            address = clean_string(address)
        
        # Criar cliente
        success = Client.create(name, cpf_cnpj, phone, email, address)
        
        if success:
            Log.create(self.current_user['id'], f"Cliente {name} criado", "clients")
            return {
                'success': True,
                'message': 'Cliente criado com sucesso.'
            }
        else:
            return {
                'success': False,
                'message': 'Erro ao criar cliente. Verifique se o CPF/CNPJ já não está cadastrado.'
            }
    
    def update_client(self, client_id: int, name: str = None, cpf_cnpj: str = None,
                     phone: str = None, email: str = None, address: str = None) -> dict:
        """
        Atualiza um cliente existente
        
        Args:
            client_id: ID do cliente
            name: Nome completo (opcional)
            cpf_cnpj: CPF ou CNPJ (opcional)
            phone: Telefone (opcional)
            email: E-mail (opcional)
            address: Endereço (opcional)
            
        Returns:
            dict: Resultado da operação
        """
        # Verificar se cliente existe
        client = Client.get_by_id(client_id)
        if not client:
            return {
                'success': False,
                'message': 'Cliente não encontrado.'
            }
        
        # Validar dados se fornecidos
        if name:
            name = clean_string(name)
            if not name:
                return {
                    'success': False,
                    'message': 'Nome não pode estar vazio.'
                }
        
        if cpf_cnpj:
            cpf_cnpj = clean_string(cpf_cnpj)
            import re
            numbers = re.sub(r'[^0-9]', '', cpf_cnpj)
            
            if len(numbers) == 11:
                if not validate_cpf(numbers):
                    return {
                        'success': False,
                        'message': 'CPF inválido.'
                    }
            elif len(numbers) == 14:
                if not validate_cnpj(numbers):
                    return {
                        'success': False,
                        'message': 'CNPJ inválido.'
                    }
            else:
                return {
                    'success': False,
                    'message': 'CPF deve ter 11 dígitos ou CNPJ deve ter 14 dígitos.'
                }
        
        if email:
            email = clean_string(email)
            if email and not validate_email(email):
                return {
                    'success': False,
                    'message': 'E-mail inválido.'
                }
        
        if phone:
            phone = clean_string(phone)
            if phone and not validate_phone(phone):
                return {
                    'success': False,
                    'message': 'Telefone inválido.'
                }
        
        if address:
            address = clean_string(address)
        
        # Atualizar cliente
        success = Client.update(client_id, name, cpf_cnpj, phone, email, address)
        
        if success:
            Log.create(self.current_user['id'], f"Cliente {client['name']} atualizado", "clients")
            return {
                'success': True,
                'message': 'Cliente atualizado com sucesso.'
            }
        else:
            return {
                'success': False,
                'message': 'Erro ao atualizar cliente.'
            }
    
    def delete_client(self, client_id: int) -> dict:
        """
        Exclui um cliente
        
        Args:
            client_id: ID do cliente
            
        Returns:
            dict: Resultado da operação
        """
        # Verificar se cliente existe
        client = Client.get_by_id(client_id)
        if not client:
            return {
                'success': False,
                'message': 'Cliente não encontrado.'
            }
        
        # Excluir cliente
        success = Client.delete_by_id(client_id)
        
        if success:
            Log.create(self.current_user['id'], f"Cliente {client['name']} excluído", "clients")
            return {
                'success': True,
                'message': 'Cliente excluído com sucesso.'
            }
        else:
            return {
                'success': False,
                'message': 'Erro ao excluir cliente.'
            }
    
    def get_client(self, client_id: int) -> dict:
        """
        Busca um cliente por ID
        
        Args:
            client_id: ID do cliente
            
        Returns:
            dict: Dados do cliente ou None se não encontrado
        """
        return Client.get_by_id(client_id)
    
    def search_clients(self, search_term: str) -> list:
        """
        Busca clientes por termo
        
        Args:
            search_term: Termo de busca
            
        Returns:
            list: Lista de clientes encontrados
        """
        if not search_term or not search_term.strip():
            return Client.get_all()
        
        return Client.search(search_term.strip())
    
    def get_clients_by_city(self, city: str) -> list:
        """
        Busca clientes por cidade
        
        Args:
            city: Nome da cidade
            
        Returns:
            list: Lista de clientes da cidade
        """
        from database.db_connection import get_db
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM clients 
                WHERE address LIKE ?
                ORDER BY name
            """, (f"%{city}%",))
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar clientes por cidade: {e}")
            return []
        finally:
            conn.close()
    
    def get_clients_by_state(self, state: str) -> list:
        """
        Busca clientes por estado
        
        Args:
            state: Sigla do estado
            
        Returns:
            list: Lista de clientes do estado
        """
        from database.db_connection import get_db
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM clients 
                WHERE address LIKE ?
                ORDER BY name
            """, (f"%{state}%",))
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar clientes por estado: {e}")
            return []
        finally:
            conn.close()
    
    def get_clients_statistics(self) -> dict:
        """
        Retorna estatísticas dos clientes
        
        Returns:
            dict: Estatísticas dos clientes
        """
        from database.db_connection import get_db
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Total de clientes
            cursor.execute("SELECT COUNT(*) FROM clients")
            total_clients = cursor.fetchone()[0]
            
            # Clientes cadastrados hoje
            cursor.execute("""
                SELECT COUNT(*) FROM clients 
                WHERE DATE(created_at) = DATE('now')
            """)
            clients_today = cursor.fetchone()[0]
            
            # Clientes cadastrados no mês
            cursor.execute("""
                SELECT COUNT(*) FROM clients 
                WHERE strftime('%Y-%m', created_at) = strftime('%Y-%m', 'now')
            """)
            clients_month = cursor.fetchone()[0]
            
            # Clientes com email
            cursor.execute("SELECT COUNT(*) FROM clients WHERE email IS NOT NULL AND email != ''")
            clients_with_email = cursor.fetchone()[0]
            
            # Clientes com telefone
            cursor.execute("SELECT COUNT(*) FROM clients WHERE phone IS NOT NULL AND phone != ''")
            clients_with_phone = cursor.fetchone()[0]
            
            return {
                'total_clients': total_clients,
                'clients_today': clients_today,
                'clients_month': clients_month,
                'clients_with_email': clients_with_email,
                'clients_with_phone': clients_with_phone,
                'clients_without_email': total_clients - clients_with_email,
                'clients_without_phone': total_clients - clients_with_phone
            }
        except Exception as e:
            print(f"Erro ao buscar estatísticas: {e}")
            return {}
        finally:
            conn.close()
    
    def export_clients_data(self, format_type: str = 'excel') -> dict:
        """
        Exporta dados dos clientes
        
        Args:
            format_type: Tipo de exportação ('excel' ou 'pdf')
            
        Returns:
            dict: Resultado da exportação
        """
        clients = Client.get_all()
        
        if not clients:
            return {
                'success': False,
                'message': 'Nenhum cliente para exportar.'
            }
        
        try:
            if format_type.lower() == 'excel':
                from utils.excel_generator import ExcelGenerator
                generator = ExcelGenerator()
                filename = generator.generate_clients_report(clients)
            elif format_type.lower() == 'pdf':
                from utils.pdf_generator import PDFGenerator
                generator = PDFGenerator()
                filename = generator.generate_clients_report(clients)
            else:
                return {
                    'success': False,
                    'message': 'Formato de exportação inválido.'
                }
            
            Log.create(self.current_user['id'], f"Relatório de clientes exportado ({format_type.upper()})", "clients")
            
            return {
                'success': True,
                'message': f'Relatório exportado com sucesso: {filename}',
                'filename': filename
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Erro ao exportar: {str(e)}'
            }
