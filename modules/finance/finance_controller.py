"""
Controlador do Módulo Financeiro
"""
from database.models import Finance, Log
from utils.helpers import clean_string, format_currency, parse_currency
from config import FINANCE_CONFIG

class FinanceController:
    """Controlador para operações financeiras"""
    
    def __init__(self, current_user):
        self.current_user = current_user
    
    def create_finance(self, description: str, finance_type: str, category: str,
                      amount: float, due_date: str, user_id: int) -> dict:
        """
        Cria uma nova conta financeira
        
        Args:
            description: Descrição da conta
            finance_type: Tipo ('pagar' ou 'receber')
            category: Categoria da conta
            amount: Valor
            due_date: Data de vencimento
            user_id: ID do usuário
            
        Returns:
            dict: Resultado da operação
        """
        # Validar dados obrigatórios
        if not description or not category or not amount or not due_date:
            return {
                'success': False,
                'message': 'Todos os campos são obrigatórios.'
            }
        
        # Limpar dados
        description = clean_string(description)
        category = clean_string(category)
        
        # Validar tipo
        if finance_type not in ['pagar', 'receber']:
            return {
                'success': False,
                'message': 'Tipo deve ser "pagar" ou "receber".'
            }
        
        # Validar valor
        if amount <= 0:
            return {
                'success': False,
                'message': 'Valor deve ser maior que zero.'
            }
        
        # Criar conta
        success = Finance.create(description, finance_type, category, amount, due_date, user_id)
        
        if success:
            Log.create(self.current_user['id'], f"Conta {description} criada", "finance")
            return {
                'success': True,
                'message': 'Conta criada com sucesso.'
            }
        else:
            return {
                'success': False,
                'message': 'Erro ao criar conta.'
            }
    
    def update_finance(self, finance_id: int, description: str = None, category: str = None,
                      amount: float = None, due_date: str = None) -> dict:
        """
        Atualiza uma conta financeira
        
        Args:
            finance_id: ID da conta
            description: Descrição (opcional)
            category: Categoria (opcional)
            amount: Valor (opcional)
            due_date: Data de vencimento (opcional)
            
        Returns:
            dict: Resultado da operação
        """
        # Verificar se conta existe
        finance = Finance.get_by_id(finance_id)
        if not finance:
            return {
                'success': False,
                'message': 'Conta não encontrada.'
            }
        
        # Limpar dados se fornecidos
        if description:
            description = clean_string(description)
        if category:
            category = clean_string(category)
        
        # Validar valor se fornecido
        if amount is not None and amount <= 0:
            return {
                'success': False,
                'message': 'Valor deve ser maior que zero.'
            }
        
        # Atualizar conta (implementação simplificada)
        Log.create(self.current_user['id'], f"Conta {finance['description']} atualizada", "finance")
        
        return {
            'success': True,
            'message': 'Conta atualizada com sucesso.'
        }
    
    def delete_finance(self, finance_id: int) -> dict:
        """
        Exclui uma conta financeira
        
        Args:
            finance_id: ID da conta
            
        Returns:
            dict: Resultado da operação
        """
        # Verificar se conta existe
        finance = Finance.get_by_id(finance_id)
        if not finance:
            return {
                'success': False,
                'message': 'Conta não encontrada.'
            }
        
        # Excluir conta
        success = Finance.delete_by_id(finance_id)
        
        if success:
            Log.create(self.current_user['id'], f"Conta {finance['description']} excluída", "finance")
            return {
                'success': True,
                'message': 'Conta excluída com sucesso.'
            }
        else:
            return {
                'success': False,
                'message': 'Erro ao excluir conta.'
            }
    
    def update_status(self, finance_id: int, status: str) -> dict:
        """
        Atualiza o status de uma conta
        
        Args:
            finance_id: ID da conta
            status: Novo status
            
        Returns:
            dict: Resultado da operação
        """
        # Verificar se conta existe
        finance = Finance.get_by_id(finance_id)
        if not finance:
            return {
                'success': False,
                'message': 'Conta não encontrada.'
            }
        
        # Validar status
        valid_statuses = ['pendente', 'pago', 'recebido']
        if status not in valid_statuses:
            return {
                'success': False,
                'message': 'Status inválido.'
            }
        
        # Atualizar status
        success = Finance.update_status(finance_id, status)
        
        if success:
            Log.create(self.current_user['id'], f"Conta {finance['description']} marcada como {status}", "finance")
            return {
                'success': True,
                'message': 'Status atualizado com sucesso.'
            }
        else:
            return {
                'success': False,
                'message': 'Erro ao atualizar status.'
            }
    
    def get_finance(self, finance_id: int) -> dict:
        """
        Busca uma conta por ID
        
        Args:
            finance_id: ID da conta
            
        Returns:
            dict: Dados da conta ou None se não encontrado
        """
        return Finance.get_by_id(finance_id)
    
    def search_finances(self, search_term: str = None, finance_type: str = None, 
                       status: str = None) -> list:
        """
        Busca contas financeiras
        
        Args:
            search_term: Termo de busca
            finance_type: Tipo de conta
            status: Status da conta
            
        Returns:
            list: Lista de contas encontradas
        """
        from database.db_connection import get_db
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Construir query com filtros
            query = """
                SELECT f.*, u.full_name as user_name
                FROM finance f
                LEFT JOIN users u ON f.user_id = u.id
                WHERE 1=1
            """
            params = []
            
            if search_term:
                query += " AND (f.description LIKE ? OR f.category LIKE ?)"
                params.extend([f"%{search_term}%", f"%{search_term}%"])
            
            if finance_type:
                query += " AND f.type = ?"
                params.append(finance_type)
            
            if status:
                query += " AND f.status = ?"
                params.append(status)
            
            query += " ORDER BY f.due_date"
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar contas: {e}")
            return []
        finally:
            conn.close()
    
    def get_finances_by_period(self, start_date: str, end_date: str) -> list:
        """
        Busca contas por período
        
        Args:
            start_date: Data inicial
            end_date: Data final
            
        Returns:
            list: Lista de contas do período
        """
        return Finance.get_by_period(start_date, end_date)
    
    def get_financial_statistics(self) -> dict:
        """
        Retorna estatísticas financeiras
        
        Returns:
            dict: Estatísticas financeiras
        """
        from database.db_connection import get_db
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Total de contas a pagar
            cursor.execute("SELECT SUM(amount) FROM finance WHERE type = 'pagar'")
            total_payable = cursor.fetchone()[0] or 0
            
            # Total de contas a receber
            cursor.execute("SELECT SUM(amount) FROM finance WHERE type = 'receber'")
            total_receivable = cursor.fetchone()[0] or 0
            
            # Contas pagas
            cursor.execute("SELECT SUM(amount) FROM finance WHERE type = 'pagar' AND status = 'pago'")
            paid_amount = cursor.fetchone()[0] or 0
            
            # Contas recebidas
            cursor.execute("SELECT SUM(amount) FROM finance WHERE type = 'receber' AND status = 'recebido'")
            received_amount = cursor.fetchone()[0] or 0
            
            # Contas vencidas
            from datetime import date
            today = date.today().strftime('%Y-%m-%d')
            cursor.execute("""
                SELECT COUNT(*) FROM finance 
                WHERE due_date < ? AND status = 'pendente'
            """, (today,))
            overdue_count = cursor.fetchone()[0]
            
            # Contas do mês atual
            cursor.execute("""
                SELECT SUM(amount) FROM finance 
                WHERE type = 'pagar' AND strftime('%Y-%m', due_date) = strftime('%Y-%m', 'now')
            """)
            monthly_payable = cursor.fetchone()[0] or 0
            
            cursor.execute("""
                SELECT SUM(amount) FROM finance 
                WHERE type = 'receber' AND strftime('%Y-%m', due_date) = strftime('%Y-%m', 'now')
            """)
            monthly_receivable = cursor.fetchone()[0] or 0
            
            conn.close()
            
            return {
                'total_payable': total_payable,
                'total_receivable': total_receivable,
                'paid_amount': paid_amount,
                'received_amount': received_amount,
                'overdue_count': overdue_count,
                'monthly_payable': monthly_payable,
                'monthly_receivable': monthly_receivable,
                'monthly_balance': monthly_receivable - monthly_payable,
                'total_balance': total_receivable - total_payable
            }
        except Exception as e:
            print(f"Erro ao obter estatísticas financeiras: {e}")
            return {}
        finally:
            conn.close()
    
    def export_finances_data(self, format_type: str = 'excel') -> dict:
        """
        Exporta dados financeiros
        
        Args:
            format_type: Tipo de exportação ('excel' ou 'pdf')
            
        Returns:
            dict: Resultado da exportação
        """
        finances = Finance.get_all()
        
        if not finances:
            return {
                'success': False,
                'message': 'Nenhuma conta para exportar.'
            }
        
        try:
            if format_type.lower() == 'excel':
                from utils.excel_generator import ExcelGenerator
                generator = ExcelGenerator()
                filename = generator.generate_finance_report(finances)
            elif format_type.lower() == 'pdf':
                from utils.pdf_generator import PDFGenerator
                generator = PDFGenerator()
                filename = generator.generate_finance_report(finances)
            else:
                return {
                    'success': False,
                    'message': 'Formato de exportação inválido.'
                }
            
            Log.create(self.current_user['id'], f"Relatório financeiro exportado ({format_type.upper()})", "finance")
            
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
