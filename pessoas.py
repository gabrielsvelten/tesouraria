from conexao import conectar

def cadastrar_pessoa_simples(nome, cpf, telefone):
    """Insere uma pessoa sem empresa ou usuario definidos ainda"""
    conexao = conectar()
    cursor = conexao.cursor()
    
    sql = """
        INSERT INTO public.pessoa (nome, cpf, telefone)
        VALUES (%s, %s, %s)
    """
    cursor.execute(sql, (nome, cpf, telefone))
    conexao.commit()
    
    cursor.close()
    conexao.close()

def listar_pessoas_sem_usuario():
    """Busca as pessoas onde a coluna usuario_id está vazia (NULL)"""
    conexao = conectar()
    cursor = conexao.cursor()
    
    cursor.execute("""
        SELECT id, nome 
        FROM public.pessoa 
        WHERE usuario_id IS NULL
        ORDER BY nome
    """)
    pessoas = cursor.fetchall()
    
    cursor.close()
    conexao.close()
    return pessoas