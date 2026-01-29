import sqlite3

def conectar():
    return sqlite3.connect("sistema_escolar.db")

def criar_tabelas():
    conn = conectar()
    cursor = conn.cursor()
    # Tabela de Professores
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS professores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            disciplina TEXT,
            dia TEXT,
            hora TEXT
        )
    """)
    # Tabela de Alunos (com chave estrangeira para professor)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alunos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            curso TEXT,
            endereco TEXT,
            email TEXT,
            telefone TEXT,
            professor_id INTEGER,
            FOREIGN KEY (professor_id) REFERENCES professores(id)
        )
    """)
    # Tabela de Login simples
    cursor.execute("CREATE TABLE IF NOT EXISTS usuarios (user TEXT, senha TEXT)")
    cursor.execute("INSERT OR IGNORE INTO usuarios VALUES ('admin', '1234')")
    conn.commit()
    conn.close()

def verificar_login(u, s):
    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT * FROM usuarios WHERE user=? AND senha=?", (u, s))
    res = c.fetchone()
    conn.close()
    return res

# --- Funções de Alunos ---
def inserir_aluno(n, c, e, m, t, p_id):
    conn = conectar()
    conn.cursor().execute("INSERT INTO alunos (nome, curso, endereco, email, telefone, professor_id) VALUES (?,?,?,?,?,?)", (n, c, e, m, t, p_id))
    conn.commit(); conn.close()

def selecionar_alunos():
    conn = conectar()
    res = conn.cursor().execute("SELECT * FROM alunos").fetchall()
    conn.close(); return res

def buscar_aluno_por_id(id_a):
    conn = conectar()
    res = conn.cursor().execute("SELECT * FROM alunos WHERE id=?", (id_a,)).fetchone()
    conn.close(); return res

def atualizar_aluno(id_a, n, c, e, m, t, p_id):
    conn = conectar()
    conn.cursor().execute("UPDATE alunos SET nome=?, curso=?, endereco=?, email=?, telefone=?, professor_id=? WHERE id=?", (n, c, e, m, t, p_id, id_a))
    conn.commit(); conn.close()

def excluir_aluno(id_a):
    conn = conectar()
    conn.cursor().execute("DELETE FROM alunos WHERE id=?", (id_a,))
    conn.commit(); conn.close()

# --- Funções de Professores ---
def inserir_professor(n, d, di, h):
    conn = conectar()
    conn.cursor().execute("INSERT INTO professores (nome, disciplina, dia, hora) VALUES (?,?,?,?)", (n, d, di, h))
    conn.commit(); conn.close()

def selecionar_professores():
    conn = conectar()
    res = conn.cursor().execute("SELECT * FROM professores").fetchall()
    conn.close(); return res

def buscar_professor_por_id(id_p):
    conn = conectar()
    res = conn.cursor().execute("SELECT * FROM professores WHERE id=?", (id_p,)).fetchone()
    conn.close(); return res

def atualizar_professor(id_p, n, d, di, h):
    conn = conectar()
    conn.cursor().execute("UPDATE professores SET nome=?, disciplina=?, dia=?, hora=? WHERE id=?", (n, d, di, h, id_p))
    conn.commit(); conn.close()

def excluir_professor(id_p):
    conn = conectar()
    conn.cursor().execute("DELETE FROM professores WHERE id=?", (id_p,))
    conn.commit(); conn.close()

# --- NOVA FUNÇÃO PARA O RELATÓRIO ---
def relatorio_geral_db():
    conn = conectar()
    cursor = conn.cursor()
    # Busca Nome Aluno, Curso, Dia, Hora e Nome Professor
    query = """
    SELECT a.nome, a.curso, p.dia, p.hora, p.nome 
    FROM alunos a
    INNER JOIN professores p ON a.professor_id = p.id
    """
    cursor.execute(query)
    dados = cursor.fetchall()
    conn.close()
    return dados