from contas import conectar_banco

def inicializar_tabela_eventos():
    """
    Garante que a estrutura relacional com a tabela de eventos esteja correta no banco.
    """
    conexao = conectar_banco()
    cursor = conexao.cursor()
    
    sql = """
    CREATE TABLE IF NOT EXISTS public.eventos (
        id SERIAL PRIMARY KEY,
        nome VARCHAR(100) NOT NULL,
        data_evento DATE NULL,
        tipo_evento INT NULL,
        empresa_id INT NULL,
        situacao CHAR(1) DEFAULT 'A' NULL,
        id_usuario_logado INT NULL,
        saldo NUMERIC(15, 2) DEFAULT 0.00 NULL,
        CONSTRAINT fk_empresa FOREIGN KEY (empresa_id) REFERENCES public.empresa(id),
        CONSTRAINT fk_usuario_evento FOREIGN KEY (id_usuario_logado) REFERENCES public.pessoa(id)
    );
    """
    try:
        cursor.execute(sql)
        conexao.commit()
        print("Tabela public.eventos verificada/criada com sucesso.")
    except Exception as e:
        print("Erro ao inicializar a tabela de eventos:", e)
        conexao.rollback()
    finally:
        cursor.close()
        conexao.close()

def cadastrar_evento(nome, data_evento, tipo_evento, empresa_id, id_usuario_logado, situacao='A', saldo=0.00):
    """
    Insere um novo evento associando-o a todas as informações enviadas pelo formulário.
    """
    conexao = conectar_banco()
    cursor = conexao.cursor()
    
    sql = """
        INSERT INTO public.eventos (nome, data_evento, tipo_evento, empresa_id, id_usuario_logado, situacao, saldo) 
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    try:
        # Passando exatamente os parâmetros mapeados para a sua tabela real
        cursor.execute(sql, (nome, data_evento, tipo_evento, empresa_id, id_usuario_logado, situacao, saldo))
        conexao.commit()
    except Exception as e:
        conexao.rollback()
        raise e
    finally:
        cursor.close()
        conexao.close()

def listar_eventos(situacao_filtro):
    """
    Retorna a lista de eventos filtrados pela situação ('A' ou 'I')
    trazendo todas as 8 colunas necessárias para o layout da tela.
    """
    conexao = conectar_banco()
    cursor = conexao.cursor()
    
    # Adicionamos todas as colunas que a sua linha de desempacotamento (unpacking) espera
    sql = """
        SELECT id, nome, data_evento, tipo_evento, empresa_id, situacao, id_usuario_logado, saldo
        FROM public.eventos
        WHERE situacao = %s
        ORDER BY nome ASC
    """
    try:
        cursor.execute(sql, (situacao_filtro,))
        eventos = cursor.fetchall()
        return eventos
    except Exception as e:
        print("Erro ao listar eventos do banco:", e)
        return []
    finally:
        cursor.close()
        conexao.close()

def alternar_situacao_evento(id_evento):
    """
    Inverte o status do evento. Se estiver Ativo ('A') vira Inativo ('I') e vice-versa.
    """
    conexao = conectar_banco()
    cursor = conexao.cursor()
    
    try:
        cursor.execute("SELECT situacao FROM public.eventos WHERE id = %s", (id_evento,))
        resultado = cursor.fetchone()
        
        if resultado:
            situacao_atual = resultado[0]
            nova_situacao = 'I' if situacao_atual == 'A' else 'A'
            
            cursor.execute("UPDATE public.eventos SET situacao = %s WHERE id = %s", (nova_situacao, id_evento))
            conexao.commit()
    except Exception as e:
        conexao.rollback()
        raise e
    finally:
        cursor.close()
        conexao.close()

if __name__ == "__main__":
    inicializar_tabela_eventos()

def registrar_movimentacao_evento(evento_id, tipo, valor, descricao, id_usuario_logado):
    """
    Registra uma entrada ('E') ou saída ('S') no evento e atualiza o saldo dele.
    """
    conexao = conectar_banco()
    cursor = conexao.cursor()
    
    # 1. Cria a tabela de histórico de movimentações do evento se não existir
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS public.eventos_movimentacoes (
            id SERIAL PRIMARY KEY,
            evento_id INT NOT NULL,
            tipo CHAR(1) NOT NULL, -- 'E' para Entrada, 'S' para Saída
            valor NUMERIC(15, 2) NOT NULL,
            descricao VARCHAR(255),
            data_movimentacao TIMESTAMP DEFAULT NOW(),
            id_usuario INT,
            CONSTRAINT fk_evento_mov FOREIGN KEY (evento_id) REFERENCES public.eventos(id) ON DELETE CASCADE,
            CONSTRAINT fk_usuario_mov FOREIGN KEY (id_usuario) REFERENCES public.pessoa(id)
        );
    """)
    
    try:
        # 2. Insere o registro da movimentação
        sql_mov = """
            INSERT INTO public.eventos_movimentacoes (evento_id, tipo, valor, descricao, id_usuario)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(sql_mov, (evento_id, tipo, valor, descricao, id_usuario_logado))
        
        # 3. Atualiza o saldo na tabela principal de eventos
        # Se for Entrada soma, se for Saída subtrai
        operador = "+" if tipo == 'E' else "-"
        sql_saldo = f"""
            UPDATE public.eventos 
            SET saldo = COALESCE(saldo, 0) {operador} %s 
            WHERE id = %s
        """
        cursor.execute(sql_saldo, (valor, evento_id))
        
        conexao.commit()
    except Exception as e:
        conexao.rollback()
        raise e
    finally:
        cursor.close()
        conexao.close()


def buscar_extrato_evento(evento_id):
    """
    Retorna o histórico completo de entradas e saídas de um determinado evento.
    """
    conexao = conectar_banco()
    cursor = conexao.cursor()
    
    sql = """
        SELECT m.id, m.tipo, m.valor, m.descricao, 
               TO_CHAR(m.data_movimentacao, 'DD/MM/YYYY HH24:MI'),
               p.nome as feito_por
        FROM public.eventos_movimentacoes m
        LEFT JOIN public.pessoa p ON m.id_usuario = p.id
        WHERE m.evento_id = %s
        ORDER BY m.data_movimentacao DESC
    """
    try:
        cursor.execute(sql, (evento_id,))
        return cursor.fetchall()
    except Exception as e:
        print("Erro ao buscar extrato do evento:", e)
        return []
    finally:
        cursor.close()
        conexao.close()