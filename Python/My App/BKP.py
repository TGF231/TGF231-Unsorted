import os
import configparser

path = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(path, 'registros.cfg')

def print_aliases():
    config = configparser.ConfigParser()
    config.read(file_path)

    if 'Registros' in config:
        for key in config['Registros']:
            record = config['Registros'][key]
            parts = record.split(' ')
            if 'Alias:' in parts:
                alias_index = parts.index('Alias:') + 1
                if alias_index < len(parts):
                    alias = parts[alias_index]
                    print(alias)

print_aliases()