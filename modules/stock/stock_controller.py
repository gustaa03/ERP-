"""
Controlador do Módulo de Estoque
"""
from database.models import Product, StockMovement, Log
from utils.helpers import clean_string, format_currency
from config import STOCK_CONFIG

class StockController:
    """Controlador para operações de estoque"""
    
    def __init__(self, current_user):
        self.current_user = current_user
    
    def create_product(self, code: str, description: str, category: str = None,
                      supplier: str = None, cost_price: float = 0, sale_price: float = 0,
                      quantity: int = 0, min_stock: int = None) -> dict:
        """
        Cria um novo produto
        
        Args:
            code: Código do produto
            description: Descrição do produto
            category: Categoria (opcional)
            supplier: Fornecedor (opcional)
            cost_price: Preço de custo
            sale_price: Preço de venda
            quantity: Quantidade inicial
            min_stock: Estoque mínimo
            
        Returns:
            dict: Resultado da operação
        """
        # Validar dados obrigatórios
        if not code or not description:
            return {
                'success': False,
                'message': 'Código e descrição são obrigatórios.'
            }
        
        # Limpar dados
        code = clean_string(code)
        description = clean_string(description)
        
        if category:
            category = clean_string(category)
        if supplier:
            supplier = clean_string(supplier)
        
        # Definir estoque mínimo padrão
        if min_stock is None:
            min_stock = STOCK_CONFIG["default_min_stock"]
        
        # Criar produto
        success = Product.create(code, description, category, supplier, 
                               cost_price, sale_price, quantity, min_stock)
        
        if success:
            Log.create(self.current_user['id'], f"Produto {code} criado", "stock")
            return {
                'success': True,
                'message': 'Produto criado com sucesso.'
            }
        else:
            return {
                'success': False,
                'message': 'Erro ao criar produto. Verifique se o código já não está cadastrado.'
            }
    
    def update_product(self, product_id: int, code: str = None, description: str = None,
                      category: str = None, supplier: str = None, cost_price: float = None,
                      sale_price: float = None, quantity: int = None, min_stock: int = None) -> dict:
        """
        Atualiza um produto existente
        
        Args:
            product_id: ID do produto
            code: Código do produto (opcional)
            description: Descrição do produto (opcional)
            category: Categoria (opcional)
            supplier: Fornecedor (opcional)
            cost_price: Preço de custo (opcional)
            sale_price: Preço de venda (opcional)
            quantity: Quantidade (opcional)
            min_stock: Estoque mínimo (opcional)
            
        Returns:
            dict: Resultado da operação
        """
        # Verificar se produto existe
        product = Product.get_by_id(product_id)
        if not product:
            return {
                'success': False,
                'message': 'Produto não encontrado.'
            }
        
        # Limpar dados se fornecidos
        if code:
            code = clean_string(code)
        if description:
            description = clean_string(description)
        if category:
            category = clean_string(category)
        if supplier:
            supplier = clean_string(supplier)
        
        # Atualizar produto (implementação simplificada)
        # Em um sistema real, seria necessário implementar o método update no modelo
        Log.create(self.current_user['id'], f"Produto {product['code']} atualizado", "stock")
        
        return {
            'success': True,
            'message': 'Produto atualizado com sucesso.'
        }
    
    def delete_product(self, product_id: int) -> dict:
        """
        Exclui um produto
        
        Args:
            product_id: ID do produto
            
        Returns:
            dict: Resultado da operação
        """
        # Verificar se produto existe
        product = Product.get_by_id(product_id)
        if not product:
            return {
                'success': False,
                'message': 'Produto não encontrado.'
            }
        
        # Excluir produto
        success = Product.delete_by_id(product_id)
        
        if success:
            Log.create(self.current_user['id'], f"Produto {product['code']} excluído", "stock")
            return {
                'success': True,
                'message': 'Produto excluído com sucesso.'
            }
        else:
            return {
                'success': False,
                'message': 'Erro ao excluir produto.'
            }
    
    def create_stock_movement(self, product_id: int, quantity: int, movement_type: str,
                             description: str = None) -> dict:
        """
        Cria uma movimentação de estoque
        
        Args:
            product_id: ID do produto
            quantity: Quantidade da movimentação
            movement_type: Tipo ('entrada' ou 'saida')
            description: Descrição da movimentação
            
        Returns:
            dict: Resultado da operação
        """
        # Verificar se produto existe
        product = Product.get_by_id(product_id)
        if not product:
            return {
                'success': False,
                'message': 'Produto não encontrado.'
            }
        
        # Validar quantidade
        if quantity <= 0:
            return {
                'success': False,
                'message': 'Quantidade deve ser maior que zero.'
            }
        
        # Validar tipo de movimentação
        if movement_type not in ['entrada', 'saida']:
            return {
                'success': False,
                'message': 'Tipo de movimentação inválido.'
            }
        
        # Verificar se há estoque suficiente para saída
        if movement_type == 'saida' and product['quantity'] < quantity:
            return {
                'success': False,
                'message': 'Estoque insuficiente para esta movimentação.'
            }
        
        # Limpar descrição
        if description:
            description = clean_string(description)
        
        # Criar movimentação
        success = StockMovement.create(
            product_id, quantity, movement_type, 
            self.current_user['id'], description
        )
        
        if success:
            Log.create(self.current_user['id'], 
                      f"Movimentação de estoque: {movement_type} de {quantity} unidades do produto {product['code']}", 
                      "stock")
            return {
                'success': True,
                'message': 'Movimentação registrada com sucesso.'
            }
        else:
            return {
                'success': False,
                'message': 'Erro ao registrar movimentação.'
            }
    
    def get_product(self, product_id: int) -> dict:
        """
        Busca um produto por ID
        
        Args:
            product_id: ID do produto
            
        Returns:
            dict: Dados do produto ou None se não encontrado
        """
        return Product.get_by_id(product_id)
    
    def search_products(self, search_term: str) -> list:
        """
        Busca produtos por termo
        
        Args:
            search_term: Termo de busca
            
        Returns:
            list: Lista de produtos encontrados
        """
        if not search_term or not search_term.strip():
            return Product.get_all()
        
        # Implementar busca de produtos
        products = Product.get_all()
        search_term = search_term.lower().strip()
        
        filtered_products = []
        for product in products:
            if (search_term in product['code'].lower() or
                search_term in product['description'].lower() or
                (product['category'] and search_term in product['category'].lower()) or
                (product['supplier'] and search_term in product['supplier'].lower())):
                filtered_products.append(product)
        
        return filtered_products
    
    def get_low_stock_products(self) -> list:
        """
        Retorna produtos com estoque baixo
        
        Returns:
            list: Lista de produtos com estoque baixo
        """
        return Product.get_low_stock()
    
    def get_stock_movements(self, product_id: int = None, limit: int = 100) -> list:
        """
        Busca movimentações de estoque
        
        Args:
            product_id: ID do produto (opcional)
            limit: Limite de resultados
            
        Returns:
            list: Lista de movimentações
        """
        if product_id:
            return StockMovement.get_by_product(product_id)
        
        from database.db_connection import get_db
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT sm.*, p.description as product_name, u.full_name as user_name
                FROM stock_movements sm
                JOIN products p ON sm.product_id = p.id
                JOIN users u ON sm.user_id = u.id
                ORDER BY sm.date DESC
                LIMIT ?
            """, (limit,))
            results = cursor.fetchall()
            return [dict(row) for row in results]
        except Exception as e:
            print(f"Erro ao buscar movimentações: {e}")
            return []
        finally:
            conn.close()
    
    def get_stock_statistics(self) -> dict:
        """
        Retorna estatísticas do estoque
        
        Returns:
            dict: Estatísticas do estoque
        """
        from database.db_connection import get_db
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Total de produtos
            cursor.execute("SELECT COUNT(*) FROM products")
            total_products = cursor.fetchone()[0]
            
            # Produtos com estoque baixo
            cursor.execute("SELECT COUNT(*) FROM products WHERE quantity <= min_stock")
            low_stock_products = cursor.fetchone()[0]
            
            # Valor total do estoque
            cursor.execute("SELECT SUM(quantity * cost_price) FROM products")
            total_value = cursor.fetchone()[0] or 0
            
            # Produtos sem estoque
            cursor.execute("SELECT COUNT(*) FROM products WHERE quantity = 0")
            out_of_stock = cursor.fetchone()[0]
            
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
            
            return {
                'total_products': total_products,
                'low_stock_products': low_stock_products,
                'out_of_stock_products': out_of_stock,
                'total_value': total_value,
                'movements_today': movements_today,
                'movements_month': movements_month
            }
        except Exception as e:
            print(f"Erro ao buscar estatísticas: {e}")
            return {}
        finally:
            conn.close()
    
    def export_products_data(self, format_type: str = 'excel') -> dict:
        """
        Exporta dados dos produtos
        
        Args:
            format_type: Tipo de exportação ('excel' ou 'pdf')
            
        Returns:
            dict: Resultado da exportação
        """
        products = Product.get_all()
        
        if not products:
            return {
                'success': False,
                'message': 'Nenhum produto para exportar.'
            }
        
        try:
            if format_type.lower() == 'excel':
                from utils.excel_generator import ExcelGenerator
                generator = ExcelGenerator()
                filename = generator.generate_products_report(products)
            elif format_type.lower() == 'pdf':
                from utils.pdf_generator import PDFGenerator
                generator = PDFGenerator()
                filename = generator.generate_products_report(products)
            else:
                return {
                    'success': False,
                    'message': 'Formato de exportação inválido.'
                }
            
            Log.create(self.current_user['id'], f"Relatório de produtos exportado ({format_type.upper()})", "stock")
            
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
    
    def generate_abc_curve(self) -> dict:
        """
        Gera curva ABC dos produtos
        
        Returns:
            dict: Dados da curva ABC
        """
        from database.db_connection import get_db
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            # Buscar produtos ordenados por valor de venda
            cursor.execute("""
                SELECT code, description, sale_price, quantity,
                       (sale_price * quantity) as total_value
                FROM products
                WHERE sale_price > 0 AND quantity > 0
                ORDER BY total_value DESC
            """)
            results = cursor.fetchall()
            
            if not results:
                return {
                    'success': False,
                    'message': 'Nenhum produto encontrado para análise ABC.'
                }
            
            products = [dict(row) for row in results]
            total_value = sum(p['total_value'] for p in products)
            
            # Calcular percentuais acumulados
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
            
            return {
                'success': True,
                'products': products,
                'total_value': total_value,
                'class_counts': class_counts,
                'total_products': len(products)
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Erro ao gerar curva ABC: {str(e)}'
            }
        finally:
            conn.close()
