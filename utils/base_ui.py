"""
Classe base para interfaces do Mini ERP
Elimina duplicação de código entre módulos
"""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                               QHeaderView, QMessageBox, QDialog, QFormLayout,
                               QDialogButtonBox, QGroupBox, QTextEdit, QComboBox,
                               QSplitter, QFrame, QTabWidget, QScrollArea)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
# Importar constantes
import sys
import os

# Adicionar o diretório raiz do projeto ao Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

try:
    from config.constants import UI_DIMENSIONS, THEME_CONFIG, LAYOUT_CONFIG, REPORT_CONFIG
except ImportError as e:
    print(f"Erro ao importar constantes: {e}")
    # Valores padrão como fallback
    class UI_DIMENSIONS:
        WINDOW_MIN_WIDTH = 1000
        WINDOW_MIN_HEIGHT = 600
        WINDOW_DEFAULT_WIDTH = 1200
        WINDOW_DEFAULT_HEIGHT = 800
        DIALOG_MEDIUM_WIDTH = 500
        DIALOG_MEDIUM_HEIGHT = 400
        DETAILS_MAX_HEIGHT = 200
        SPLITTER_MAIN_SIZES = [800, 300]
    
    class THEME_CONFIG:
        COMMON_STYLES = {}
    
    class LAYOUT_CONFIG:
        DEFAULT_SPACING = 10
        DIALOG_MARGINS = 20
    
    class REPORT_CONFIG:
        REPORT_LINE_LENGTH = 50
        REPORT_SECTION_LENGTH = 30

from config import get_theme_colors

class BaseModuleWindow(QWidget):
    """Classe base para janelas de módulos"""
    
    # Sinais comuns
    open_dashboard = Signal()
    
    def __init__(self, current_user, window_title, module_name):
        super().__init__()
        self.current_user = current_user
        self.module_name = module_name
        self.setWindowTitle(window_title)
        
        self.setMinimumSize(UI_DIMENSIONS.WINDOW_MIN_WIDTH, UI_DIMENSIONS.WINDOW_MIN_HEIGHT)
        self.resize(UI_DIMENSIONS.WINDOW_DEFAULT_WIDTH, UI_DIMENSIONS.WINDOW_DEFAULT_HEIGHT)
        
        # Dados do módulo
        self.data = []
        self.filtered_data = []
        
        self.setup_ui()
        self.setup_theme()
        self.load_data()
    
    def setup_ui(self):
        """Cria a interface base - deve ser sobrescrito pelas classes filhas"""
        layout = QVBoxLayout()
        
        layout.setSpacing(LAYOUT_CONFIG.DEFAULT_SPACING)
        layout.setContentsMargins(LAYOUT_CONFIG.DIALOG_MARGINS, LAYOUT_CONFIG.DIALOG_MARGINS, 
                                 LAYOUT_CONFIG.DIALOG_MARGINS, LAYOUT_CONFIG.DIALOG_MARGINS)
        
        # Widget de abas
        self.tab_widget = QTabWidget()
        
        # Aba principal (deve ser criada pelas classes filhas)
        self.main_tab = self.create_main_tab()
        self.tab_widget.addTab(self.main_tab, self.get_main_tab_title())
        
        # Aba de relatórios
        self.reports_tab = self.create_reports_tab()
        self.tab_widget.addTab(self.reports_tab, "Relatórios")
        
        layout.addWidget(self.tab_widget)
        self.setLayout(layout)
    
    def create_main_tab(self):
        """Cria a aba principal - deve ser sobrescrito pelas classes filhas"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Barra de ferramentas
        toolbar_layout = QHBoxLayout()
        toolbar_layout.addWidget(self.create_search_widget())
        toolbar_layout.addWidget(self.create_filter_widget())
        toolbar_layout.addStretch()
        toolbar_layout.addWidget(self.create_action_buttons())
        
        layout.addLayout(toolbar_layout)
        
        # Área principal
        main_area = self.create_main_area()
        layout.addWidget(main_area)
        
        tab.setLayout(layout)
        return tab
    
    def create_search_widget(self):
        """Cria widget de busca"""
        search_layout = QHBoxLayout()
        search_label = QLabel("Buscar:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(self.get_search_placeholder())
        self.search_input.textChanged.connect(self.search_data)
        
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        
        widget = QWidget()
        widget.setLayout(search_layout)
        return widget
    
    def create_filter_widget(self):
        """Cria widget de filtro - pode ser sobrescrito pelas classes filhas"""
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(self.get_filter_options())
        self.filter_combo.currentTextChanged.connect(self.apply_filter)
        return self.filter_combo
    
    def create_action_buttons(self):
        """Cria botões de ação - deve ser sobrescrito pelas classes filhas"""
        buttons_layout = QHBoxLayout()
        
        self.add_button = QPushButton("Adicionar")
        self.edit_button = QPushButton("Editar")
        self.delete_button = QPushButton("Excluir")
        self.export_excel_button = QPushButton("Exportar Excel")
        self.export_pdf_button = QPushButton("Exportar PDF")
        
        # Conectar botões
        self.add_button.clicked.connect(self.add_item)
        self.edit_button.clicked.connect(self.edit_item)
        self.delete_button.clicked.connect(self.delete_item)
        self.export_excel_button.clicked.connect(self.export_excel)
        self.export_pdf_button.clicked.connect(self.export_pdf)
        
        buttons_layout.addWidget(self.add_button)
        buttons_layout.addWidget(self.edit_button)
        buttons_layout.addWidget(self.delete_button)
        buttons_layout.addWidget(self.export_excel_button)
        buttons_layout.addWidget(self.export_pdf_button)
        
        widget = QWidget()
        widget.setLayout(buttons_layout)
        return widget
    
    def create_main_area(self):
        """Cria área principal com tabela e detalhes"""
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Tabela principal
        self.data_table = self.create_data_table()
        splitter.addWidget(self.data_table)
        
        # Área de detalhes
        details_group = self.create_details_group()
        splitter.addWidget(details_group)
        
        # Configurar tamanhos do splitter
        splitter.setSizes(UI_DIMENSIONS.SPLITTER_MAIN_SIZES)
        
        return splitter
    
    def create_data_table(self):
        """Cria tabela de dados - deve ser sobrescrito pelas classes filhas"""
        table = QTableWidget()
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        table.setSortingEnabled(True)
        
        # Configurar colunas
        self.setup_table_columns(table)
        
        # Conectar eventos
        table.itemSelectionChanged.connect(self.on_item_selected)
        table.itemClicked.connect(self.on_table_item_clicked)
        
        # Instalar filtro de eventos
        table.viewport().installEventFilter(self)
        
        return table
    
    def create_details_group(self):
        """Cria grupo de detalhes"""
        details_group = QGroupBox("Detalhes")
        details_layout = QVBoxLayout()
        
        self.details_text = QTextEdit()
        self.details_text.setReadOnly(True)
        
        self.details_text.setMaximumHeight(UI_DIMENSIONS.DETAILS_MAX_HEIGHT)
        
        details_layout.addWidget(self.details_text)
        details_group.setLayout(details_layout)
        
        return details_group
    
    def create_reports_tab(self):
        """Cria aba de relatórios"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        # Botões de relatório
        reports_layout = QHBoxLayout()
        
        self.report_all_button = QPushButton("Relatório Completo")
        self.report_filtered_button = QPushButton("Relatório Filtrado")
        self.report_summary_button = QPushButton("Resumo")
        
        self.report_all_button.clicked.connect(self.generate_full_report)
        self.report_filtered_button.clicked.connect(self.generate_filtered_report)
        self.report_summary_button.clicked.connect(self.generate_summary_report)
        
        reports_layout.addWidget(self.report_all_button)
        reports_layout.addWidget(self.report_filtered_button)
        reports_layout.addWidget(self.report_summary_button)
        reports_layout.addStretch()
        
        layout.addLayout(reports_layout)
        
        # Área de relatórios
        self.reports_area = QTextEdit()
        self.reports_area.setReadOnly(True)
        layout.addWidget(self.reports_area)
        
        tab.setLayout(layout)
        return tab
    
    def setup_theme(self):
        """Configura tema da interface"""
        colors = get_theme_colors()
        
        # Aplicar estilos comuns
        common_styles = THEME_CONFIG.COMMON_STYLES
        
        style = f"""
        QWidget {{
            background-color: {colors['background']};
            color: {colors['text']};
        }}
        
        {common_styles['button_primary'].format(primary=colors['primary'])}
        
        {common_styles['input_field'].format(primary=colors['primary'])}
        
        {common_styles['table_widget'].format(primary=colors['primary'], text=colors['text'])}
        
        {common_styles['group_box']}
        
        QTabWidget::pane {{
            border: 1px solid #ddd;
            background-color: {colors['background']};
        }}
        
        QTabBar::tab {{
            background-color: {colors['surface']};
            color: {colors['text']};
            padding: 8px 16px;
            margin-right: 2px;
            border: 1px solid #ddd;
            border-bottom: none;
            border-top-left-radius: 4px;
            border-top-right-radius: 4px;
        }}
        
        QTabBar::tab:selected {{
            background-color: {colors['background']};
            color: {colors['text']};
            border-bottom: 1px solid {colors['background']};
        }}
        
        QTabBar::tab:hover {{
            background-color: {colors['primary']};
            color: white;
        }}
        """
        
        self.setStyleSheet(style)
    
    # Métodos abstratos que devem ser implementados pelas classes filhas
    def get_main_tab_title(self):
        """Retorna título da aba principal"""
        raise NotImplementedError
    
    def get_search_placeholder(self):
        """Retorna placeholder do campo de busca"""
        return "Digite para buscar..."
    
    def get_filter_options(self):
        """Retorna opções do filtro"""
        return ["Todos"]
    
    def setup_table_columns(self, table):
        """Configura colunas da tabela"""
        raise NotImplementedError
    
    def load_data(self):
        """Carrega dados do módulo"""
        raise NotImplementedError
    
    def search_data(self):
        """Filtra dados por busca"""
        search_term = self.search_input.text().lower()
        if not search_term:
            self.filtered_data = self.data.copy()
        else:
            self.filtered_data = [item for item in self.data if self.matches_search(item, search_term)]
        
        self.display_data()
    
    def matches_search(self, item, search_term):
        """Verifica se item corresponde ao termo de busca"""
        # Implementação padrão - pode ser sobrescrita
        return any(str(value).lower().find(search_term) != -1 for value in item.values())
    
    def apply_filter(self):
        """Aplica filtro selecionado"""
        filter_text = self.filter_combo.currentText()
        if filter_text == "Todos":
            self.filtered_data = self.data.copy()
        else:
            self.filtered_data = [item for item in self.data if self.matches_filter(item, filter_text)]
        
        self.display_data()
    
    def matches_filter(self, item, filter_text):
        """Verifica se item corresponde ao filtro"""
        # Implementação padrão - pode ser sobrescrita
        return True
    
    def display_data(self):
        """Exibe dados na tabela"""
        self.data_table.setRowCount(len(self.filtered_data))
        
        for row, item in enumerate(self.filtered_data):
            self.populate_table_row(row, item)
    
    def populate_table_row(self, row, item):
        """Popula linha da tabela - deve ser sobrescrito pelas classes filhas"""
        raise NotImplementedError
    
    def on_item_selected(self):
        """Chamado quando item é selecionado"""
        current_row = self.data_table.currentRow()
        if current_row >= 0 and current_row < len(self.filtered_data):
            item = self.filtered_data[current_row]
            self.show_item_details(item)
    
    def show_item_details(self, item):
        """Mostra detalhes do item"""
        details = self.format_item_details(item)
        self.details_text.setText(details)
    
    def format_item_details(self, item):
        """Formata detalhes do item para exibição"""
        details = f"DETALHES DO ITEM\n"
        details += "=" * 30 + "\n\n"
        
        for key, value in item.items():
            if value is not None:
                details += f"{key.replace('_', ' ').title()}: {value}\n"
        
        return details
    
    def on_table_item_clicked(self, item):
        """Chamado quando item da tabela é clicado"""
        pass
    
    def eventFilter(self, obj, event):
        """Filtro de eventos para detectar cliques em área vazia"""
        if obj == self.data_table.viewport():
            if event.type() == event.Type.MouseButtonPress:
                item = self.data_table.itemAt(event.pos())
                if item is None:
                    self.data_table.clearSelection()
                    return True
        return super().eventFilter(obj, event)
    
    # Métodos de ação - devem ser sobrescritos pelas classes filhas
    def add_item(self):
        """Adiciona novo item"""
        raise NotImplementedError
    
    def edit_item(self):
        """Edita item selecionado"""
        raise NotImplementedError
    
    def delete_item(self):
        """Exclui item selecionado"""
        raise NotImplementedError
    
    def export_excel(self):
        """Exporta dados para Excel"""
        raise NotImplementedError
    
    def export_pdf(self):
        """Exporta dados para PDF"""
        raise NotImplementedError
    
    # Métodos de relatório
    def generate_full_report(self):
        """Gera relatório completo"""
        report = self.create_report(self.data)
        self.reports_area.setText(report)
    
    def generate_filtered_report(self):
        """Gera relatório filtrado"""
        report = self.create_report(self.filtered_data)
        self.reports_area.setText(report)
    
    def generate_summary_report(self):
        """Gera relatório resumido"""
        report = self.create_summary_report()
        self.reports_area.setText(report)
    
    def create_report(self, data):
        """Cria relatório dos dados"""
        if not data:
            return "Nenhum dado encontrado para o relatório."
        
        report = f"RELATÓRIO - {self.module_name.upper()}\n"
        line_length = REPORT_CONFIG.REPORT_LINE_LENGTH
        report += "=" * line_length + "\n\n"
        
        for item in data:
            report += self.format_report_item(item)
            section_length = REPORT_CONFIG.REPORT_SECTION_LENGTH
            report += "-" * section_length + "\n"
        
        return report
    
    def format_report_item(self, item):
        """Formata item para relatório"""
        formatted = ""
        for key, value in item.items():
            if value is not None:
                formatted += f"{key.replace('_', ' ').title()}: {value}\n"
        return formatted + "\n"
    
    def create_summary_report(self):
        """Cria relatório resumido"""
        total = len(self.filtered_data)
        line_length = REPORT_CONFIG.REPORT_LINE_LENGTH
        return f"RESUMO - {self.module_name.upper()}\n" + \
               "=" * line_length + f"\n\n" + \
               f"Total de itens: {total}\n" + \
               f"Período: {self.get_report_period()}\n"


class BaseDialog(QDialog):
    """Classe base para diálogos do Mini ERP"""
    
    def __init__(self, parent, title, width=UI_DIMENSIONS.DIALOG_MEDIUM_WIDTH, height=UI_DIMENSIONS.DIALOG_MEDIUM_HEIGHT):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setFixedSize(width, height)
        self.setModal(True)
        
        self.setup_ui()
        self.setup_theme()
    
    def setup_ui(self):
        """Cria interface do diálogo"""
        layout = QVBoxLayout()
        layout.setSpacing(LAYOUT_CONFIG.DIALOG_SPACING)
        layout.setContentsMargins(LAYOUT_CONFIG.DIALOG_MARGINS, LAYOUT_CONFIG.DIALOG_MARGINS,
                                 LAYOUT_CONFIG.DIALOG_MARGINS, LAYOUT_CONFIG.DIALOG_MARGINS)
        
        # Formulário
        self.form_group = QGroupBox("Dados")
        self.form_layout = QFormLayout()
        self.form_layout.setSpacing(LAYOUT_CONFIG.FORM_SPACING)
        self.form_group.setLayout(self.form_layout)
        
        layout.addWidget(self.form_group)
        
        # Botões
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)
        
        layout.addWidget(self.button_box)
        self.setLayout(layout)
    
    def setup_theme(self):
        """Configura tema do diálogo"""
        colors = get_theme_colors()
        
        style = f"""
        QDialog {{
            background-color: {colors['background']};
        }}
        
        {THEME_CONFIG.COMMON_STYLES['input_field'].format(primary=colors['primary'])}
        
        {THEME_CONFIG.COMMON_STYLES['button_primary'].format(primary=colors['primary'])}
        
        {THEME_CONFIG.COMMON_STYLES['group_box']}
        """
        
        self.setStyleSheet(style)
    
    def add_form_field(self, label, widget):
        """Adiciona campo ao formulário"""
        self.form_layout.addRow(label, widget)
    
    def get_form_data(self):
        """Retorna dados do formulário - deve ser sobrescrito pelas classes filhas"""
        return {}
    
    def validate_form(self):
        """Valida formulário - deve ser sobrescrito pelas classes filhas"""
        return True
