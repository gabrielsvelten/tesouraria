import psycopg2

def conectar_banco():
    # Defina aqui as credenciais que você usa para acessar seu PostgreSQL
    conexao = psycopg2.connect(
        host="localhost",
        database="pessoal",  # <-- Ajuste o nome do seu banco aqui
        user="postgres",
        password="PnCdEL", # <-- Ajuste a sua senha aqui
        port="5432"
    )
    return conexao

def cadastrar_conta(nome, saldo, situacao, criado_por_id): # 🌟 Adicione o 4º parâmetro aqui
    conexao = conectar_banco()
    cursor = conexao.cursor()
    
    # Adicionado o 'criado_por_id' no INSERT e o %s correspondente
    cursor.execute("""
        INSERT INTO public.contas (nome, saldo, situacao, criado_por_id)
        VALUES (%s, %s, %s, %s)
    """, (nome, saldo, situacao, criado_por_id))
    
    conexao.commit()
    cursor.close()
    conexao.close()

# --- NOVA FUNÇÃO PARA TRAZER AS CONTAS CADASTRADAS ---
def listar_contas(situacao_filtro='A'):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    
    cursor.execute("""
        SELECT 
            c.id, 
            c.nome, 
            c.saldo, 
            c.situacao, 
            TO_CHAR(c.data_criacao, 'DD/MM/YYYY HH24:MI') as data_criacao, 
            COALESCE(p.nome, 'Sistema') as criado_por 
        FROM public.contas c
        LEFT JOIN public.pessoa p ON p.id = c.criado_por_id
        WHERE c.situacao = %s
        ORDER BY c.id DESC
    """, (situacao_filtro,))
    
    contas = cursor.fetchall()
    cursor.close()
    conexao.close()
    return contas

### INATIVAR CONTAS
def inativar_conta(id_conta):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    
    # Faz o UPDATE da situação para 'I' (Inativa) baseado no ID da conta
    cursor.execute("""
        UPDATE public.contas 
        SET situacao = 'I' 
        WHERE id = %s
    """, (id_conta,))
    
    conexao.commit()
    cursor.close()
    conexao.close()


    ##alternar situacao
def alternar_situacao_conta(id_conta):
    conexao = conectar_banco()
    cursor = conexao.cursor()
    
    cursor.execute("SELECT situacao FROM public.contas WHERE id = %s", (id_conta,))
    resultado = cursor.fetchone()
    
    if resultado:
        situacao_atual = resultado[0]
        nova_situacao = 'I' if situacao_atual == 'A' else 'A'
        
        cursor.execute("""
            UPDATE public.contas 
            SET situacao = %s 
            WHERE id = %s
        """, (nova_situacao, id_conta))
        
        conexao.commit()
        
    cursor.close()
    conexao.close()