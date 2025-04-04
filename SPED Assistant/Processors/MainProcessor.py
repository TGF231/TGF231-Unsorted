# Processors/MainProcessor.py

class HierarchicalItem:
    def __init__(self, parent, data, level_type, original_index):
        self.parent = parent
        self.children = []
        self.data = data
        self.level_type = level_type
        self.original_index = original_index
        self.processed = False

class SPEDProcessor:
    def process_hierarchy(self, registros):
        """
        Processa a lista de registros (cada registro sendo uma lista de campos)
        e monta uma hierarquia baseada em tipos (ex.: C100, C170, etc.).
        """
        hierarchy = []
        current_c100 = None
        for idx, campos in enumerate(registros):
            registro_type = campos[0]
            if registro_type == 'C100':
                current_c100 = HierarchicalItem(None, campos, 'C100', idx)
                hierarchy.append(current_c100)
            elif registro_type in ['C170', 'C190', 'C110'] and current_c100:
                item = HierarchicalItem(current_c100, campos, registro_type, idx)
                current_c100.children.append(item)
        return hierarchy

def parse_sped_file(file_path):
    """
    Abre e lê o arquivo SPED, retornando uma lista de registros.
    Cada registro é uma lista dos campos (usando '|' como delimitador, ignorando o primeiro e último item).
    """
    registros = []
    with open(file_path, 'r', encoding='latin-1') as file:
        for line in file:
            line = line.strip()
            if line:
                # Exemplo: "|C100|campo1|campo2|...|"
                registros.append(line.split('|')[1:-1])
    return registros
