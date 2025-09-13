"""
Controlador do Dashboard
"""
from database.models import Client, Product, Finance, Log
from utils.helpers import format_currency, format_date
from typing import Dict, Any, List

class DashboardController:
    """Controlador para operações do dashboard"""
    
    def __init__(self, current_user):
        self.current_user = current_user
    
    def get_dashboard_summary(self) -> Dict[str, Any]:
        """
        Retorna resumo geral do dashboard
        
        Returns:
            dict: Dados de resumo do dashboard
        """
        try:
            # Estatísticas básicas
            total_clients = len(Client.get_all())
            total_products = len(Product.get_all())
            low_stock_products = len(Product.get_low_stock())
            
            # Estatísticas financeiras do mês atual
            from database.db_connection import get_db
            
            conn = get_db()
            cursor = conn.cursor()
            
            # Contas a pagar do mês
            cursor.execute("""
                SELECT COALESCE(SUM(valor_original), 0) FROM contas_pagar 
                WHERE situacao IN ('em_aberto', 'pendente') AND strftime('%Y-%m', data_vencimento) = strftime('%Y-%m', 'now')
            """)
            total_payable = cursor.fetchone()[0] or 0
            
            # Contas a receber do mês
            cursor.execute("""
                SELECT COALESCE(SUM(valor_original), 0) FROM contas_receber 
                WHERE situacao IN ('em_aberto', 'pendente') AND strftime('%Y-%m', data_vencimento) = strftime('%Y-%m', 'now')
            """)
            total_receivable = cursor.fetchone()[0] or 0
            
            # Contas pagas/recebidas do mês
            cursor.execute("""
                SELECT COALESCE(SUM(valor_pago), 0) FROM contas_pagar 
                WHERE situacao = 'pago' AND strftime('%Y-%m', data_pagamento) = strftime('%Y-%m', 'now')
            """)
            paid_amount = cursor.fetchone()[0] or 0
            
            cursor.execute("""
                SELECT COALESCE(SUM(valor_recebido), 0) FROM contas_receber 
                WHERE situacao = 'recebido' AND strftime('%Y-%m', data_recebimento) = strftime('%Y-%m', 'now')
            """)
            received_amount = cursor.fetchone()[0] or 0
            
            # Contas vencidas
            from datetime import date
            today = date.today().strftime('%Y-%m-%d')
            cursor.execute("""
                SELECT 
                    (SELECT COUNT(*) FROM contas_pagar WHERE data_vencimento < ? AND situacao IN ('em_aberto', 'pendente')) +
                    (SELECT COUNT(*) FROM contas_receber WHERE data_vencimento < ? AND situacao IN ('em_aberto', 'pendente'))
            """, (today, today))
            overdue_count = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'total_clients': total_clients,
                'total_products': total_products,
                'low_stock_products': low_stock_products,
                'total_payable': total_payable,
                'total_receivable': total_receivable,
                'paid_amount': paid_amount,
                'received_amount': received_amount,
                'monthly_balance': total_receivable - total_payable,
                'overdue_count': overdue_count
            }
        except Exception as e:
            print(f"Erro ao obter resumo do dashboard: {e}")
            return {}
    
    def get_recent_activity(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Retorna atividade recente do sistema
        
        Args:
            limit: Número máximo de atividades
            
        Returns:
            list: Lista de atividades recentes
        """
        try:
            return Log.get_recent(limit)
        except Exception as e:
            print(f"Erro ao obter atividade recente: {e}")
            return []
    
    def get_low_stock_products(self) -> List[Dict[str, Any]]:
        """
        Retorna produtos com estoque baixo
        
        Returns:
            list: Lista de produtos com estoque baixo
        """
        try:
            return Product.get_low_stock()
        except Exception as e:
            print(f"Erro ao obter produtos com estoque baixo: {e}")
            return []
    
    def get_overdue_accounts(self) -> List[Dict[str, Any]]:
        """
        Retorna contas vencidas
        
        Returns:
            list: Lista de contas vencidas
        """
        try:
            from database.db_connection import get_db
            from datetime import date
            
            conn = get_db()
            cursor = conn.cursor()
            
            today = date.today().strftime('%Y-%m-%d')
            cursor.execute("""
                SELECT f.*, u.full_name as user_name
                FROM finance f
                LEFT JOIN users u ON f.user_id = u.id
                WHERE f.due_date < ? AND f.status = 'pendente'
                ORDER BY f.due_date
            """, (today,))
            results = cursor.fetchall()
            
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao obter contas vencidas: {e}")
            return []
    
    def get_recent_stock_movements(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Retorna movimentações recentes de estoque
        
        Args:
            limit: Número máximo de movimentações
            
        Returns:
            list: Lista de movimentações recentes
        """
        try:
            from database.db_connection import get_db
            
            conn = get_db()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT sm.*, p.description as product_name, u.full_name as user_name
                FROM stock_movements sm
                JOIN products p ON sm.product_id = p.id
                JOIN users u ON sm.user_id = u.id
                ORDER BY sm.date DESC
                LIMIT ?
            """, (limit,))
            results = cursor.fetchall()
            
            conn.close()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao obter movimentações recentes: {e}")
            return []
    
    def get_financial_summary_by_month(self, months: int = 6) -> Dict[str, Any]:
        """
        Retorna resumo financeiro dos últimos meses
        
        Args:
            months: Número de meses para análise
            
        Returns:
            dict: Resumo financeiro por mês
        """
        try:
            from database.db_connection import get_db
            
            conn = get_db()
            cursor = conn.cursor()
            
            # Buscar dados dos últimos meses
            cursor.execute("""
                SELECT 
                    strftime('%Y-%m', due_date) as month,
                    type,
                    status,
                    SUM(amount) as total
                FROM finance 
                WHERE due_date >= date('now', '-{} months')
                GROUP BY month, type, status
                ORDER BY month
            """.format(months))
            results = cursor.fetchall()
            
            # Organizar dados por mês
            monthly_data = {}
            for row in results:
                month = row['month']
                if month not in monthly_data:
                    monthly_data[month] = {
                        'pagar_pendente': 0,
                        'pagar_pago': 0,
                        'receber_pendente': 0,
                        'receber_recebido': 0
                    }
                
                key = f"{row['type']}_{row['status']}"
                monthly_data[month][key] = row['total']
            
            conn.close()
            return monthly_data
        except Exception as e:
            print(f"Erro ao obter resumo financeiro: {e}")
            return {}
    
    def get_category_analysis(self) -> Dict[str, Any]:
        """
        Retorna análise por categoria
        
        Returns:
            dict: Análise por categoria
        """
        try:
            from database.db_connection import get_db
            
            conn = get_db()
            cursor = conn.cursor()
            
            # Buscar dados por categoria
            cursor.execute("""
                SELECT 
                    category,
                    type,
                    status,
                    SUM(amount) as total,
                    COUNT(*) as count
                FROM finance 
                WHERE strftime('%Y-%m', due_date) = strftime('%Y-%m', 'now')
                GROUP BY category, type, status
                ORDER BY category
            """)
            results = cursor.fetchall()
            
            # Organizar dados por categoria
            category_data = {}
            for row in results:
                category = row['category']
                if category not in category_data:
                    category_data[category] = {
                        'pagar_pendente': 0,
                        'pagar_pago': 0,
                        'receber_pendente': 0,
                        'receber_recebido': 0,
                        'total_pagar': 0,
                        'total_receber': 0
                    }
                
                key = f"{row['type']}_{row['status']}"
                category_data[category][key] = row['total']
                category_data[category][f"total_{row['type']}"] += row['total']
            
            conn.close()
            return category_data
        except Exception as e:
            print(f"Erro ao obter análise por categoria: {e}")
            return {}
    
    def get_client_statistics(self) -> Dict[str, Any]:
        """
        Retorna estatísticas de clientes
        
        Returns:
            dict: Estatísticas de clientes
        """
        try:
            from database.db_connection import get_db
            
            conn = get_db()
            cursor = conn.cursor()
            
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
            
            conn.close()
            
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
            print(f"Erro ao obter estatísticas de clientes: {e}")
            return {}
    
    def get_stock_statistics(self) -> Dict[str, Any]:
        """
        Retorna estatísticas de estoque
        
        Returns:
            dict: Estatísticas de estoque
        """
        try:
            from database.db_connection import get_db
            
            conn = get_db()
            cursor = conn.cursor()
            
            # Total de produtos
            cursor.execute("SELECT COUNT(*) FROM products")
            total_products = cursor.fetchone()[0]
            
            # Produtos com estoque baixo
            cursor.execute("SELECT COUNT(*) FROM products WHERE quantity <= min_stock")
            low_stock_products = cursor.fetchone()[0]
            
            # Produtos sem estoque
            cursor.execute("SELECT COUNT(*) FROM products WHERE quantity = 0")
            out_of_stock = cursor.fetchone()[0]
            
            # Valor total do estoque
            cursor.execute("SELECT SUM(quantity * cost_price) FROM products")
            total_value = cursor.fetchone()[0] or 0
            
            # Movimentações hoje
            cursor.execute("""
                SELECT COUNT(*) FROM stock_movements 
                WHERE DATE(date) = DATE('now')
            """)
            movements_today = cursor.fetchone()[0]
            
            # Movimentações no mês
            cursor.execute("""
                SELECT COUNT(*) FROM stock_movements 
                WHERE strftime('%Y-%m', date) = strftime('%Y-%m', 'now')
            """)
            movements_month = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'total_products': total_products,
                'low_stock_products': low_stock_products,
                'out_of_stock_products': out_of_stock,
                'total_value': total_value,
                'movements_today': movements_today,
                'movements_month': movements_month
            }
        except Exception as e:
            print(f"Erro ao obter estatísticas de estoque: {e}")
            return {}
    
    def export_dashboard_summary(self, format_type: str = 'excel') -> Dict[str, Any]:
        """
        Exporta resumo do dashboard
        
        Args:
            format_type: Tipo de exportação ('excel' ou 'pdf')
            
        Returns:
            dict: Resultado da exportação
        """
        try:
            summary_data = self.get_dashboard_summary()
            
            if format_type.lower() == 'excel':
                from utils.excel_generator import ExcelGenerator
                generator = ExcelGenerator()
                filename = generator.generate_dashboard_summary(summary_data)
            elif format_type.lower() == 'pdf':
                from utils.pdf_generator import PDFGenerator
                generator = PDFGenerator()
                filename = generator.generate_dashboard_summary(summary_data)
            else:
                return {
                    'success': False,
                    'message': 'Formato de exportação inválido.'
                }
            
            Log.create(self.current_user['id'], f"Resumo do dashboard exportado ({format_type.upper()})", "dashboard")
            
            return {
                'success': True,
                'message': f'Resumo exportado com sucesso: {filename}',
                'filename': filename
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Erro ao exportar resumo: {str(e)}'
            }
