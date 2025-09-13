"""
Controlador do Módulo de Fornecedores
"""
from database.models import Supplier, Log
from utils.helpers import validate_cpf, validate_cnpj, validate_email, validate_phone
from utils.helpers import format_cpf, format_cnpj, format_phone, clean_string

class SuppliersController:
    """Controlador para operações de fornecedores"""
    
    def __init__(self, current_user):
        self.current_user = current_user
    
    def create_supplier(self, name: str, cpf_cnpj: str, phone: str = None, 
                     email: str = None, address: str = None) -> dict:
        """
        Cria um novo fornecedor
        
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
        
        # Criar fornecedor
        success = Supplier.create(name, cpf_cnpj, phone, email, address)
        
        if success:
            Log.create(self.current_user['id'], f"Fornecedor {name} criado", "suppliers")
            return {
                'success': True,
                'message': 'Fornecedor criado com sucesso.'
            }
        else:
            return {
                'success': False,
                'message': 'Erro ao criar fornecedor. Verifique se o CPF/CNPJ já não está cadastrado.'
            }
    
    def update_supplier(self, supplier_id: int, name: str = None, cpf_cnpj: str = None,
                     phone: str = None, email: str = None, address: str = None) -> dict:
        """
        Atualiza um fornecedor existente
        
        Args:
            supplier_id: ID do fornecedor
            name: Nome completo (opcional)
            cpf_cnpj: CPF ou CNPJ (opcional)
            phone: Telefone (opcional)
            email: E-mail (opcional)
            address: Endereço (opcional)
            
        Returns:
            dict: Resultado da operação
        """
        # Verificar se fornecedor existe
        supplier = Supplier.get_by_id(supplier_id)
        if not supplier:
            return {
                'success': False,
                'message': 'Fornecedor não encontrado.'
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
        
        # Atualizar fornecedor
        success = Supplier.update(supplier_id, name, cpf_cnpj, phone, email, address)
        
        if success:
            Log.create(self.current_user['id'], f"Fornecedor {supplier['full_name']} atualizado", "suppliers")
            return {
                'success': True,
                'message': 'Fornecedor atualizado com sucesso.'
            }
        else:
            return {
                'success': False,
                'message': 'Erro ao atualizar fornecedor.'
            }
    
    def delete_supplier(self, supplier_id: int) -> dict:
        """
        Exclui um fornecedor
        
        Args:
            supplier_id: ID do fornecedor
            
        Returns:
            dict: Resultado da operação
        """
        # Verificar se fornecedor existe
        supplier = Supplier.get_by_id(supplier_id)
        if not supplier:
            return {
                'success': False,
                'message': 'Fornecedor não encontrado.'
            }
        
        # Excluir fornecedor
        success = Supplier.delete_by_id(supplier_id)
        
        if success:
            Log.create(self.current_user['id'], f"Fornecedor {supplier['full_name']} excluído", "suppliers")
            return {
                'success': True,
                'message': 'Fornecedor excluído com sucesso.'
            }
        else:
            return {
                'success': False,
                'message': 'Erro ao excluir fornecedor.'
            }
    
    def get_supplier(self, supplier_id: int) -> dict:
        """
        Busca um fornecedor por ID
        
        Args:
            supplier_id: ID do fornecedor
            
        Returns:
            dict: Dados do fornecedor ou None se não encontrado
        """
        return Supplier.get_by_id(supplier_id)
    
    def search_suppliers(self, search_term: str) -> list:
        """
        Busca fornecedores por termo
        
        Args:
            search_term: Termo de busca
            
        Returns:
            list: Lista de fornecedores encontrados
        """
        if not search_term or not search_term.strip():
            return Supplier.get_all()
        
        return Supplier.search(search_term.strip())
    
    def get_suppliers_by_city(self, city: str) -> list:
        """
        Busca fornecedores por cidade
        
        Args:
            city: Nome da cidade
            
        Returns:
            list: Lista de fornecedores da cidade
        """
        from database.db_connection import get_db
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM suppliers 
                WHERE address LIKE ?
                ORDER BY full_name
            """, (f"%{city}%",))
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar fornecedores por cidade: {e}")
            return []
        finally:
            conn.close()
    
    def get_suppliers_by_state(self, state: str) -> list:
        """
        Busca fornecedores por estado
        
        Args:
            state: Sigla do estado
            
        Returns:
            list: Lista de fornecedores do estado
        """
        from database.db_connection import get_db
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT * FROM suppliers 
                WHERE address LIKE ?
                ORDER BY full_name
            """, (f"%{state}%",))
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar fornecedores por estado: {e}")
            return []
        finally:
            conn.close()
    
    def get_suppliers_statistics(self) -> dict:
        """
        Retorna estatísticas dos fornecedores
        
        Returns:
            dict: Estatísticas dos fornecedores
        """
        from database.db_connection import get_db
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Total de fornecedores
            cursor.execute("SELECT COUNT(*) FROM suppliers")
            total_suppliers = cursor.fetchone()[0]
            
            # Fornecedores cadastrados hoje
            cursor.execute("""
                SELECT COUNT(*) FROM suppliers 
                WHERE DATE(created_at) = DATE('now')
            """)
            suppliers_today = cursor.fetchone()[0]
            
            # Fornecedores cadastrados no mês
            cursor.execute("""
                SELECT COUNT(*) FROM suppliers 
                WHERE strftime('%Y-%m', created_at) = strftime('%Y-%m', 'now')
            """)
            suppliers_month = cursor.fetchone()[0]
            
            # Fornecedores com email
            cursor.execute("SELECT COUNT(*) FROM suppliers WHERE email IS NOT NULL AND email != ''")
            suppliers_with_email = cursor.fetchone()[0]
            
            # Fornecedores com telefone
            cursor.execute("SELECT COUNT(*) FROM suppliers WHERE phone IS NOT NULL AND phone != ''")
            suppliers_with_phone = cursor.fetchone()[0]
            
            return {
                'total_suppliers': total_suppliers,
                'suppliers_today': suppliers_today,
                'suppliers_month': suppliers_month,
                'suppliers_with_email': suppliers_with_email,
                'suppliers_with_phone': suppliers_with_phone,
                'suppliers_without_email': total_suppliers - suppliers_with_email,
                'suppliers_without_phone': total_suppliers - suppliers_with_phone
            }
        except Exception as e:
            print(f"Erro ao buscar estatísticas: {e}")
            return {}
        finally:
            conn.close()
    
    def export_suppliers_data(self, format_type: str = 'excel') -> dict:
        """
        Exporta dados dos fornecedores
        
        Args:
            format_type: Tipo de exportação ('excel' ou 'pdf')
            
        Returns:
            dict: Resultado da exportação
        """
        suppliers = Supplier.get_all()
        
        if not suppliers:
            return {
                'success': False,
                'message': 'Nenhum fornecedor para exportar.'
            }
        
        try:
            if format_type.lower() == 'excel':
                from utils.excel_generator import ExcelGenerator
                generator = ExcelGenerator()
                filename = generator.generate_suppliers_report(suppliers)
            elif format_type.lower() == 'pdf':
                from utils.pdf_generator import PDFGenerator
                generator = PDFGenerator()
                filename = generator.generate_suppliers_report(suppliers)
            else:
                return {
                    'success': False,
                    'message': 'Formato de exportação inválido.'
                }
            
            Log.create(self.current_user['id'], f"Relatório de fornecedores exportado ({format_type.upper()})", "suppliers")
            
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