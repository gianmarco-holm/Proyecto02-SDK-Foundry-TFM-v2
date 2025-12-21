import sqlite3

# Leer SQL
with open('data/init_db.sql', 'r') as f:
    sql_script = f.read()

# Ejecutar
conn = sqlite3.connect('data/tfm_learning.db')
cursor = conn.cursor()
cursor.executescript(sql_script)
conn.commit()
conn.close()

print("✓ BD inicializada correctamente")

# Verificar
conn = sqlite3.connect('data/tfm_learning.db')
cursor = conn.cursor()
cursor.execute("SELECT COUNT(*) FROM questions")
count = cursor.fetchone()[0]
conn.close()

print(f"✓ {count} preguntas en la BD")
