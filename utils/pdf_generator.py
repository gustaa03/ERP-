"""
Gerador de relatórios em PDF
"""
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
from typing import List, Dict, Any
from config import REPORT_CONFIG

class PDFGenerator:
    """Classe para gerar relatórios em PDF"""
    
    def __init__(self):
        self.date_format = REPORT_CONFIG["date_format"]
        self.datetime_format = REPORT_CONFIG["datetime_format"]
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Configura estilos personalizados"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=12,
            spaceAfter=12,
            textColor=colors.darkblue
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomNormal',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6
        ))
    
    def generate_clients_report(self, clients: List[Dict[str, Any]], filename: str = None) -> str:
        """Gera relatório de clientes em PDF"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"relatorio_clientes_{timestamp}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        
        # Título
        title = Paragraph("Relatório de Clientes", self.styles['CustomTitle'])
        story.append(title)
        story.append(Spacer(1, 12))
        
        # Data de geração
        date_str = datetime.now().strftime("%d/%m/%Y %H:%M")
        date_para = Paragraph(f"Gerado em: {date_str}", self.styles['CustomNormal'])
        story.append(date_para)
        story.append(Spacer(1, 20))
        
        # Tabela de clientes
        if clients:
            # Cabeçalho da tabela
            data = [['ID', 'Nome', 'CPF/CNPJ', 'Telefone', 'E-mail', 'Data Cadastro']]
            
            # Dados dos clientes
            for client in clients:
                data.append([
                    str(client['id']),
                    client['name'][:30] + '...' if len(client['name']) > 30 else client['name'],
                    client['cpf_cnpj'],
                    client['phone'] or '',
                    client['email'][:25] + '...' if client['email'] and len(client['email']) > 25 else (client['email'] or ''),
                    self._format_date(client['created_at'])
                ])
            
            # Criar tabela
            table = Table(data, colWidths=[0.5*inch, 2*inch, 1.2*inch, 1*inch, 1.5*inch, 1*inch])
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
        else:
            no_data = Paragraph("Nenhum cliente encontrado.", self.styles['CustomNormal'])
            story.append(no_data)
        
        # Gerar PDF
        doc.build(story)
        return filename
    
    def generate_products_report(self, products: List[Dict[str, Any]], filename: str = None) -> str:
        """Gera relatório de produtos em PDF"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"relatorio_produtos_{timestamp}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        
        # Título
        title = Paragraph("Relatório de Produtos", self.styles['CustomTitle'])
        story.append(title)
        story.append(Spacer(1, 12))
        
        # Data de geração
        date_str = datetime.now().strftime("%d/%m/%Y %H:%M")
        date_para = Paragraph(f"Gerado em: {date_str}", self.styles['CustomNormal'])
        story.append(date_para)
        story.append(Spacer(1, 20))
        
        # Tabela de produtos
        if products:
            # Cabeçalho da tabela
            data = [['Código', 'Descrição', 'Categoria', 'Preço Custo', 'Preço Venda', 'Estoque', 'Status']]
            
            # Dados dos produtos
            for product in products:
                status = 'Estoque Baixo' if product['quantity'] <= product['min_stock'] else 'Normal'
                data.append([
                    product['code'],
                    product['description'][:25] + '...' if len(product['description']) > 25 else product['description'],
                    product['category'] or '',
                    f"R$ {product['cost_price']:.2f}",
                    f"R$ {product['sale_price']:.2f}",
                    str(product['quantity']),
                    status
                ])
            
            # Criar tabela
            table = Table(data, colWidths=[0.8*inch, 2*inch, 1*inch, 1*inch, 1*inch, 0.6*inch, 1*inch])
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
        else:
            no_data = Paragraph("Nenhum produto encontrado.", self.styles['CustomNormal'])
            story.append(no_data)
        
        # Gerar PDF
        doc.build(story)
        return filename
    
    def generate_finance_report(self, finances: List[Dict[str, Any]], filename: str = None) -> str:
        """Gera relatório financeiro em PDF"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"relatorio_financeiro_{timestamp}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        
        # Título
        title = Paragraph("Relatório Financeiro", self.styles['CustomTitle'])
        story.append(title)
        story.append(Spacer(1, 12))
        
        # Data de geração
        date_str = datetime.now().strftime("%d/%m/%Y %H:%M")
        date_para = Paragraph(f"Gerado em: {date_str}", self.styles['CustomNormal'])
        story.append(date_para)
        story.append(Spacer(1, 20))
        
        # Resumo financeiro
        total_payable = sum(f['amount'] for f in finances if f['type'] == 'pagar')
        total_receivable = sum(f['amount'] for f in finances if f['type'] == 'receber')
        balance = total_receivable - total_payable
        
        summary_data = [
            ['Total a Pagar', f"R$ {total_payable:.2f}"],
            ['Total a Receber', f"R$ {total_receivable:.2f}"],
            ['Saldo', f"R$ {balance:.2f}"]
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 1.5*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.lightblue),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 20))
        
        # Tabela de contas
        if finances:
            # Cabeçalho da tabela
            data = [['Descrição', 'Tipo', 'Categoria', 'Valor', 'Vencimento', 'Status']]
            
            # Dados das contas
            for finance in finances:
                data.append([
                    finance['description'][:30] + '...' if len(finance['description']) > 30 else finance['description'],
                    'A Pagar' if finance['type'] == 'pagar' else 'A Receber',
                    finance['category'],
                    f"R$ {finance['amount']:.2f}",
                    self._format_date(finance['due_date']),
                    finance['status'].title()
                ])
            
            # Criar tabela
            table = Table(data, colWidths=[2*inch, 1*inch, 1*inch, 1*inch, 1*inch, 1*inch])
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
        else:
            no_data = Paragraph("Nenhuma conta encontrada.", self.styles['CustomNormal'])
            story.append(no_data)
        
        # Gerar PDF
        doc.build(story)
        return filename
    
    def generate_dashboard_summary(self, summary_data: Dict[str, Any], filename: str = None) -> str:
        """Gera resumo do dashboard em PDF"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"resumo_dashboard_{timestamp}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        
        # Título
        title = Paragraph("Resumo do Dashboard", self.styles['CustomTitle'])
        story.append(title)
        story.append(Spacer(1, 12))
        
        # Data de geração
        date_str = datetime.now().strftime("%d/%m/%Y %H:%M")
        date_para = Paragraph(f"Gerado em: {date_str}", self.styles['CustomNormal'])
        story.append(date_para)
        story.append(Spacer(1, 20))
        
        # Dados do resumo
        data = [
            ['Métrica', 'Valor'],
            ['Total de Clientes', str(summary_data.get('total_clients', 0))],
            ['Total de Produtos', str(summary_data.get('total_products', 0))],
            ['Produtos com Estoque Baixo', str(summary_data.get('low_stock_products', 0))],
            ['Contas a Pagar (Mês)', f"R$ {summary_data.get('total_payable', 0):.2f}"],
            ['Contas a Receber (Mês)', f"R$ {summary_data.get('total_receivable', 0):.2f}"],
            ['Saldo do Mês', f"R$ {summary_data.get('monthly_balance', 0):.2f}"]
        ]
        
        # Criar tabela
        table = Table(data, colWidths=[3*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        story.append(table)
        
        # Gerar PDF
        doc.build(story)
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
