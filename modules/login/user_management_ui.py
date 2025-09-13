"""
Interface de Gerenciamento de Usuários
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QTableWidget, QTableWidgetItem,
                               QHeaderView, QMessageBox, QDialog, QFormLayout,
                               QLineEdit, QComboBox, QDialogButtonBox)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from config import get_theme_colors

class UserManagementWindow(QWidget):
    """Janela de gerenciamento de usuários"""
    
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.setWindowTitle("Gerenciamento de Usuários")
        self.setFixedSize(800, 600)
        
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
        
        button_layout.addWidget(self.add_user_button)
        button_layout.addWidget(self.edit_user_button)
        button_layout.addWidget(self.delete_user_button)
        button_layout.addWidget(self.change_password_button)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        # Tabela de usuários
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(4)
        self.users_table.setHorizontalHeaderLabels(["ID", "Nome", "Usuário", "Função"])
        
        # Configurar tabela
        header = self.users_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        
        layout.addWidget(self.users_table)
        
        self.setLayout(layout)
        
        # Conectar sinais
        self.add_user_button.clicked.connect(self.add_user)
        self.edit_user_button.clicked.connect(self.edit_user)
        self.delete_user_button.clicked.connect(self.delete_user)
        self.change_password_button.clicked.connect(self.change_password)
    
    def load_users(self):
        """Carrega lista de usuários"""
        # Implementar carregamento de usuários do banco
        pass
    
    def add_user(self):
        """Adiciona novo usuário"""
        dialog = UserDialog(self)
        if dialog.exec() == QDialog.Accepted:
            # Implementar adição de usuário
            pass
    
    def edit_user(self):
        """Edita usuário selecionado"""
        # Implementar edição de usuário
        pass
    
    def delete_user(self):
        """Exclui usuário selecionado"""
        # Implementar exclusão de usuário
        pass
    
    def change_password(self):
        """Altera senha do usuário selecionado"""
        # Implementar alteração de senha
        pass

class UserDialog(QDialog):
    """Dialog para adicionar/editar usuário"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Usuário")
        self.setFixedSize(400, 300)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Cria a interface do dialog"""
        layout = QVBoxLayout()
        
        # Formulário
        form_layout = QFormLayout()
        
        self.name_edit = QLineEdit()
        self.username_edit = QLineEdit()
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.role_combo = QComboBox()
        self.role_combo.addItems(["admin", "user"])
        
        form_layout.addRow("Nome Completo:", self.name_edit)
        form_layout.addRow("Usuário:", self.username_edit)
        form_layout.addRow("Senha:", self.password_edit)
        form_layout.addRow("Função:", self.role_combo)
        
        layout.addLayout(form_layout)
        
        # Botões
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        
        layout.addWidget(buttons)
        
        self.setLayout(layout)
