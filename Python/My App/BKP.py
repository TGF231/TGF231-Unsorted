import os
import configparser
import subprocess

script_dir = os.path.dirname(os.path.abspath(__file__))
config_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "registros.cfg")

def backup():
    config = configparser.ConfigParser()
    config.read(config_file_path)
    # Read the alias and Host from the file and print the output
    if 'Registros' in config:
        for value in config['Registros'].values():
            parts = value.split('Alias:')
            if len(parts) > 1:
                alias = parts[1].split('Host:')[0].strip()
                Host = parts[1].split('Host:')[1].strip() if len(parts[1].split('Host:')) > 1 and parts[1].split('Host:')[1].strip() != 'LOCALHOST' else ''
                Host = f"{Host}:" if Host else ''
                print(f"{alias} {Host}")
                username = "SYSDBA"
                password = "masterkey"
                backup_file_path = r"C:\Users\thiag\Documents\{alias}.fbk".format(alias=alias)
                command = r'"C:\Program Files\Firebird\Firebird_2_5\bin\gbak.exe" -b -user {username} -password {password} {Host}"{alias}" {backup_file_path}'.format(username=username, password=password, Host=Host, alias=alias, backup_file_path=backup_file_path)
                subprocess.run(command, shell=True)
backup()