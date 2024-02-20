# Sua string original
string_original = '7,46,50,51,62,64,68,71,72,73,75,81,82,84,85,88,94,95,99,100,101,102,103,104,105,106,107,110,117,118,119,120,121,122,123,124,126,128,132,142,149,150,151,153,156,157,159,160,162,166,171,175,177,180,181,189,190,191,192,193,194,195,196,197,198,199,200,201,202,203,204,205,206,207,208,209,210,211,212,213,214,215,216,217,218,219,220,221,222,223,224,225,226,227,228,229,230,231,232,233,234,238,239,240,241,242,243,244,245,246,247,248,249,250,251,252,253,254,255,256,257,258,259,261,263,264,266,267,268,269,270,271,272,273,274,275,276,277,278,279,280,281,282,283,284,285,286,287'

# Remova as aspas
string_sem_aspas = string_original.replace("'", "")

# Separe os números usando vírgula como delimitador
numeros = string_sem_aspas.split(',')

# Agora, 'numeros' é uma lista que você pode usar na sua consulta SQL
# Exemplo de uso em uma consulta SELECT
consulta_sql = f"SELECT * FROM sua_tabela WHERE seu_campo IN ({','.join(numeros)})"
print(consulta_sql)