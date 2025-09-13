"""
Funcionalidades de Exportação do Módulo de Fornecedores
"""
from utils.excel_generator import ExcelGenerator
from utils.pdf_generator import PDFGenerator
from database.models import Supplier, Log
from typing import List, Dict, Any

class SuppliersExport:
    """Classe para exportação de dados de fornecedores"""
    
    def __init__(self, current_user):
        self.current_user = current_user
        self.excel_generator = ExcelGenerator()
        self.pdf_generator = PDFGenerator()
    
    def export_to_excel(self, suppliers: List[Dict[str, Any]] = None, 
                       filename: str = None) -> dict:
        """
        Exporta fornecedores para Excel
        
        Args:
            suppliers: Lista de fornecedores (se None, busca todos)
            filename: Nome do arquivo (se None, gera automaticamente)
            
        Returns:
            dict: Resultado da exportação
        """
        try:
            if suppliers is None:
                suppliers = Supplier.get_all()
            
            if not suppliers:
                return {
                    'success': False,
                    'message': 'Nenhum fornecedor para exportar.'
                }
            
            filename = self.excel_generator.generate_suppliers_report(suppliers, filename)
            
            # Registrar no log
            Log.create(
                self.current_user['id'], 
                f"Relatório de fornecedores exportado para Excel: {filename}", 
                "suppliers"
            )
            
            return {
                'success': True,
                'message': f'Relatório exportado com sucesso: {filename}',
                'filename': filename,
                'total_records': len(suppliers)
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Erro ao exportar para Excel: {str(e)}'
            }
    
    def export_to_pdf(self, suppliers: List[Dict[str, Any]] = None, 
                     filename: str = None) -> dict:
        """
        Exporta fornecedores para PDF
        
        Args:
            suppliers: Lista de fornecedores (se None, busca todos)
            filename: Nome do arquivo (se None, gera automaticamente)
            
        Returns:
            dict: Resultado da exportação
        """
        try:
            if suppliers is None:
                suppliers = Supplier.get_all()
            
            if not suppliers:
                return {
                    'success': False,
                    'message': 'Nenhum fornecedor para exportar.'
                }
            
            filename = self.pdf_generator.generate_suppliers_report(suppliers, filename)
            
            # Registrar no log
            Log.create(
                self.current_user['id'], 
                f"Relatório de fornecedores exportado para PDF: {filename}", 
                "suppliers"
            )
            
            return {
                'success': True,
                'message': f'Relatório exportado com sucesso: {filename}',
                'filename': filename,
                'total_records': len(suppliers)
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Erro ao exportar para PDF: {str(e)}'
            }
    
    def export_filtered_suppliers(self, filter_type: str, filter_value: str, 
                                  format_type: str = 'excel') -> dict:
        """
        Exporta fornecedores filtrados
        
        Args:
            filter_type: Tipo de filtro ('city', 'state', 'search')
            filter_value: Valor do filtro
            format_type: Formato de exportação ('excel' ou 'pdf')
            
        Returns:
            dict: Resultado da exportação
        """
        try:
            suppliers = []
            
            if filter_type == 'city':
                suppliers = self._get_suppliers_by_city(filter_value)
            elif filter_type == 'state':
                suppliers = self._get_suppliers_by_state(filter_value)
            elif filter_type == 'search':
                suppliers = Supplier.search(filter_value)
            else:
                return {
                    'success': False,
                    'message': 'Tipo de filtro inválido.'
                }
            
            if not suppliers:
                return {
                    'success': False,
                    'message': f'Nenhum fornecedor encontrado para o filtro: {filter_value}'
                }
            
            if format_type.lower() == 'excel':
                return self.export_to_excel(suppliers)
            elif format_type.lower() == 'pdf':
                return self.export_to_pdf(suppliers)
            else:
                return {
                    'success': False,
                    'message': 'Formato de exportação inválido.'
                }
        except Exception as e:
            return {
                'success': False,
                'message': f'Erro ao exportar fornecedores filtrados: {str(e)}'
            }
    
    def export_suppliers_summary(self, format_type: str = 'excel') -> dict:
        """
        Exporta resumo dos fornecedores
        
        Args:
            format_type: Formato de exportação ('excel' ou 'pdf')
            
        Returns:
            dict: Resultado da exportação
        """
        try:
            from database.db_connection import get_db
            
            conn = get_db()
            cursor = conn.cursor()
            
            # Buscar estatísticas
            cursor.execute("SELECT COUNT(*) FROM suppliers")
            total_suppliers = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(*) FROM suppliers 
                WHERE strftime('%Y-%m', created_at) = strftime('%Y-%m', 'now')
            """)
            suppliers_this_month = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(*) FROM suppliers 
                WHERE email IS NOT NULL AND email != ''
            """)
            suppliers_with_email = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(*) FROM suppliers 
                WHERE phone IS NOT NULL AND phone != ''
            """)
            suppliers_with_phone = cursor.fetchone()[0]
            
            # Buscar fornecedores por cidade
            cursor.execute("""
                SELECT 
                    CASE 
                        WHEN address LIKE '%,%' THEN 
                            TRIM(SUBSTR(address, LENGTH(address) - LENGTH(SUBSTR(address, INSTR(address, ',', -3) + 1)) + 1))
                        ELSE ''
                    END as city,
                    COUNT(*) as count
                FROM suppliers 
                WHERE address IS NOT NULL AND address != ''
                GROUP BY city
                ORDER BY count DESC
                LIMIT 10
            """)
            cities_data = cursor.fetchall()
            
            conn.close()
            
            # Preparar dados do resumo
            summary_data = {
                'total_suppliers': total_suppliers,
                'suppliers_this_month': suppliers_this_month,
                'suppliers_with_email': suppliers_with_email,
                'suppliers_with_phone': suppliers_with_phone,
                'suppliers_without_email': total_suppliers - suppliers_with_email,
                'suppliers_without_phone': total_suppliers - suppliers_with_phone,
                'top_cities': [{'city': row[0], 'count': row[1]} for row in cities_data if row[0]]
            }
            
            if format_type.lower() == 'excel':
                return self._export_summary_to_excel(summary_data)
            elif format_type.lower() == 'pdf':
                return self._export_summary_to_pdf(summary_data)
            else:
                return {
                    'success': False,
                    'message': 'Formato de exportação inválido.'
                }
        except Exception as e:
            return {
                'success': False,
                'message': f'Erro ao exportar resumo: {str(e)}'
            }
    
    def _get_suppliers_by_city(self, city: str) -> List[Dict[str, Any]]:
        """Busca fornecedores por cidade"""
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
    
    def _get_suppliers_by_state(self, state: str) -> List[Dict[str, Any]]:
        """Busca fornecedores por estado"""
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
    
    def _export_summary_to_excel(self, summary_data: dict) -> dict:
        """Exporta resumo para Excel"""
        try:
            import pandas as pd
            from datetime import datetime
            
            # Criar DataFrame com estatísticas gerais
            general_stats = pd.DataFrame([
                {'Métrica': 'Total de Fornecedores', 'Valor': summary_data['total_suppliers']},
                {'Métrica': 'Fornecedores Cadastrados Este Mês', 'Valor': summary_data['suppliers_this_month']},
                {'Métrica': 'Fornecedores com E-mail', 'Valor': summary_data['suppliers_with_email']},
                {'Métrica': 'Fornecedores com Telefone', 'Valor': summary_data['suppliers_with_phone']},
                {'Métrica': 'Fornecedores sem E-mail', 'Valor': summary_data['suppliers_without_email']},
                {'Métrica': 'Fornecedores sem Telefone', 'Valor': summary_data['suppliers_without_phone']}
            ])
            
            # Criar DataFrame com cidades
            cities_df = pd.DataFrame(summary_data['top_cities'])
            
            # Gerar nome do arquivo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"resumo_fornecedores_{timestamp}.xlsx"
            
            # Salvar Excel
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                general_stats.to_excel(writer, sheet_name='Estatísticas Gerais', index=False)
                cities_df.to_excel(writer, sheet_name='Top Cidades', index=False)
            
            Log.create(
                self.current_user['id'], 
                f"Resumo de fornecedores exportado para Excel: {filename}", 
                "suppliers"
            )
            
            return {
                'success': True,
                'message': f'Resumo exportado com sucesso: {filename}',
                'filename': filename
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Erro ao exportar resumo para Excel: {str(e)}'
            }
    
    def _export_summary_to_pdf(self, summary_data: dict) -> dict:
        """Exporta resumo para PDF"""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.lib import colors
            from datetime import datetime
            
            # Gerar nome do arquivo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"resumo_fornecedores_{timestamp}.pdf"
            
            doc = SimpleDocTemplate(filename, pagesize=A4)
            story = []
            styles = getSampleStyleSheet()
            
            # Título
            title = Paragraph("Resumo de Fornecedores", styles['Title'])
            story.append(title)
            story.append(Spacer(1, 20))
            
            # Data de geração
            date_str = datetime.now().strftime("%d/%m/%Y %H:%M")
            date_para = Paragraph(f"Gerado em: {date_str}", styles['Normal'])
            story.append(date_para)
            story.append(Spacer(1, 20))
            
            # Tabela de estatísticas
            stats_data = [
                ['Métrica', 'Valor'],
                ['Total de Fornecedores', str(summary_data['total_suppliers'])],
                ['Fornecedores Cadastrados Este Mês', str(summary_data['suppliers_this_month'])],
                ['Fornecedores com E-mail', str(summary_data['suppliers_with_email'])],
                ['Fornecedores com Telefone', str(summary_data['suppliers_with_phone'])],
                ['Fornecedores sem E-mail', str(summary_data['suppliers_without_email'])],
                ['Fornecedores sem Telefone', str(summary_data['suppliers_without_phone'])]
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
            
            # Tabela de cidades
            if summary_data['top_cities']:
                cities_title = Paragraph("Top 10 Cidades", styles['Heading2'])
                story.append(cities_title)
                story.append(Spacer(1, 10))
                
                cities_data = [['Cidade', 'Quantidade']]
                for city_data in summary_data['top_cities']:
                    cities_data.append([city_data['city'], str(city_data['count'])])
                
                cities_table = Table(cities_data, colWidths=[3*72, 2*72])
                cities_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ]))
                
                story.append(cities_table)
            
            # Gerar PDF
            doc.build(story)
            
            Log.create(
                self.current_user['id'], 
                f"Resumo de fornecedores exportado para PDF: {filename}", 
                "suppliers"
            )
            
            return {
                'success': True,
                'message': f'Resumo exportado com sucesso: {filename}',
                'filename': filename
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Erro ao exportar resumo para PDF: {str(e)}'
            }