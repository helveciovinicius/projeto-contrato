import re
import unicodedata

def formatarg(numero):
    """Formatar RG"""
    if not numero:
        return ''
    numero = str(numero).replace(".", "").replace("-", "").strip()
    if numero and numero[0].lower() != "m":
        return 'MG-{}.{}.{}'.format(numero[:2], numero[2:5], numero[5:])
    else:
        return '{}-{}.{}.{}'.format(numero[:2], numero[2:4], numero[4:7], numero[7:])

def formatatel(numero):
    """Formatar telefone"""
    if not numero:
        return ''
    numero = str(numero).replace("(", "").replace(")", "").replace(" ", "").replace("-", "").strip()
    if numero and numero[0] != "0":
        return '(0{}) {} {}-{}'.format(numero[:2], numero[2:3], numero[3:7], numero[7:])
    else:
        return '({}) {} {}-{}'.format(numero[:3], numero[3:4], numero[4:8], numero[8:])

def formatacpf(numero):
    """Formatar CPF"""
    if not numero:
        return ""
    numero = str(numero).replace(".", "").replace("-", "")
    if not numero.isdigit():
        return ""
    
    formatted_cpf = ""
    if len(numero) > 0:
        formatted_cpf += numero[0:3]
    if len(numero) > 3:
        formatted_cpf += "." + numero[3:6]
    if len(numero) > 6:
        formatted_cpf += "." + numero[6:9]
    if len(numero) > 9:
        formatted_cpf += "-" + numero[9:11]
    return formatted_cpf

def format_cpf_input(e):
    """Formatar CPF durante a digitação"""
    value = e.control.value
    e.control.value = formatacpf(value)
    e.control.update()

def format_date_input(e):
    """Formatar data durante a digitação"""
    value = re.sub(r'[^\d]', '', e.control.value)
    if len(value) > 8:
        value = value[:8]
    
    formatted_value = ""
    for i, char in enumerate(value):
        if i == 2 or i == 4:
            formatted_value += "/"
        formatted_value += char
    
    e.control.value = formatted_value
    e.control.update()

def format_phone_input(e):
    """Formatar telefone durante a digitação"""
    value = e.control.value.replace("(", "").replace(")", "").replace(" ", "").replace("-", "")
    if len(value) > 11:
        value = value[:11]
    
    formatted_value = ""
    if len(value) > 0:
        formatted_value += "(" + value[0:2]
    if len(value) > 2:
        formatted_value += ") " + value[2:3]
    if len(value) > 3:
        formatted_value += " " + value[3:7]
    if len(value) > 7:
        formatted_value += "-" + value[7:11]
    
    e.control.value = formatted_value
    e.control.update()

def format_hora_input(e):
    """Formatar hora durante a digitação"""
    value = e.control.value.replace(":", "")
    if len(value) > 4:
        value = value[:4]
    
    formatted_value = ""
    for i, char in enumerate(value):
        if i == 2:
            formatted_value += ":"
        formatted_value += char
    
    e.control.value = formatted_value
    e.control.update()

def remove_acentos(texto):
    """Remover acentos do texto"""
    if not texto:
        return ""
    texto = str(texto)
    texto_normalizado = unicodedata.normalize('NFD', texto)
    return ''.join(c for c in texto_normalizado if unicodedata.category(c) != 'Mn')