"""
Gerador de relatórios em Excel
"""
import pandas as pd
from datetime import datetime
from typing import List, Dict, Any
from config import REPORT_CONFIG

class ExcelGenerator:
    """Classe para gerar relatórios em Excel"""
    
    def __init__(self):
        self.date_format = REPORT_CONFIG["date_format"]
        self.datetime_format = REPORT_CONFIG["datetime_format"]
    
    def generate_clients_report(self, clients: List[Dict[str, Any]], filename: str = None) -> str:
        """Gera relatório de clientes em Excel"""
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"relatorio_clientes_{timestamp}.xlsx"
            
            # Validar dados de entrada
            if not clients:
                raise ValueError("Nenhum cliente fornecido para o relatório")
            
            # Preparar dados
            data = []
            for client in clients:
                try:
                    data.append({
                        'ID': client.get('id', ''),
                        'Nome': client.get('name', ''),
                        'CPF/CNPJ': client.get('cpf_cnpj', ''),
                        'Telefone': client.get('phone', ''),
                        'E-mail': client.get('email', ''),
                        'Endereço': client.get('address', ''),
                        'Data Cadastro': self._format_date(client.get('created_at')),
                        'Última Atualização': self._format_date(client.get('updated_at'))
                    })
                except Exception as e:
                    print(f"Erro ao processar cliente {client.get('id', 'desconhecido')}: {e}")
                    continue
            
            if not data:
                raise ValueError("Nenhum dado válido para gerar o relatório")
            
            # Criar DataFrame
            df = pd.DataFrame(data)
            
            # Salvar Excel
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Clientes', index=False)
            
                # Ajustar largura das colunas
                worksheet = writer.sheets['Clientes']
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            
            return filename
            
        except PermissionError as e:
            raise Exception(f"Erro de permissão ao salvar arquivo {filename}: {e}")
        except ImportError as e:
            raise Exception(f"Dependência não encontrada para Excel: {e}")
        except Exception as e:
            raise Exception(f"Erro inesperado ao gerar relatório Excel: {e}")
    
    def generate_products_report(self, products: List[Dict[str, Any]], filename: str = None) -> str:
        """Gera relatório de produtos em Excel"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"relatorio_produtos_{timestamp}.xlsx"
        
        # Preparar dados
        data = []
        for product in products:
            data.append({
                'ID': product['id'],
                'Código': product['code'],
                'Descrição': product['description'],
                'Categoria': product['category'] or '',
                'Fornecedor': product['supplier'] or '',
                'Preço Custo': f"R$ {product['cost_price']:.2f}",
                'Preço Venda': f"R$ {product['sale_price']:.2f}",
                'Quantidade': product['quantity'],
                'Estoque Mínimo': product['min_stock'],
                'Status': 'Estoque Baixo' if product['quantity'] <= product['min_stock'] else 'Normal',
                'Data Cadastro': self._format_date(product['created_at']),
                'Última Atualização': self._format_date(product['updated_at'])
            })
        
        # Criar DataFrame
        df = pd.DataFrame(data)
        
        # Salvar Excel
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Produtos', index=False)
            
            # Ajustar largura das colunas
            worksheet = writer.sheets['Produtos']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        return filename
    
    def generate_stock_movements_report(self, movements: List[Dict[str, Any]], filename: str = None) -> str:
        """Gera relatório de movimentações de estoque em Excel"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"relatorio_movimentacoes_{timestamp}.xlsx"
        
        # Preparar dados
        data = []
        for movement in movements:
            data.append({
                'ID': movement['id'],
                'Produto': movement.get('product_name', ''),
                'Quantidade': movement['quantity'],
                'Tipo': 'Entrada' if movement['type'] == 'entrada' else 'Saída',
                'Usuário': movement.get('user_name', ''),
                'Data': self._format_datetime(movement['date']),
                'Descrição': movement['description'] or ''
            })
        
        # Criar DataFrame
        df = pd.DataFrame(data)
        
        # Salvar Excel
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Movimentações', index=False)
            
            # Ajustar largura das colunas
            worksheet = writer.sheets['Movimentações']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        return filename
    
    def generate_finance_report(self, finances: List[Dict[str, Any]], filename: str = None) -> str:
        """Gera relatório financeiro em Excel"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"relatorio_financeiro_{timestamp}.xlsx"
        
        # Preparar dados
        data = []
        for finance in finances:
            data.append({
                'ID': finance['id'],
                'Descrição': finance['description'],
                'Tipo': 'A Pagar' if finance['type'] == 'pagar' else 'A Receber',
                'Categoria': finance['category'],
                'Valor': f"R$ {finance['amount']:.2f}",
                'Data Vencimento': self._format_date(finance['due_date']),
                'Status': finance['status'].title(),
                'Usuário': finance.get('user_name', ''),
                'Data Cadastro': self._format_date(finance['created_at']),
                'Última Atualização': self._format_date(finance['updated_at'])
            })
        
        # Criar DataFrame
        df = pd.DataFrame(data)
        
        # Salvar Excel
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Financeiro', index=False)
            
            # Ajustar largura das colunas
            worksheet = writer.sheets['Financeiro']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        return filename
    
    def generate_dashboard_summary(self, summary_data: Dict[str, Any], filename: str = None) -> str:
        """Gera resumo do dashboard em Excel"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"resumo_dashboard_{timestamp}.xlsx"
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Resumo geral
            summary_df = pd.DataFrame([
                {'Métrica': 'Total de Clientes', 'Valor': summary_data.get('total_clients', 0)},
                {'Métrica': 'Total de Produtos', 'Valor': summary_data.get('total_products', 0)},
                {'Métrica': 'Produtos com Estoque Baixo', 'Valor': summary_data.get('low_stock_products', 0)},
                {'Métrica': 'Contas a Pagar (Mês)', 'Valor': f"R$ {summary_data.get('total_payable', 0):.2f}"},
                {'Métrica': 'Contas a Receber (Mês)', 'Valor': f"R$ {summary_data.get('total_receivable', 0):.2f}"},
                {'Métrica': 'Saldo do Mês', 'Valor': f"R$ {summary_data.get('monthly_balance', 0):.2f}"}
            ])
            
            summary_df.to_excel(writer, sheet_name='Resumo', index=False)
            
            # Ajustar largura das colunas
            worksheet = writer.sheets['Resumo']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        return filename
    
    def _format_date(self, date_value) -> str:
        """Formata data para string"""
        if not date_value:
            return ""
        
        try:
            if isinstance(date_value, str):
                date_obj = datetime.strptime(date_value, '%Y-%m-%d')
            else:
                date_obj = date_value
            
            return date_obj.strftime(self.date_format)
        except:
            return str(date_value)
    
    def _format_datetime(self, datetime_value) -> str:
        """Formata data e hora para string"""
        if not datetime_value:
            return ""
        
        try:
            if isinstance(datetime_value, str):
                datetime_obj = datetime.strptime(datetime_value, '%Y-%m-%d %H:%M:%S')
            else:
                datetime_obj = datetime_value
            
            return datetime_obj.strftime(self.datetime_format)
        except:
            return str(datetime_value)
