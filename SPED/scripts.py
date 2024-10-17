# scripts.py

def load_sped_file(file_path, conn):
    cursor = conn.cursor()
    with open(file_path, 'r', encoding='latin-1') as file:
        order = 0
        for line in file:
            line = line.strip()
            if line:
                fields = line.split('|')
                if len(fields) > 1:
                    record_type = fields[1]
                    content = line
                    cursor.execute(
                        "INSERT INTO sped_records (record_type, record_order, content) VALUES (?, ?, ?)",
                        (record_type, order, content)
                    )
                    order += 1
        conn.commit()
