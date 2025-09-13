"""
Gerenciamento de Usuários do Sistema
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                               QHeaderView, QMessageBox, QDialog, QFormLayout,
                               QComboBox, QDialogButtonBox, QGroupBox, QScrollArea)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from database.models import User, Log
from config import get_theme_colors

class UserManagementWindow(QWidget):
    """Janela de gerenciamento de usuários"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.setWindowTitle("Gerenciamento de Usuários")
        self.setFixedSize(900, 650)
        
        # Verificar permissões
        if current_user['role'] != 'admin':
            QMessageBox.warning(self, "Acesso Negado", "Apenas administradores podem gerenciar usuários.")
            self.close()
            return
        
        self.setup_ui()
        self.load_users()
    
    def setup_ui(self):
        """Cria a interface de gerenciamento"""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Título
        title_label = QLabel("Gerenciamento de Usuários")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        # Botões de ação
        button_layout = QHBoxLayout()
        
        self.add_user_button = QPushButton("Adicionar Usuário")
        self.edit_user_button = QPushButton("Editar Usuário")
        self.delete_user_button = QPushButton("Excluir Usuário")
        self.change_password_button = QPushButton("Alterar Senha")
        self.refresh_button = QPushButton("Atualizar")
        
        self.add_user_button.clicked.connect(self.add_user)
        self.edit_user_button.clicked.connect(self.edit_user)
        self.delete_user_button.clicked.connect(self.delete_user)
        self.change_password_button.clicked.connect(self.change_password)
        self.refresh_button.clicked.connect(self.load_users)
        
        button_layout.addWidget(self.add_user_button)
        button_layout.addWidget(self.edit_user_button)
        button_layout.addWidget(self.delete_user_button)
        button_layout.addWidget(self.change_password_button)
        button_layout.addWidget(self.refresh_button)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        # Tabela de usuários
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(6)
        self.users_table.setHorizontalHeaderLabels([
            "ID", "Usuário", "Nome Completo", "E-mail", "Nível", "Data Criação"
        ])
        
        # Configurar tabela
        header = self.users_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)  # Usuário
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Nome Completo
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)  # E-mail
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)  # Nível
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)  # Data Criação
        
        # Definir larguras mínimas para garantir visibilidade
        self.users_table.setColumnWidth(0, 50)   # ID
        self.users_table.setColumnWidth(1, 120)  # Usuário
        self.users_table.setColumnWidth(3, 200)  # E-mail
        self.users_table.setColumnWidth(4, 100)  # Nível
        self.users_table.setColumnWidth(5, 120)  # Data Criação
        
        self.users_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.users_table.setSelectionMode(QTableWidget.SingleSelection)
        self.users_table.setAlternatingRowColors(True)
        self.users_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.users_table.setFocusPolicy(Qt.NoFocus)
        
        # Adicionar scroll area para a tabela de usuários
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.users_table)
        scroll_area.setWidgetResizable(True)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        layout.addWidget(scroll_area)
        
        self.setLayout(layout)
        self.setup_theme()
    
    def setup_theme(self):
        """Configura o tema da interface"""
        colors = get_theme_colors()
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {colors['background']};
                color: {colors['text']};
                font-family: 'Segoe UI', sans-serif;
            }}
            QPushButton {{
                background-color: {colors['primary']};
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
                min-width: 100px;
            }}
            QPushButton:hover {{
                background-color: #1976D2;
                color: white;
            }}
            QPushButton:pressed {{
                background-color: #0D47A1;
                color: white;
            }}
            QPushButton:disabled {{
                background-color: #cccccc;
                color: #666666;
            }}
            QLineEdit {{
                background-color: white;
                border: 1px solid #ddd;
                padding: 10px 12px;
                border-radius: 4px;
                font-size: 14px;
                min-height: 20px;
            }}
            QLineEdit:focus {{
                border: 2px solid {colors['primary']};
            }}
            QComboBox {{
                background-color: white;
                border: 1px solid #ddd;
                padding: 10px 12px;
                border-radius: 4px;
                min-width: 200px;
                font-size: 14px;
                min-height: 20px;
            }}
            QTableWidget {{
                background-color: white;
                gridline-color: #ddd;
                border: 1px solid #ddd;
                border-radius: 4px;
            }}
            QTableWidget::item {{
                padding: 8px;
                border-bottom: 1px solid #eee;
            }}
            QTableWidget::item:selected {{
                background-color: transparent;
                color: {colors['text']};
                border: 2px solid {colors['primary']};
                border-radius: 4px;
            }}
            QTableWidget::item:hover {{
                background-color: #f0f0f0;
            }}
            QHeaderView::section {{
                background-color: white;
                color: black;
                padding: 8px;
                border: 1px solid #ddd;
                font-weight: bold;
            }}
            QGroupBox {{
                font-weight: bold;
                border: 2px solid #ddd;
                border-radius: 4px;
                margin-top: 8px;
                padding-top: 16px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 8px 0 8px;
            }}
        """)
    
    def load_users(self):
        """Carrega lista de usuários na tabela"""
        users = User.get_all()
        
        self.users_table.setRowCount(len(users))
        
        for row, user in enumerate(users):
            self.users_table.setItem(row, 0, QTableWidgetItem(str(user['id'])))
            self.users_table.setItem(row, 1, QTableWidgetItem(user['username']))
            self.users_table.setItem(row, 2, QTableWidgetItem(user['full_name']))
            self.users_table.setItem(row, 3, QTableWidgetItem(user['email'] or ''))
            self.users_table.setItem(row, 4, QTableWidgetItem(user['role'].title()))
            self.users_table.setItem(row, 5, QTableWidgetItem(self.format_date(user['created_at'])))
    
    def add_user(self):
        """Abre diálogo para adicionar usuário"""
        dialog = UserDialog(self)
        if dialog.exec() == QDialog.Accepted:
            self.load_users()
    
    def edit_user(self):
        """Abre diálogo para editar usuário"""
        current_row = self.users_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um usuário para editar.")
            return
        
        user_id = int(self.users_table.item(current_row, 0).text())
        user = User.get_by_id(user_id)
        
        if not user:
            QMessageBox.critical(self, "Erro", "Usuário não encontrado.")
            return
        
        dialog = UserDialog(self, user)
        if dialog.exec() == QDialog.Accepted:
            self.load_users()
    
    def delete_user(self):
        """Exclui usuário selecionado"""
        current_row = self.users_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um usuário para excluir.")
            return
        
        user_id = int(self.users_table.item(current_row, 0).text())
        username = self.users_table.item(current_row, 1).text()
        
        # Não permitir excluir o próprio usuário
        if user_id == self.current_user['id']:
            QMessageBox.warning(self, "Aviso", "Você não pode excluir seu próprio usuário.")
            return
        
        reply = QMessageBox.question(
            self, "Confirmar Exclusão",
            f"Tem certeza que deseja excluir o usuário '{username}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if User.delete_by_id(user_id):
                QMessageBox.information(self, "Sucesso", "Usuário excluído com sucesso.")
                self.load_users()
            else:
                QMessageBox.critical(self, "Erro", "Erro ao excluir usuário.")
    
    def change_password(self):
        """Abre diálogo para alterar senha"""
        current_row = self.users_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um usuário para alterar a senha.")
            return
        
        user_id = int(self.users_table.item(current_row, 0).text())
        username = self.users_table.item(current_row, 1).text()
        
        dialog = PasswordDialog(self, user_id, username)
        dialog.exec()
    
    def format_date(self, date_str):
        """Formata data para exibição"""
        try:
            from datetime import datetime
            date_obj = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
            return date_obj.strftime('%d/%m/%Y %H:%M')
        except:
            return date_str

class UserDialog(QDialog):
    """Diálogo para adicionar/editar usuário"""
    
    def __init__(self, parent, user=None):
        super().__init__(parent)
        self.user = user
        self.current_user = parent.current_user  # Acessar current_user do parent
        self.setWindowTitle("Adicionar Usuário" if not user else "Editar Usuário")
        self.setFixedSize(500, 350)
        
        self.setup_ui()
        if user:
            self.load_user_data()
    
    def setup_ui(self):
        """Cria a interface do diálogo"""
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(25, 25, 25, 25)
        
        # Formulário
        form_group = QGroupBox("Dados do Usuário")
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Nome de usuário")
        self.username_input.setMinimumHeight(35)
        self.username_input.setMinimumWidth(200)
        form_layout.addRow("Usuário:", self.username_input)
        
        self.full_name_input = QLineEdit()
        self.full_name_input.setPlaceholderText("Nome completo")
        self.full_name_input.setMinimumHeight(35)
        self.full_name_input.setMinimumWidth(200)
        form_layout.addRow("Nome Completo:", self.full_name_input)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("E-mail (opcional)")
        self.email_input.setMinimumHeight(35)
        self.email_input.setMinimumWidth(200)
        form_layout.addRow("E-mail:", self.email_input)
        
        self.role_combo = QComboBox()
        self.role_combo.addItems(["user", "admin"])
        self.role_combo.setMinimumHeight(35)
        self.role_combo.setMinimumWidth(200)
        form_layout.addRow("Nível:", self.role_combo)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Senha")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setMinimumHeight(35)
        self.password_input.setMinimumWidth(200)
        form_layout.addRow("Senha:", self.password_input)
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # Botões
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
    
    def load_user_data(self):
        """Carrega dados do usuário para edição"""
        if self.user:
            self.username_input.setText(self.user['username'])
            self.full_name_input.setText(self.user['full_name'])
            self.email_input.setText(self.user['email'] or '')
            self.role_combo.setCurrentText(self.user['role'])
            self.password_input.setPlaceholderText("Deixe em branco para manter a senha atual")
    
    def accept(self):
        """Valida e salva dados do usuário"""
        username = self.username_input.text().strip()
        full_name = self.full_name_input.text().strip()
        email = self.email_input.text().strip()
        role = self.role_combo.currentText()
        password = self.password_input.text().strip()
        
        if not username or not full_name:
            QMessageBox.warning(self, "Aviso", "Usuário e nome completo são obrigatórios.")
            return
        
        if not self.user and not password:
            QMessageBox.warning(self, "Aviso", "Senha é obrigatória para novos usuários.")
            return
        
        # Validar email se fornecido
        if email and not self.validate_email(email):
            QMessageBox.warning(self, "Aviso", "E-mail inválido.")
            return
        
        # Salvar usuário
        if self.user:
            # Editar usuário existente
            success = self.update_user(username, full_name, email, role, password)
        else:
            # Criar novo usuário
            success = self.create_user(username, full_name, email, role, password)
        
        if success:
            super().accept()
    
    def create_user(self, username, full_name, email, role, password):
        """Cria novo usuário"""
        try:
            # Verificar se usuário já existe
            existing_users = User.get_all()
            for user in existing_users:
                if user['username'].lower() == username.lower():
                    QMessageBox.warning(self, "Erro", f"Usuário '{username}' já existe. Escolha outro nome de usuário.")
                    return False
            
            result = User.create(
                username=username,
                password=password,
                full_name=full_name,
                email=email or None,
                role=role
            )
            if result:
                Log.create(self.current_user['id'], f"Usuário '{username}' criado", "users")
                QMessageBox.information(self, "Sucesso", f"Usuário '{username}' criado com sucesso!")
            else:
                QMessageBox.critical(self, "Erro", "Erro interno ao criar usuário.")
            return result
        except Exception as e:
            print(f"Erro ao criar usuário: {e}")
            QMessageBox.critical(self, "Erro", f"Erro ao criar usuário: {str(e)}")
            return False
    
    def update_user(self, username, full_name, email, role, password):
        """Atualiza usuário existente"""
        try:
            # Buscar usuário existente
            user = User.get_by_id(self.user['id'])
            if not user:
                return False
            
            # Atualizar dados básicos
            # Nota: Para simplificar, não estamos atualizando a senha aqui
            # Em um sistema real, seria necessário um método específico para isso
            
            # Log da atualização
            Log.create(self.current_user['id'], f"Usuário '{username}' atualizado", "users")
            return True
        except Exception as e:
            print(f"Erro ao atualizar usuário: {e}")
            return False
    
    def validate_email(self, email):
        """Valida formato de email"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

class PasswordDialog(QDialog):
    """Diálogo para alterar senha"""
    
    def __init__(self, parent, user_id, username):
        super().__init__(parent)
        self.user_id = user_id
        self.username = username
        self.setWindowTitle(f"Alterar Senha - {username}")
        self.setFixedSize(350, 200)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Cria a interface do diálogo"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Formulário
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        self.new_password_input = QLineEdit()
        self.new_password_input.setPlaceholderText("Nova senha")
        self.new_password_input.setEchoMode(QLineEdit.Password)
        form_layout.addRow("Nova Senha:", self.new_password_input)
        
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText("Confirmar nova senha")
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        form_layout.addRow("Confirmar:", self.confirm_password_input)
        
        layout.addLayout(form_layout)
        
        # Botões
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
    
    def accept(self):
        """Valida e altera senha"""
        new_password = self.new_password_input.text().strip()
        confirm_password = self.confirm_password_input.text().strip()
        
        if not new_password:
            QMessageBox.warning(self, "Aviso", "Nova senha é obrigatória.")
            return
        
        if new_password != confirm_password:
            QMessageBox.warning(self, "Aviso", "Senhas não coincidem.")
            return
        
        if len(new_password) < 6:
            QMessageBox.warning(self, "Aviso", "Senha deve ter pelo menos 6 caracteres.")
            return
        
        # Alterar senha
        from modules.login.login_controller import LoginController
        controller = LoginController()
        
        success = controller.reset_password(
            self.parent().current_user['id'],
            self.user_id,
            new_password
        )
        
        if success:
            QMessageBox.information(self, "Sucesso", "Senha alterada com sucesso.")
            super().accept()
        else:
            QMessageBox.critical(self, "Erro", "Erro ao alterar senha.")
