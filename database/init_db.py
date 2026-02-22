import sqlite3

conn = sqlite3.connect('song_sortify.db')
conn.executescript(open('schema.sql').read())
conn.close()
print("Database created.")