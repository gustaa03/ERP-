"""
Funções auxiliares gerais
"""
import re
from datetime import datetime, date
from typing import Optional

def validate_cpf(cpf: str) -> bool:
    """Valida CPF"""
    # Remove caracteres não numéricos
    cpf = re.sub(r'[^0-9]', '', cpf)
    
    # Verifica se tem 11 dígitos
    if len(cpf) != 11:
        return False
    
    # Verifica se todos os dígitos são iguais
    if cpf == cpf[0] * 11:
        return False
    
    # Calcula o primeiro dígito verificador
    sum1 = sum(int(cpf[i]) * (10 - i) for i in range(9))
    digit1 = 11 - (sum1 % 11)
    if digit1 >= 10:
        digit1 = 0
    
    # Calcula o segundo dígito verificador
    sum2 = sum(int(cpf[i]) * (11 - i) for i in range(10))
    digit2 = 11 - (sum2 % 11)
    if digit2 >= 10:
        digit2 = 0
    
    # Verifica se os dígitos calculados coincidem com os fornecidos
    return cpf[9] == str(digit1) and cpf[10] == str(digit2)

def validate_cnpj(cnpj: str) -> bool:
    """Valida CNPJ"""
    # Remove caracteres não numéricos
    cnpj = re.sub(r'[^0-9]', '', cnpj)
    
    # Verifica se tem 14 dígitos
    if len(cnpj) != 14:
        return False
    
    # Verifica se todos os dígitos são iguais
    if cnpj == cnpj[0] * 14:
        return False
    
    # Calcula o primeiro dígito verificador
    weights1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    sum1 = sum(int(cnpj[i]) * weights1[i] for i in range(12))
    digit1 = 11 - (sum1 % 11)
    if digit1 >= 10:
        digit1 = 0
    
    # Calcula o segundo dígito verificador
    weights2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    sum2 = sum(int(cnpj[i]) * weights2[i] for i in range(13))
    digit2 = 11 - (sum2 % 11)
    if digit2 >= 10:
        digit2 = 0
    
    # Verifica se os dígitos calculados coincidem com os fornecidos
    return cnpj[12] == str(digit1) and cnpj[13] == str(digit2)

def validate_email(email: str) -> bool:
    """Valida formato de email"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone: str) -> bool:
    """Valida formato de telefone brasileiro"""
    # Remove caracteres não numéricos
    phone = re.sub(r'[^0-9]', '', phone)
    
    # Verifica se tem 10 ou 11 dígitos
    return len(phone) in [10, 11]

def format_cpf(cpf: str) -> str:
    """Formata CPF com máscara"""
    cpf = re.sub(r'[^0-9]', '', cpf)
    if len(cpf) == 11:
        return f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
    return cpf

def format_cnpj(cnpj: str) -> str:
    """Formata CNPJ com máscara"""
    cnpj = re.sub(r'[^0-9]', '', cnpj)
    if len(cnpj) == 14:
        return f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}"
    return cnpj

def format_phone(phone: str) -> str:
    """Formata telefone com máscara"""
    phone = re.sub(r'[^0-9]', '', phone)
    if len(phone) == 11:
        return f"({phone[:2]}) {phone[2:7]}-{phone[7:]}"
    elif len(phone) == 10:
        return f"({phone[:2]}) {phone[2:6]}-{phone[6:]}"
    return phone

def format_currency(value: float) -> str:
    """Formata valor monetário"""
    return f"R$ {value:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')

def parse_currency(value: str) -> float:
    """Converte string monetária para float"""
    # Remove caracteres não numéricos exceto vírgula e ponto
    value = re.sub(r'[^\d,.]', '', value)
    
    # Se tem vírgula e ponto, assume que vírgula é decimal
    if ',' in value and '.' in value:
        value = value.replace('.', '').replace(',', '.')
    # Se só tem vírgula, assume que é decimal
    elif ',' in value:
        value = value.replace(',', '.')
    
    try:
        return float(value)
    except ValueError:
        return 0.0

def format_date(date_obj) -> str:
    """Formata data para string brasileira"""
    if isinstance(date_obj, str):
        try:
            date_obj = datetime.strptime(date_obj, '%Y-%m-%d').date()
        except ValueError:
            return date_obj
    
    if isinstance(date_obj, (date, datetime)):
        return date_obj.strftime('%d/%m/%Y')
    
    return str(date_obj)

def format_datetime(datetime_obj) -> str:
    """Formata data e hora para string brasileira"""
    if isinstance(datetime_obj, str):
        try:
            datetime_obj = datetime.strptime(datetime_obj, '%Y-%m-%d %H:%M:%S')
        except ValueError:
            return datetime_obj
    
    if isinstance(datetime_obj, datetime):
        return datetime_obj.strftime('%d/%m/%Y %H:%M')
    
    return str(datetime_obj)

def parse_date(date_str: str) -> Optional[date]:
    """Converte string de data para objeto date"""
    formats = ['%d/%m/%Y', '%Y-%m-%d', '%d-%m-%Y']
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue
    
    return None

def parse_datetime(datetime_str: str) -> Optional[datetime]:
    """Converte string de data e hora para objeto datetime"""
    formats = [
        '%d/%m/%Y %H:%M',
        '%Y-%m-%d %H:%M:%S',
        '%d-%m-%Y %H:%M',
        '%d/%m/%Y',
        '%Y-%m-%d'
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(datetime_str, fmt)
        except ValueError:
            continue
    
    return None

def clean_string(text: str) -> str:
    """Remove espaços extras e caracteres especiais, converte para minúscula"""
    if not text:
        return ""
    
    # Remove espaços extras
    text = re.sub(r'\s+', ' ', text.strip())
    
    # Remove caracteres de controle
    text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
    
    # Converter para minúscula
    text = text.lower()
    
    return text

def generate_code(prefix: str = "", length: int = 6) -> str:
    """Gera código único"""
    import random
    import string
    
    if prefix:
        return f"{prefix}{''.join(random.choices(string.digits, k=length))}"
    else:
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

def get_file_extension(filename: str) -> str:
    """Retorna a extensão de um arquivo"""
    return filename.split('.')[-1].lower() if '.' in filename else ""

def is_valid_file_type(filename: str, allowed_types: list) -> bool:
    """Verifica se o tipo de arquivo é permitido"""
    extension = get_file_extension(filename)
    return extension in allowed_types

def calculate_age(birth_date: date) -> int:
    """Calcula idade baseada na data de nascimento"""
    today = date.today()
    age = today.year - birth_date.year
    
    # Ajusta se ainda não fez aniversário este ano
    if today.month < birth_date.month or (today.month == birth_date.month and today.day < birth_date.day):
        age -= 1
    
    return age

def truncate_text(text: str, max_length: int = 50) -> str:
    """Trunca texto com reticências"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."

def safe_int(value, default: int = 0) -> int:
    """Converte valor para int de forma segura"""
    try:
        return int(value)
    except (ValueError, TypeError):
        return default

def safe_float(value, default: float = 0.0) -> float:
    """Converte valor para float de forma segura"""
    try:
        return float(value)
    except (ValueError, TypeError):
        return default

def validate_document_unique(document: str, table: str, exclude_id: int = None) -> bool:
    """
    Valida se CPF/CNPJ é único no sistema
    
    Args:
        document: CPF ou CNPJ
        table: Nome da tabela ('clients' ou 'suppliers')
        exclude_id: ID para excluir da verificação (para edições)
    
    Returns:
        bool: True se único, False se já existe
    """
    from database.db_connection import get_db
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        if exclude_id:
            cursor.execute(f"SELECT id FROM {table} WHERE document = ? AND id != ?", (document, exclude_id))
        else:
            cursor.execute(f"SELECT id FROM {table} WHERE document = ?", (document,))
        
        result = cursor.fetchone()
        return result is None
    except Exception as e:
        print(f"Erro ao validar documento único: {e}")
        return False
    finally:
        conn.close()

def validate_product_code_unique(code: str, exclude_id: int = None) -> bool:
    """
    Valida se código do produto é único
    
    Args:
        code: Código do produto
        exclude_id: ID para excluir da verificação (para edições)
    
    Returns:
        bool: True se único, False se já existe
    """
    from database.db_connection import get_db
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        if exclude_id:
            cursor.execute("SELECT id FROM products WHERE code = ? AND id != ?", (code, exclude_id))
        else:
            cursor.execute("SELECT id FROM products WHERE code = ?", (code,))
        
        result = cursor.fetchone()
        return result is None
    except Exception as e:
        print(f"Erro ao validar código único: {e}")
        return False
    finally:
        conn.close()