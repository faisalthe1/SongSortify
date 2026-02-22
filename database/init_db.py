import sqlite3
import os


script_dir = os.path.dirname(os.path.abspath(__file__))
schema_path = os.path.join(script_dir, 'schema.sql')

conn = sqlite3.connect('song_sortify.db')
conn.executescript(open(schema_path).read())
conn.close()
print("Database created.")