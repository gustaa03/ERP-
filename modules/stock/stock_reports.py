"""
Relatórios do Módulo de Estoque
"""
from utils.excel_generator import ExcelGenerator
from utils.pdf_generator import PDFGenerator
from database.models import Product, StockMovement, Log
from typing import List, Dict, Any

class StockReports:
    """Classe para geração de relatórios de estoque"""
    
    def __init__(self, current_user):
        self.current_user = current_user
        self.excel_generator = ExcelGenerator()
        self.pdf_generator = PDFGenerator()
    
    def generate_inventory_report(self, format_type: str = 'excel') -> dict:
        """
        Gera relatório de inventário
        
        Args:
            format_type: Tipo de exportação ('excel' ou 'pdf')
            
        Returns:
            dict: Resultado da geração
        """
        try:
            products = Product.get_all()
            
            if not products:
                return {
                    'success': False,
                    'message': 'Nenhum produto encontrado para o relatório.'
                }
            
            # Calcular estatísticas
            total_value = sum(p['quantity'] * p['cost_price'] for p in products)
            low_stock_count = len([p for p in products if p['quantity'] <= p['min_stock']])
            out_of_stock_count = len([p for p in products if p['quantity'] == 0])
            
            # Preparar dados do relatório
            report_data = {
                'products': products,
                'statistics': {
                    'total_products': len(products),
                    'total_value': total_value,
                    'low_stock_count': low_stock_count,
                    'out_of_stock_count': out_of_stock_count
                }
            }
            
            if format_type.lower() == 'excel':
                filename = self._export_inventory_to_excel(report_data)
            elif format_type.lower() == 'pdf':
                filename = self._export_inventory_to_pdf(report_data)
            else:
                return {
                    'success': False,
                    'message': 'Formato de exportação inválido.'
                }
            
            Log.create(
                self.current_user['id'], 
                f"Relatório de inventário exportado ({format_type.upper()})", 
                "stock"
            )
            
            return {
                'success': True,
                'message': f'Relatório de inventário exportado: {filename}',
                'filename': filename
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Erro ao gerar relatório de inventário: {str(e)}'
            }
    
    def generate_low_stock_report(self, format_type: str = 'excel') -> dict:
        """
        Gera relatório de produtos com estoque baixo
        
        Args:
            format_type: Tipo de exportação ('excel' ou 'pdf')
            
        Returns:
            dict: Resultado da geração
        """
        try:
            products = Product.get_low_stock()
            
            if not products:
                return {
                    'success': False,
                    'message': 'Nenhum produto com estoque baixo encontrado.'
                }
            
            # Calcular estatísticas
            total_deficit = sum(p['min_stock'] - p['quantity'] for p in products)
            total_value_deficit = sum((p['min_stock'] - p['quantity']) * p['cost_price'] for p in products)
            
            # Preparar dados do relatório
            report_data = {
                'products': products,
                'statistics': {
                    'total_products': len(products),
                    'total_deficit': total_deficit,
                    'total_value_deficit': total_value_deficit
                }
            }
            
            if format_type.lower() == 'excel':
                filename = self._export_low_stock_to_excel(report_data)
            elif format_type.lower() == 'pdf':
                filename = self._export_low_stock_to_pdf(report_data)
            else:
                return {
                    'success': False,
                    'message': 'Formato de exportação inválido.'
                }
            
            Log.create(
                self.current_user['id'], 
                f"Relatório de estoque baixo exportado ({format_type.upper()})", 
                "stock"
            )
            
            return {
                'success': True,
                'message': f'Relatório de estoque baixo exportado: {filename}',
                'filename': filename
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Erro ao gerar relatório de estoque baixo: {str(e)}'
            }
    
    def generate_movements_report(self, format_type: str = 'excel', 
                                 start_date: str = None, end_date: str = None) -> dict:
        """
        Gera relatório de movimentações de estoque
        
        Args:
            format_type: Tipo de exportação ('excel' ou 'pdf')
            start_date: Data inicial (opcional)
            end_date: Data final (opcional)
            
        Returns:
            dict: Resultado da geração
        """
        try:
            from database.db_connection import get_db
            
            conn = get_db()
            cursor = conn.cursor()
            
            # Construir query com filtros de data
            query = """
                SELECT sm.*, p.description as product_name, u.full_name as user_name
                FROM stock_movements sm
                JOIN products p ON sm.product_id = p.id
                JOIN users u ON sm.user_id = u.id
            """
            params = []
            
            if start_date and end_date:
                query += " WHERE DATE(sm.date) BETWEEN ? AND ?"
                params.extend([start_date, end_date])
            elif start_date:
                query += " WHERE DATE(sm.date) >= ?"
                params.append(start_date)
            elif end_date:
                query += " WHERE DATE(sm.date) <= ?"
                params.append(end_date)
            
            query += " ORDER BY sm.date DESC"
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            movements = [dict(row) for row in results]
            
            conn.close()
            
            if not movements:
                return {
                    'success': False,
                    'message': 'Nenhuma movimentação encontrada para o período.'
                }
            
            # Calcular estatísticas
            entrada_count = len([m for m in movements if m['type'] == 'entrada'])
            saida_count = len([m for m in movements if m['type'] == 'saida'])
            entrada_quantity = sum(m['quantity'] for m in movements if m['type'] == 'entrada')
            saida_quantity = sum(m['quantity'] for m in movements if m['type'] == 'saida')
            
            # Preparar dados do relatório
            report_data = {
                'movements': movements,
                'statistics': {
                    'total_movements': len(movements),
                    'entrada_count': entrada_count,
                    'saida_count': saida_count,
                    'entrada_quantity': entrada_quantity,
                    'saida_quantity': saida_quantity,
                    'net_quantity': entrada_quantity - saida_quantity
                }
            }
            
            if format_type.lower() == 'excel':
                filename = self._export_movements_to_excel(report_data)
            elif format_type.lower() == 'pdf':
                filename = self._export_movements_to_pdf(report_data)
            else:
                return {
                    'success': False,
                    'message': 'Formato de exportação inválido.'
                }
            
            Log.create(
                self.current_user['id'], 
                f"Relatório de movimentações exportado ({format_type.upper()})", 
                "stock"
            )
            
            return {
                'success': True,
                'message': f'Relatório de movimentações exportado: {filename}',
                'filename': filename
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Erro ao gerar relatório de movimentações: {str(e)}'
            }
    
    def generate_abc_curve_report(self, format_type: str = 'excel') -> dict:
        """
        Gera relatório da curva ABC
        
        Args:
            format_type: Tipo de exportação ('excel' ou 'pdf')
            
        Returns:
            dict: Resultado da geração
        """
        try:
            from database.db_connection import get_db
            
            conn = get_db()
            cursor = conn.cursor()
            
            # Buscar produtos ordenados por valor de venda
            cursor.execute("""
                SELECT code, description, category, sale_price, quantity,
                       (sale_price * quantity) as total_value
                FROM products
                WHERE sale_price > 0 AND quantity > 0
                ORDER BY total_value DESC
            """)
            results = cursor.fetchall()
            products = [dict(row) for row in results]
            
            conn.close()
            
            if not products:
                return {
                    'success': False,
                    'message': 'Nenhum produto encontrado para análise ABC.'
                }
            
            # Calcular percentuais acumulados
            total_value = sum(p['total_value'] for p in products)
            cumulative_value = 0
            
            for product in products:
                cumulative_value += product['total_value']
                product['percentage'] = (product['total_value'] / total_value) * 100
                product['cumulative_percentage'] = (cumulative_value / total_value) * 100
                
                # Classificar ABC
                if product['cumulative_percentage'] <= 80:
                    product['abc_class'] = 'A'
                elif product['cumulative_percentage'] <= 95:
                    product['abc_class'] = 'B'
                else:
                    product['abc_class'] = 'C'
            
            # Contar por classe
            class_counts = {'A': 0, 'B': 0, 'C': 0}
            for product in products:
                class_counts[product['abc_class']] += 1
            
            # Preparar dados do relatório
            report_data = {
                'products': products,
                'statistics': {
                    'total_products': len(products),
                    'total_value': total_value,
                    'class_counts': class_counts
                }
            }
            
            if format_type.lower() == 'excel':
                filename = self._export_abc_to_excel(report_data)
            elif format_type.lower() == 'pdf':
                filename = self._export_abc_to_pdf(report_data)
            else:
                return {
                    'success': False,
                    'message': 'Formato de exportação inválido.'
                }
            
            Log.create(
                self.current_user['id'], 
                f"Relatório de curva ABC exportado ({format_type.upper()})", 
                "stock"
            )
            
            return {
                'success': True,
                'message': f'Relatório de curva ABC exportado: {filename}',
                'filename': filename
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Erro ao gerar relatório de curva ABC: {str(e)}'
            }
    
    def _export_inventory_to_excel(self, report_data: dict) -> str:
        """Exporta relatório de inventário para Excel"""
        import pandas as pd
        from datetime import datetime
        
        products = report_data['products']
        stats = report_data['statistics']
        
        # Preparar dados para Excel
        data = []
        for product in products:
            data.append({
                'Código': product['code'],
                'Descrição': product['description'],
                'Categoria': product['category'] or '',
                'Fornecedor': product['supplier'] or '',
                'Preço Custo': f"R$ {product['cost_price']:.2f}",
                'Preço Venda': f"R$ {product['sale_price']:.2f}",
                'Quantidade': product['quantity'],
                'Estoque Mínimo': product['min_stock'],
                'Status': 'Estoque Baixo' if product['quantity'] <= product['min_stock'] else 'Normal',
                'Valor Total': f"R$ {product['quantity'] * product['cost_price']:.2f}"
            })
        
        # Gerar nome do arquivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"relatorio_inventario_{timestamp}.xlsx"
        
        # Salvar Excel
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Dados dos produtos
            df_products = pd.DataFrame(data)
            df_products.to_excel(writer, sheet_name='Inventário', index=False)
            
            # Estatísticas
            stats_data = [
                ['Métrica', 'Valor'],
                ['Total de Produtos', stats['total_products']],
                ['Valor Total do Estoque', f"R$ {stats['total_value']:.2f}"],
                ['Produtos com Estoque Baixo', stats['low_stock_count']],
                ['Produtos Sem Estoque', stats['out_of_stock_count']]
            ]
            
            df_stats = pd.DataFrame(stats_data)
            df_stats.to_excel(writer, sheet_name='Estatísticas', index=False)
        
        return filename
    
    def _export_inventory_to_pdf(self, report_data: dict) -> str:
        """Exporta relatório de inventário para PDF"""
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib import colors
        from datetime import datetime
        
        products = report_data['products']
        stats = report_data['statistics']
        
        # Gerar nome do arquivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"relatorio_inventario_{timestamp}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Título
        title = Paragraph("Relatório de Inventário", styles['Title'])
        story.append(title)
        story.append(Spacer(1, 20))
        
        # Data de geração
        date_str = datetime.now().strftime("%d/%m/%Y %H:%M")
        date_para = Paragraph(f"Gerado em: {date_str}", styles['Normal'])
        story.append(date_para)
        story.append(Spacer(1, 20))
        
        # Estatísticas
        stats_data = [
            ['Métrica', 'Valor'],
            ['Total de Produtos', str(stats['total_products'])],
            ['Valor Total do Estoque', f"R$ {stats['total_value']:.2f}"],
            ['Produtos com Estoque Baixo', str(stats['low_stock_count'])],
            ['Produtos Sem Estoque', str(stats['out_of_stock_count'])]
        ]
        
        stats_table = Table(stats_data, colWidths=[3*72, 2*72])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        story.append(stats_table)
        story.append(Spacer(1, 20))
        
        # Tabela de produtos (limitada para PDF)
        if products:
            # Cabeçalho da tabela
            data = [['Código', 'Descrição', 'Quantidade', 'Preço Custo', 'Valor Total', 'Status']]
            
            # Dados dos produtos (limitado a 50 para PDF)
            for product in products[:50]:
                status = 'Estoque Baixo' if product['quantity'] <= product['min_stock'] else 'Normal'
                data.append([
                    product['code'],
                    product['description'][:30] + '...' if len(product['description']) > 30 else product['description'],
                    str(product['quantity']),
                    f"R$ {product['cost_price']:.2f}",
                    f"R$ {product['quantity'] * product['cost_price']:.2f}",
                    status
                ])
            
            # Criar tabela
            table = Table(data, colWidths=[0.8*72, 2*72, 0.6*72, 1*72, 1*72, 1*72])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            story.append(table)
            
            if len(products) > 50:
                story.append(Spacer(1, 10))
                note = Paragraph(f"<i>Nota: Mostrando apenas os primeiros 50 produtos de {len(products)} total.</i>", styles['Normal'])
                story.append(note)
        
        # Gerar PDF
        doc.build(story)
        return filename
    
    def _export_low_stock_to_excel(self, report_data: dict) -> str:
        """Exporta relatório de estoque baixo para Excel"""
        import pandas as pd
        from datetime import datetime
        
        products = report_data['products']
        stats = report_data['statistics']
        
        # Preparar dados para Excel
        data = []
        for product in products:
            deficit = product['min_stock'] - product['quantity']
            data.append({
                'Código': product['code'],
                'Descrição': product['description'],
                'Categoria': product['category'] or '',
                'Fornecedor': product['supplier'] or '',
                'Quantidade Atual': product['quantity'],
                'Estoque Mínimo': product['min_stock'],
                'Déficit': deficit,
                'Preço Custo': f"R$ {product['cost_price']:.2f}",
                'Valor do Déficit': f"R$ {deficit * product['cost_price']:.2f}"
            })
        
        # Gerar nome do arquivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"relatorio_estoque_baixo_{timestamp}.xlsx"
        
        # Salvar Excel
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Dados dos produtos
            df_products = pd.DataFrame(data)
            df_products.to_excel(writer, sheet_name='Estoque Baixo', index=False)
            
            # Estatísticas
            stats_data = [
                ['Métrica', 'Valor'],
                ['Total de Produtos', stats['total_products']],
                ['Total de Déficit', stats['total_deficit']],
                ['Valor do Déficit', f"R$ {stats['total_value_deficit']:.2f}"]
            ]
            
            df_stats = pd.DataFrame(stats_data)
            df_stats.to_excel(writer, sheet_name='Estatísticas', index=False)
        
        return filename
    
    def _export_low_stock_to_pdf(self, report_data: dict) -> str:
        """Exporta relatório de estoque baixo para PDF"""
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib import colors
        from datetime import datetime
        
        products = report_data['products']
        stats = report_data['statistics']
        
        # Gerar nome do arquivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"relatorio_estoque_baixo_{timestamp}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Título
        title = Paragraph("Relatório de Produtos com Estoque Baixo", styles['Title'])
        story.append(title)
        story.append(Spacer(1, 20))
        
        # Data de geração
        date_str = datetime.now().strftime("%d/%m/%Y %H:%M")
        date_para = Paragraph(f"Gerado em: {date_str}", styles['Normal'])
        story.append(date_para)
        story.append(Spacer(1, 20))
        
        # Estatísticas
        stats_data = [
            ['Métrica', 'Valor'],
            ['Total de Produtos', str(stats['total_products'])],
            ['Total de Déficit', str(stats['total_deficit'])],
            ['Valor do Déficit', f"R$ {stats['total_value_deficit']:.2f}"]
        ]
        
        stats_table = Table(stats_data, colWidths=[3*72, 2*72])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        story.append(stats_table)
        story.append(Spacer(1, 20))
        
        # Tabela de produtos
        if products:
            # Cabeçalho da tabela
            data = [['Código', 'Descrição', 'Quantidade', 'Mínimo', 'Déficit', 'Valor Déficit']]
            
            # Dados dos produtos
            for product in products:
                deficit = product['min_stock'] - product['quantity']
                data.append([
                    product['code'],
                    product['description'][:25] + '...' if len(product['description']) > 25 else product['description'],
                    str(product['quantity']),
                    str(product['min_stock']),
                    str(deficit),
                    f"R$ {deficit * product['cost_price']:.2f}"
                ])
            
            # Criar tabela
            table = Table(data, colWidths=[0.8*72, 2*72, 0.6*72, 0.6*72, 0.6*72, 1*72])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            story.append(table)
        
        # Gerar PDF
        doc.build(story)
        return filename
    
    def _export_movements_to_excel(self, report_data: dict) -> str:
        """Exporta relatório de movimentações para Excel"""
        import pandas as pd
        from datetime import datetime
        
        movements = report_data['movements']
        stats = report_data['statistics']
        
        # Preparar dados para Excel
        data = []
        for movement in movements:
            data.append({
                'ID': movement['id'],
                'Produto': movement['product_name'],
                'Quantidade': movement['quantity'],
                'Tipo': 'Entrada' if movement['type'] == 'entrada' else 'Saída',
                'Usuário': movement['user_name'],
                'Data': movement['date'],
                'Descrição': movement['description'] or ''
            })
        
        # Gerar nome do arquivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"relatorio_movimentacoes_{timestamp}.xlsx"
        
        # Salvar Excel
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Dados das movimentações
            df_movements = pd.DataFrame(data)
            df_movements.to_excel(writer, sheet_name='Movimentações', index=False)
            
            # Estatísticas
            stats_data = [
                ['Métrica', 'Valor'],
                ['Total de Movimentações', stats['total_movements']],
                ['Entradas', stats['entrada_count']],
                ['Saídas', stats['saida_count']],
                ['Quantidade Entrada', stats['entrada_quantity']],
                ['Quantidade Saída', stats['saida_quantity']],
                ['Saldo Líquido', stats['net_quantity']]
            ]
            
            df_stats = pd.DataFrame(stats_data)
            df_stats.to_excel(writer, sheet_name='Estatísticas', index=False)
        
        return filename
    
    def _export_movements_to_pdf(self, report_data: dict) -> str:
        """Exporta relatório de movimentações para PDF"""
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib import colors
        from datetime import datetime
        
        movements = report_data['movements']
        stats = report_data['statistics']
        
        # Gerar nome do arquivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"relatorio_movimentacoes_{timestamp}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Título
        title = Paragraph("Relatório de Movimentações de Estoque", styles['Title'])
        story.append(title)
        story.append(Spacer(1, 20))
        
        # Data de geração
        date_str = datetime.now().strftime("%d/%m/%Y %H:%M")
        date_para = Paragraph(f"Gerado em: {date_str}", styles['Normal'])
        story.append(date_para)
        story.append(Spacer(1, 20))
        
        # Estatísticas
        stats_data = [
            ['Métrica', 'Valor'],
            ['Total de Movimentações', str(stats['total_movements'])],
            ['Entradas', str(stats['entrada_count'])],
            ['Saídas', str(stats['saida_count'])],
            ['Quantidade Entrada', str(stats['entrada_quantity'])],
            ['Quantidade Saída', str(stats['saida_quantity'])],
            ['Saldo Líquido', str(stats['net_quantity'])]
        ]
        
        stats_table = Table(stats_data, colWidths=[3*72, 2*72])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        story.append(stats_table)
        story.append(Spacer(1, 20))
        
        # Tabela de movimentações (limitada para PDF)
        if movements:
            # Cabeçalho da tabela
            data = [['Produto', 'Quantidade', 'Tipo', 'Usuário', 'Data', 'Descrição']]
            
            # Dados das movimentações (limitado a 50 para PDF)
            for movement in movements[:50]:
                movement_type = 'Entrada' if movement['type'] == 'entrada' else 'Saída'
                data.append([
                    movement['product_name'][:20] + '...' if len(movement['product_name']) > 20 else movement['product_name'],
                    str(movement['quantity']),
                    movement_type,
                    movement['user_name'],
                    movement['date'][:10],  # Apenas a data
                    movement['description'][:30] + '...' if movement['description'] and len(movement['description']) > 30 else (movement['description'] or '')
                ])
            
            # Criar tabela
            table = Table(data, colWidths=[1.5*72, 0.6*72, 0.8*72, 1*72, 1*72, 1.5*72])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            story.append(table)
            
            if len(movements) > 50:
                story.append(Spacer(1, 10))
                note = Paragraph(f"<i>Nota: Mostrando apenas as primeiras 50 movimentações de {len(movements)} total.</i>", styles['Normal'])
                story.append(note)
        
        # Gerar PDF
        doc.build(story)
        return filename
    
    def _export_abc_to_excel(self, report_data: dict) -> str:
        """Exporta relatório de curva ABC para Excel"""
        import pandas as pd
        from datetime import datetime
        
        products = report_data['products']
        stats = report_data['statistics']
        
        # Preparar dados para Excel
        data = []
        for product in products:
            data.append({
                'Código': product['code'],
                'Descrição': product['description'],
                'Categoria': product['category'] or '',
                'Preço Venda': f"R$ {product['sale_price']:.2f}",
                'Quantidade': product['quantity'],
                'Valor Total': f"R$ {product['total_value']:.2f}",
                'Percentual': f"{product['percentage']:.2f}%",
                'Percentual Acumulado': f"{product['cumulative_percentage']:.2f}%",
                'Classe ABC': product['abc_class']
            })
        
        # Gerar nome do arquivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"relatorio_curva_abc_{timestamp}.xlsx"
        
        # Salvar Excel
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Dados dos produtos
            df_products = pd.DataFrame(data)
            df_products.to_excel(writer, sheet_name='Curva ABC', index=False)
            
            # Estatísticas por classe
            class_stats = [
                ['Classe', 'Quantidade', 'Percentual'],
                ['A', stats['class_counts']['A'], f"{(stats['class_counts']['A'] / stats['total_products']) * 100:.1f}%"],
                ['B', stats['class_counts']['B'], f"{(stats['class_counts']['B'] / stats['total_products']) * 100:.1f}%"],
                ['C', stats['class_counts']['C'], f"{(stats['class_counts']['C'] / stats['total_products']) * 100:.1f}%"]
            ]
            
            df_class_stats = pd.DataFrame(class_stats)
            df_class_stats.to_excel(writer, sheet_name='Estatísticas por Classe', index=False)
        
        return filename
    
    def _export_abc_to_pdf(self, report_data: dict) -> str:
        """Exporta relatório de curva ABC para PDF"""
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib import colors
        from datetime import datetime
        
        products = report_data['products']
        stats = report_data['statistics']
        
        # Gerar nome do arquivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"relatorio_curva_abc_{timestamp}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Título
        title = Paragraph("Relatório de Curva ABC", styles['Title'])
        story.append(title)
        story.append(Spacer(1, 20))
        
        # Data de geração
        date_str = datetime.now().strftime("%d/%m/%Y %H:%M")
        date_para = Paragraph(f"Gerado em: {date_str}", styles['Normal'])
        story.append(date_para)
        story.append(Spacer(1, 20))
        
        # Estatísticas por classe
        class_stats = [
            ['Classe', 'Quantidade', 'Percentual'],
            ['A', str(stats['class_counts']['A']), f"{(stats['class_counts']['A'] / stats['total_products']) * 100:.1f}%"],
            ['B', str(stats['class_counts']['B']), f"{(stats['class_counts']['B'] / stats['total_products']) * 100:.1f}%"],
            ['C', str(stats['class_counts']['C']), f"{(stats['class_counts']['C'] / stats['total_products']) * 100:.1f}%"]
        ]
        
        class_table = Table(class_stats, colWidths=[1*72, 2*72, 2*72])
        class_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        story.append(class_table)
        story.append(Spacer(1, 20))
        
        # Tabela de produtos (limitada para PDF)
        if products:
            # Cabeçalho da tabela
            data = [['Código', 'Descrição', 'Valor Total', 'Percentual', 'Classe ABC']]
            
            # Dados dos produtos (limitado a 30 para PDF)
            for product in products[:30]:
                data.append([
                    product['code'],
                    product['description'][:20] + '...' if len(product['description']) > 20 else product['description'],
                    f"R$ {product['total_value']:.2f}",
                    f"{product['percentage']:.1f}%",
                    product['abc_class']
                ])
            
            # Criar tabela
            table = Table(data, colWidths=[0.8*72, 2*72, 1.2*72, 1*72, 0.8*72])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            story.append(table)
            
            if len(products) > 30:
                story.append(Spacer(1, 10))
                note = Paragraph(f"<i>Nota: Mostrando apenas os primeiros 30 produtos de {len(products)} total.</i>", styles['Normal'])
                story.append(note)
        
        # Gerar PDF
        doc.build(story)
        return filename
