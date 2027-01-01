import sqlite3

DB_PATH = "Ocorrencias.db"

def conectar():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def inicializar_banco():
    conn = conectar()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS ocorrenciasCliente (
        id TEXT PRIMARY KEY,
        data_hora TEXT NOT NULL,
        cliente TEXT NOT NULL,
        problema TEXT NOT NULL,
        status TEXT NOT NULL,
        urgencia TEXT NOT NULL,
        prazo TEXT NOT NULL)   
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS ocorrenciasInterno (
        id TEXT PRIMARY KEY,
        data_hora TEXT NOT NULL,
        local TEXT NOT NULL,
        problema TEXT NOT NULL,
        solicitante TEXT NOT NULL,
        status TEXT NOT NULL,
        urgencia TEXT NOT NULL)    
     """)
    
    conn.commit()
    conn.close()