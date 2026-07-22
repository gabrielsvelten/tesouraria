from flask import Blueprint, render_template_string, redirect, session, request
from layouts import gerar_layout
from contas import conectar_banco

bp_usuarios = Blueprint('usuarios_blueprint', __name__)

def obter_pessoas_sem_usuario():
    """Busca no banco as pessoas que não possuem conta de usuário cadastrada"""
    conexao = conectar_banco()
    cursor = conexao.cursor()
    # Busca pessoas que ainda não possuem registro na tabela usuario (usando id_pessoa)
    cursor.execute("""
        SELECT id, nome 
        FROM public.pessoa 
        WHERE id NOT IN (SELECT id_pessoa FROM public.usuario WHERE id_pessoa IS NOT NULL)
        ORDER BY nome ASC
    """)
    dados = cursor.fetchall()
    cursor.close()
    conexao.close()
    return dados


@bp_usuarios.route("/usuarios")
def pagina_usuarios():
    if "usuario_logado" not in session: 
        return redirect("/login")
    
    conexao = conectar_banco()
    cursor = conexao.cursor()
    
    # 1. Busca todos os usuários cadastrados no sistema
    cursor.execute("""
        SELECT u.id, p.nome, u.login, COALESCE(u.status, 'APROVADO') as status_user
        FROM public.usuario u
        INNER JOIN public.pessoa p ON p.id = u.id_pessoa
        ORDER BY u.id DESC
    """)
    usuarios = cursor.fetchall()
    cursor.close()
    conexao.close()
    
    # Monta as linhas da tabela de usuários
    linhas_tabela = ""
    for user in usuarios:
        u_id, p_nome, u_login, u_status = user[0], user[1], user[2], user[3]
        
        if u_status.upper() == 'APROVADO':
            badge = '<span style="background: #dcfce7; color: #15803d; padding: 4px 8px; border-radius: 4px; font-weight: bold; font-size: 12px;">🟢 Ativo</span>'
        elif u_status.upper() == 'RECUSADO':
            badge = '<span style="background: #fee2e2; color: #b91c1c; padding: 4px 8px; border-radius: 4px; font-weight: bold; font-size: 12px;">🔴 Recusado</span>'
        else:
            badge = '<span style="background: #fef3c7; color: #b45309; padding: 4px 8px; border-radius: 4px; font-weight: bold; font-size: 12px;">⏳ Pendente</span>'

        linhas_tabela += f"""
        <tr>
            <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;">{u_id}</td>
            <td style="padding: 10px; border-bottom: 1px solid #e2e8f0; font-weight: bold;">{p_nome}</td>
            <td style="padding: 10px; border-bottom: 1px solid #e2e8f0; font-family: monospace; color: #0284c7;">{u_login}</td>
            <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;">{badge}</td>
        </tr>
        """
        
    if not linhas_tabela:
        linhas_tabela = '<tr><td colspan="4" style="text-align: center; padding: 20px; color: #64748b;">Nenhum usuário cadastrado.</td></tr>'

    # 2. Busca pessoas sem usuário para preencher o <select> do formulário manual
    pessoas_sem_user = obter_pessoas_sem_usuario()
    opcoes_pessoas = ""
    for p in pessoas_sem_user:
        opcoes_pessoas += f'<option value="{p[0]}">{p[1]} (ID: {p[0]})</option>'
        
    conteudo = f"""
    <!-- FORMULÁRIO DE CADASTRO MANUAL (Apenas para admin logado) -->
    <div class="card" style="max-width: 900px; margin: 20px auto;">
        <h2>🔑 Vincular Conta de Usuário Manualmente</h2>
        <form action="/salvar_usuario" method="POST" class="form-group">
            <label style="font-size: 14px; font-weight: 500; color: #555;">Selecionar Pessoa Cadastrada:</label>
            <select name="pessoa_id" required style="width: 100%; padding: 8px; margin-bottom: 10px;">
                <option value="">-- Escolha uma pessoa da lista --</option>
                {opcoes_pessoas}
            </select>
            <input type="text" name="login" placeholder="Definir Nome de Usuário (ex: joao.silva)" required style="width: 100%; padding: 8px; margin-bottom: 10px;">
            <input type="password" name="senha" placeholder="Definir Senha de Acesso" required style="width: 100%; padding: 8px; margin-bottom: 10px;">
            <button type="submit" class="btn-salvar">🔹 Salvar e Ativar Usuário</button>
        </form>
    </div>

    <!-- LISTAGEM DE TODOS OS USUÁRIOS -->
    <div class="card" style="max-width: 900px; margin: 20px auto;">
        <h2>👥 Usuários Cadastrados no Sistema</h2>
        <table style="width: 100%; border-collapse: collapse; text-align: left;">
            <thead>
                <tr style="background-color: #f8fafc; border-bottom: 2px solid #e2e8f0;">
                    <th style="padding: 10px;">ID</th>
                    <th style="padding: 10px;">Nome da Pessoa</th>
                    <th style="padding: 10px;">Login / Usuário</th>
                    <th style="padding: 10px;">Status</th>
                </tr>
            </thead>
            <tbody>
                {linhas_tabela}
            </tbody>
        </table>
    </div>
    """
    return render_template_string(gerar_layout(conteudo, request.args.get("sucesso"), request.args.get("erro")))


@bp_usuarios.route("/salvar_usuario", methods=["POST"])
def salvar_usuario():
    if "usuario_logado" not in session: 
        return redirect("/login")
        
    pessoa_id = request.form.get("pessoa_id")
    login = request.form.get("login")
    senha = request.form.get("senha")
    
    try:
        conexao = conectar_banco()
        cursor = conexao.cursor()
        
        # Insere o usuário direto com status APROVADO e id_pessoa correto
        cursor.execute(
            "INSERT INTO public.usuario (login, senha, id_pessoa, status) VALUES (%s, %s, %s, 'APROVADO')",
            (login, senha, pessoa_id)
        )
        
        # Também garante que o status na tabela pessoa fique APROVADO
        cursor.execute(
            "UPDATE public.pessoa SET status = 'APROVADO' WHERE id = %s",
            (pessoa_id,)
        )
        
        conexao.commit()
        cursor.close()
        conexao.close()
        
        return redirect("/usuarios?sucesso=Usuário criado e ativado com sucesso!")
        
    except Exception as e:
        return redirect(f"/usuarios?erro=Erro ao salvar no banco: {str(e)}")