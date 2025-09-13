"""
Interface de Login do Mini ERP - Layout Simples
"""
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QMessageBox,
                               QCheckBox, QWidget, QSpacerItem, QSizePolicy)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

class LoginWindow(QDialog):
    """Janela de login do sistema"""
    
    login_successful = Signal(dict)  # Emite dados do usuário quando login é bem-sucedido
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mini ERP - Login")
        self.setFixedSize(500, 700)
        self.setWindowFlags(Qt.Window | Qt.WindowCloseButtonHint)
        self.setModal(True)
        
        # Centralizar janela
        self.center_window()
        
        # Criar interface
        self.setup_ui()
        
        # Conectar sinais
        self.setup_connections()
        
        # Criar usuário admin se não existir
        self.create_default_admin()
    
    def center_window(self):
        """Centraliza a janela na tela"""
        from PySide6.QtWidgets import QApplication
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)
    
    def setup_ui(self):
        """Cria a interface do login"""
        # Layout principal
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(50, 50, 50, 50)
        
        # Título
        title_label = QLabel("Mini ERP")
        title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(32)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #2c3e50; margin-bottom: 20px;")
        main_layout.addWidget(title_label)
        
        # Subtítulo
        subtitle_label = QLabel("Sistema de Gestão Empresarial")
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_font = QFont()
        subtitle_font.setPointSize(16)
        subtitle_label.setFont(subtitle_font)
        subtitle_label.setStyleSheet("color: #7f8c8d; margin-bottom: 40px;")
        main_layout.addWidget(subtitle_label)
        
        # Espaçador
        spacer1 = QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding)
        main_layout.addItem(spacer1)
        
        # Campo de usuário
        user_container = QWidget()
        user_layout = QVBoxLayout()
        user_layout.setContentsMargins(0, 0, 0, 0)
        user_layout.setSpacing(10)
        
        user_label = QLabel("Usuário:")
        user_label.setStyleSheet("color: #34495e; font-weight: bold; font-size: 16px;")
        user_layout.addWidget(user_label)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Digite seu usuário")
        self.username_input.setMinimumHeight(45)
        self.username_input.setStyleSheet("""
            QLineEdit {
                padding: 15px 20px;
                border: 3px solid #bdc3c7;
                border-radius: 10px;
                font-size: 18px;
                background-color: white;
                color: #2c3e50;
            }
            QLineEdit:focus {
                border-color: #3498db;
                background-color: #f8f9fa;
            }
        """)
        user_layout.addWidget(self.username_input)
        
        user_container.setLayout(user_layout)
        main_layout.addWidget(user_container)
        
        # Espaçador entre campos
        spacer2 = QSpacerItem(20, 30, QSizePolicy.Minimum, QSizePolicy.Fixed)
        main_layout.addItem(spacer2)
        
        # Campo de senha
        password_container = QWidget()
        password_layout = QVBoxLayout()
        password_layout.setContentsMargins(0, 0, 0, 0)
        password_layout.setSpacing(10)
        
        password_label = QLabel("Senha:")
        password_label.setStyleSheet("color: #34495e; font-weight: bold; font-size: 16px;")
        password_layout.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Digite sua senha")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setMinimumHeight(45)
        self.password_input.setStyleSheet("""
            QLineEdit {
                padding: 15px 20px;
                border: 3px solid #bdc3c7;
                border-radius: 10px;
                font-size: 18px;
                background-color: white;
                color: #2c3e50;
            }
            QLineEdit:focus {
                border-color: #3498db;
                background-color: #f8f9fa;
            }
        """)
        password_layout.addWidget(self.password_input)
        
        password_container.setLayout(password_layout)
        main_layout.addWidget(password_container)
        
        # Espaçador
        spacer3 = QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Fixed)
        main_layout.addItem(spacer3)
        
        # Checkbox para mostrar senha
        self.show_password_checkbox = QCheckBox("Mostrar senha")
        self.show_password_checkbox.setStyleSheet("""
            QCheckBox {
                color: #7f8c8d;
                font-size: 14px;
                spacing: 10px;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
            }
            QCheckBox::indicator:unchecked {
                border: 3px solid #bdc3c7;
                border-radius: 5px;
                background-color: white;
            }
            QCheckBox::indicator:checked {
                border: 3px solid #3498db;
                border-radius: 5px;
                background-color: #3498db;
            }
        """)
        main_layout.addWidget(self.show_password_checkbox)
        
        # Espaçador
        spacer4 = QSpacerItem(20, 30, QSizePolicy.Minimum, QSizePolicy.Fixed)
        main_layout.addItem(spacer4)
        
        # Botão de login
        self.login_button = QPushButton("Entrar")
        self.login_button.setMinimumHeight(50)
        self.login_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
        """)
        main_layout.addWidget(self.login_button)
        
        # Espaçador
        spacer5 = QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding)
        main_layout.addItem(spacer5)
        
        # Informações de login padrão
        info_label = QLabel("Usuário padrão: admin | Senha: 123")
        info_label.setAlignment(Qt.AlignCenter)
        info_font = QFont()
        info_font.setPointSize(12)
        info_font.setItalic(True)
        info_label.setFont(info_font)
        info_label.setStyleSheet("color: #95a5a6; padding: 15px; background-color: #ecf0f1; border-radius: 8px;")
        main_layout.addWidget(info_label)
        
        # Aplicar layout
        self.setLayout(main_layout)
        
        # Focar no campo de usuário
        self.username_input.setFocus()
    
    def setup_connections(self):
        """Conecta sinais e slots"""
        self.login_button.clicked.connect(self.handle_login)
        self.password_input.returnPressed.connect(self.handle_login)
        self.username_input.returnPressed.connect(self.focus_password)
        self.show_password_checkbox.toggled.connect(self.toggle_password_visibility)
    
    def focus_password(self):
        """Foca no campo de senha"""
        self.password_input.setFocus()
    
    def toggle_password_visibility(self, checked):
        """Alterna visibilidade da senha"""
        if checked:
            self.password_input.setEchoMode(QLineEdit.Normal)
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
    
    def create_default_admin(self):
        """Cria usuário admin padrão se não existir"""
        try:
            from modules.login.login_controller import LoginController
            controller = LoginController()
            controller.create_default_admin()
        except Exception as e:
            print(f"Erro ao criar admin: {e}")
    
    def handle_login(self):
        """Processa tentativa de login"""
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "Aviso", "Por favor, preencha todos os campos.")
            return
        
        try:
            from modules.login.login_controller import LoginController
            controller = LoginController()
            
            # Tentar fazer login
            user = controller.login(username, password)
            
            if user:
                # Login bem-sucedido
                self.login_successful.emit(user)
                self.accept()
            else:
                # Login falhou
                QMessageBox.warning(self, "Erro", "Usuário ou senha incorretos.")
                
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao fazer login: {str(e)}")
    
    def keyPressEvent(self, event):
        """Manipula eventos de teclado"""
        if event.key() == Qt.Key_Escape:
            self.close()
        super().keyPressEvent(event)