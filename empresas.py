from conexao import conectar

def verificar_login(login, senha):
    """Verifica se existe um usuário com esse login e senha exatos no banco"""
    conexao = conectar()
    cursor = conexao.cursor()
    
    cursor.execute("""
        SELECT id FROM public.usuario 
        WHERE login = %s AND senha = %s
    """, (login, senha))
    
    usuario = cursor.fetchone()
    cursor.close()
    conexao.close()
    return usuario is not None

def vincular_usuario_a_pessoa(login, senha, pessoa_id):
    """Cria o usuário na tabela usuario e atualiza a tabela pessoa com o ID gerado"""
    conexao = conectar()
    cursor = conexao.cursor()
    try:
        # 1. Cria o login e senha na tabela public.usuario
        sql_usuario = "INSERT INTO public.usuario (login, senha) VALUES (%s, %s) RETURNING id"
        cursor.execute(sql_usuario, (login, senha))
        usuario_id = cursor.fetchone()[0]

        # 2. Atualiza a tabela public.pessoa vinculando esse novo usuario_id
        sql_pessoa = "UPDATE public.pessoa SET usuario_id = %s WHERE id = %s"
        cursor.execute(sql_pessoa, (usuario_id, pessoa_id))
        
        conexao.commit()
        sucesso = True
    except Exception as e:
        print("Erro no banco:", e)
        conexao.rollback()
        sucesso = False

    cursor.close()
    conexao.close()
    return sucesso

def listar_usuarios_sistema():
    """Busca as pessoas que já possuem um usuário e exibe o login delas"""
    conexao = conectar()
    cursor = conexao.cursor()
    
    cursor.execute("""
        SELECT u.id, p.nome, u.login 
        FROM public.usuario u
        INNER JOIN public.pessoa p ON p.usuario_id = u.id
        ORDER BY u.id
    """)
    usuarios = cursor.fetchall()
    
    cursor.close()
    conexao.close()
    return usuarios

def cadastrar_empresa(descricao, cnpj):
    """Insere uma nova empresa na tabela public.empresa"""
    conexao = conectar()
    cursor = conexao.cursor()
    
    sql = "INSERT INTO public.empresa (descricao, cnpj) VALUES (%s, %s)"
    cursor.execute(sql, (descricao, cnpj))
    conexao.commit()
    
    cursor.close()
    conexao.close()