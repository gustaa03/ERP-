"""
Interface Otimizada do Módulo de Clientes
Usa classe base para eliminar duplicação de código
"""
from PySide6.QtWidgets import (QLineEdit, QComboBox, QTableWidgetItem, 
                               QMessageBox, QDialog, QFormLayout, QDialogButtonBox)
from PySide6.QtCore import Qt
from utils.base_ui import BaseModuleWindow, BaseDialog
from database.models import Client, Log
from utils.helpers import validate_cpf, validate_cnpj, validate_email, validate_phone
from utils.helpers import format_cpf, format_cnpj, format_phone
from utils.performance import get_paginated_clients, invalidate_cache_pattern
from config.constants import UI_DIMENSIONS, REPORT_CONFIG

class ClientsWindowOptimized(BaseModuleWindow):
    """Janela otimizada do módulo de clientes"""
    
    def __init__(self, current_user):
        super().__init__(current_user, "Gestão de Clientes", "Clientes")
        self.setup_lazy_loading()
    
    def setup_lazy_loading(self):
        """Configura carregamento lazy para clientes"""
        from utils.performance import LazyLoader
        
        def load_clients_batch(offset, limit):
            result = get_paginated_clients(page=offset//limit, page_size=limit)
            return result['data']
        
        self.lazy_loader = LazyLoader(load_clients_batch)
    
    def get_main_tab_title(self):
        return "Clientes"
    
    def get_search_placeholder(self):
        return "Nome ou CPF/CNPJ"
    
    def get_filter_options(self):
        return ["Todos", "Por Cidade", "Por Estado"]
    
    def setup_table_columns(self, table):
        """Configura colunas da tabela de clientes"""
        headers = ["ID", "Nome", "CPF/CNPJ", "E-mail", "Telefone", "Cidade", "Estado"]
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        
        # Configurar larguras das colunas
        table.setColumnWidth(0, UI_DIMENSIONS.TABLE_COLUMN_ID_WIDTH)
        table.setColumnWidth(1, UI_DIMENSIONS.TABLE_COLUMN_NAME_WIDTH)
        table.setColumnWidth(2, UI_DIMENSIONS.TABLE_COLUMN_CODE_WIDTH)
        table.setColumnWidth(3, UI_DIMENSIONS.TABLE_COLUMN_EMAIL_WIDTH)
        table.setColumnWidth(4, UI_DIMENSIONS.TABLE_COLUMN_PHONE_WIDTH)
        table.setColumnWidth(5, UI_DIMENSIONS.TABLE_COLUMN_NAME_WIDTH)
        table.setColumnWidth(6, UI_DIMENSIONS.TABLE_COLUMN_CODE_WIDTH)
    
    def load_data(self):
        """Carrega dados de clientes com paginação"""
        try:
            # Usar carregamento paginado
            result = get_paginated_clients(page=0, page_size=50)
            self.data = result['data']
            self.filtered_data = self.data.copy()
            self.display_data()
        except Exception as e:
            print(f"Erro ao carregar clientes: {e}")
            self.data = []
            self.filtered_data = []
    
    def populate_table_row(self, row, client):
        """Popula linha da tabela com dados do cliente"""
        self.data_table.setItem(row, 0, QTableWidgetItem(str(client['id'])))
        self.data_table.setItem(row, 1, QTableWidgetItem(client['full_name']))
        self.data_table.setItem(row, 2, QTableWidgetItem(client['document']))
        self.data_table.setItem(row, 3, QTableWidgetItem(client.get('email', '') or ''))
        self.data_table.setItem(row, 4, QTableWidgetItem(client.get('phone', '') or ''))
        self.data_table.setItem(row, 5, QTableWidgetItem(client.get('city', '') or ''))
        self.data_table.setItem(row, 6, QTableWidgetItem(client.get('state', '') or ''))
    
    def matches_search(self, client, search_term):
        """Verifica se cliente corresponde ao termo de busca"""
        searchable_fields = ['full_name', 'document', 'email', 'phone', 'city', 'state']
        return any(str(client.get(field, '')).lower().find(search_term) != -1 
                  for field in searchable_fields)
    
    def matches_filter(self, client, filter_text):
        """Verifica se cliente corresponde ao filtro"""
        if filter_text == "Por Cidade":
            return client.get('city') and client['city'].strip()
        elif filter_text == "Por Estado":
            return client.get('state') and client['state'].strip()
        return True
    
    def format_item_details(self, client):
        """Formata detalhes do cliente"""
        details = f"DADOS DO CLIENTE\n"
        details += "=" * 30 + "\n\n"
        details += f"ID: {client['id']}\n"
        details += f"Nome: {client['full_name']}\n"
        details += f"CPF/CNPJ: {client['document']}\n"
        details += f"E-mail: {client.get('email', 'N/A')}\n"
        details += f"Telefone: {client.get('phone', 'N/A')}\n"
        details += f"Endereço: {client.get('address', 'N/A')}\n"
        details += f"Cidade: {client.get('city', 'N/A')}\n"
        details += f"Estado: {client.get('state', 'N/A')}\n"
        details += f"Data Cadastro: {client.get('created_at', 'N/A')}\n"
        return details
    
    def add_item(self):
        """Adiciona novo cliente"""
        dialog = ClientDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_data()  # Recarregar dados
            invalidate_cache_pattern("clients")  # Invalidar cache
            Log.create(self.current_user['id'], "Cliente adicionado", "clientes")
    
    def edit_item(self):
        """Edita cliente selecionado"""
        current_row = self.data_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um cliente para editar.")
            return
        
        client = self.filtered_data[current_row]
        dialog = ClientDialog(self, client)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_data()
            invalidate_cache_pattern("clients")
            Log.create(self.current_user['id'], "Cliente editado", "clientes")
    
    def delete_item(self):
        """Exclui cliente selecionado"""
        current_row = self.data_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um cliente para excluir.")
            return
        
        client = self.filtered_data[current_row]
        
        reply = QMessageBox.question(
            self, "Confirmar Exclusão",
            f"Tem certeza que deseja excluir o cliente {client['full_name']}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if Client.delete_by_id(client['id']):
                QMessageBox.information(self, "Sucesso", "Cliente excluído com sucesso!")
                self.load_data()
                invalidate_cache_pattern("clients")
                Log.create(self.current_user['id'], "Cliente excluído", "clientes")
            else:
                QMessageBox.critical(self, "Erro", "Erro ao excluir cliente.")
    
    def export_excel(self):
        """Exporta clientes para Excel"""
        try:
            from modules.clients.clients_export import export_to_excel
            export_to_excel(self.filtered_data, "clientes")
            QMessageBox.information(self, "Sucesso", "Dados exportados para Excel com sucesso!")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao exportar para Excel: {str(e)}")
    
    def export_pdf(self):
        """Exporta clientes para PDF"""
        try:
            from modules.clients.clients_export import export_to_pdf
            export_to_pdf(self.filtered_data, "clientes")
            QMessageBox.information(self, "Sucesso", "Dados exportados para PDF com sucesso!")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao exportar para PDF: {str(e)}")
    
    def create_summary_report(self):
        """Cria relatório resumido de clientes"""
        total = len(self.filtered_data)
        
        # Agrupar por cidade
        cities = {}
        states = {}
        
        for client in self.filtered_data:
            city = client.get('city', 'Não informado')
            state = client.get('state', 'Não informado')
            
            cities[city] = cities.get(city, 0) + 1
            states[state] = states.get(state, 0) + 1
        
        report = f"RESUMO - CLIENTES\n"
        report += "=" * REPORT_CONFIG.REPORT_LINE_LENGTH + "\n\n"
        report += f"Total de clientes: {total}\n\n"
        
        report += "Por Cidade:\n"
        for city, count in sorted(cities.items()):
            report += f"  {city}: {count}\n"
        
        report += "\nPor Estado:\n"
        for state, count in sorted(states.items()):
            report += f"  {state}: {count}\n"
        
        return report
    
    def get_report_period(self):
        """Retorna período do relatório"""
        from datetime import datetime
        return f"Atualizado em {datetime.now().strftime('%d/%m/%Y %H:%M')}"


class ClientDialog(BaseDialog):
    """Diálogo para adicionar/editar cliente"""
    
    def __init__(self, parent, client=None):
        self.client = client
        super().__init__(parent, 
                        "Adicionar Cliente" if not client else "Editar Cliente",
                        UI_DIMENSIONS.DIALOG_LARGE_WIDTH, 
                        UI_DIMENSIONS.DIALOG_LARGE_HEIGHT)
        
        self.setup_form()
        if client:
            self.load_client_data()
    
    def setup_form(self):
        """Configura formulário do cliente"""
        # Nome
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Nome completo")
        self.add_form_field("Nome Completo:", self.name_input)
        
        # CPF/CNPJ
        self.document_input = QLineEdit()
        self.document_input.setPlaceholderText("CPF ou CNPJ")
        self.add_form_field("CPF/CNPJ:", self.document_input)
        
        # E-mail
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("E-mail (opcional)")
        self.add_form_field("E-mail:", self.email_input)
        
        # Telefone
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Telefone (opcional)")
        self.add_form_field("Telefone:", self.phone_input)
        
        # Endereço
        self.address_input = QLineEdit()
        self.address_input.setPlaceholderText("Endereço (opcional)")
        self.add_form_field("Endereço:", self.address_input)
        
        # Cidade
        self.city_input = QLineEdit()
        self.city_input.setPlaceholderText("Cidade (opcional)")
        self.add_form_field("Cidade:", self.city_input)
        
        # Estado
        self.state_input = QLineEdit()
        self.state_input.setPlaceholderText("Estado (opcional)")
        self.add_form_field("Estado:", self.state_input)
    
    def load_client_data(self):
        """Carrega dados do cliente para edição"""
        if not self.client:
            return
        
        self.name_input.setText(self.client.get('full_name', ''))
        self.document_input.setText(self.client.get('document', ''))
        self.email_input.setText(self.client.get('email', ''))
        self.phone_input.setText(self.client.get('phone', ''))
        self.address_input.setText(self.client.get('address', ''))
        self.city_input.setText(self.client.get('city', ''))
        self.state_input.setText(self.client.get('state', ''))
    
    def get_form_data(self):
        """Retorna dados do formulário"""
        return {
            'name': self.name_input.text().strip(),
            'document': self.document_input.text().strip(),
            'email': self.email_input.text().strip(),
            'phone': self.phone_input.text().strip(),
            'address': self.address_input.text().strip(),
            'city': self.city_input.text().strip(),
            'state': self.state_input.text().strip()
        }
    
    def validate_form(self):
        """Valida formulário"""
        data = self.get_form_data()
        
        # Validar nome
        if not data['name']:
            QMessageBox.warning(self, "Validação", "Nome é obrigatório.")
            return False
        
        # Validar documento
        if not data['document']:
            QMessageBox.warning(self, "Validação", "CPF/CNPJ é obrigatório.")
            return False
        
        # Validar formato do documento
        document = data['document'].replace('.', '').replace('-', '').replace('/', '')
        if len(document) == 11:
            if not validate_cpf(data['document']):
                QMessageBox.warning(self, "Validação", "CPF inválido.")
                return False
        elif len(document) == 14:
            if not validate_cnpj(data['document']):
                QMessageBox.warning(self, "Validação", "CNPJ inválido.")
                return False
        else:
            QMessageBox.warning(self, "Validação", "CPF deve ter 11 dígitos ou CNPJ deve ter 14 dígitos.")
            return False
        
        # Validar e-mail se fornecido
        if data['email'] and not validate_email(data['email']):
            QMessageBox.warning(self, "Validação", "E-mail inválido.")
            return False
        
        # Validar telefone se fornecido
        if data['phone'] and not validate_phone(data['phone']):
            QMessageBox.warning(self, "Validação", "Telefone inválido.")
            return False
        
        return True
    
    def accept(self):
        """Confirma diálogo"""
        if not self.validate_form():
            return
        
        data = self.get_form_data()
        
        try:
            if self.client:
                # Editar cliente existente
                success = Client.update(
                    self.client['id'],
                    name=data['name'],
                    cpf_cnpj=data['document'],
                    email=data['email'] or None,
                    phone=data['phone'] or None,
                    address=data['address'] or None,
                    city=data['city'] or None,
                    state=data['state'] or None
                )
            else:
                # Criar novo cliente
                success = Client.create(
                    name=data['name'],
                    cpf_cnpj=data['document'],
                    email=data['email'] or None,
                    phone=data['phone'] or None,
                    address=data['address'] or None,
                    city=data['city'] or None,
                    state=data['state'] or None
                )
            
            if success:
                super().accept()
            else:
                QMessageBox.critical(self, "Erro", "Erro ao salvar cliente.")
        
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao salvar cliente: {str(e)}")
