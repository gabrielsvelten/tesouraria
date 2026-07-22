from flask import Blueprint, request, redirect, render_template_string
from contas import conectar_banco  # Altere para o seu módulo de conexão com o PostgreSQL

bp_admin = Blueprint('admin_aprovacao', __name__)

# Definimos uma chave de acesso para proteger a tela pública
CHAVE_MESTRA_ADMIN = "Admin1234"  # Troque pela sua senha secreta de preferência

@bp_admin.route("/admin/solicitacoes", methods=["GET", "POST"])
def listar_solicitacoes():
    # Captura a chave enviada via formulário (POST) ou mantida na URL (GET)
    chave_informada = request.form.get("senha_acesso") or request.args.get("chave")
    
    # Se a chave não estiver correta, exibe a tela de bloqueio pedindo a senha
    if chave_informada != CHAVE_MESTRA_ADMIN:
        return """
        <div style="max-width: 400px; margin: 100px auto; font-family: sans-serif; text-align: center; border: 1px solid #cbd5e1; padding: 20px; border-radius: 8px;">
            <h3>🔒 Área Restrita - Admin</h3>
            <p style="color: #64748b;">Informe a chave secreta para gerenciar as solicitações:</p>
            <form method="POST" action="/admin/solicitacoes">
                <input type="password" name="senha_acesso" placeholder="Digite a chave secreta" required 
                       style="padding: 10px; width: 80%; margin-bottom: 15px; border: 1px solid #ccc; border-radius: 4px;">
                <br>
                <button type="submit" style="padding: 10px 20px; background: #0284c7; color: white; border: none; cursor: pointer; border-radius: 4px; font-weight: bold;">
                    Entrar
                </button>
            </form>
        </div>
        """

    # Se a chave estiver correta, busca os cadastros PENDENTES no banco
    conn = conectar_banco()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, nome, cpf 
        FROM public.pessoa 
        WHERE UPPER(status) = 'PENDENTE' 
        ORDER BY id DESC
    """)
    solicitacoes = cursor.fetchall()
    cursor.close()
    conn.close()

    # Monta as linhas da tabela
    linhas = ""
    for item in solicitacoes:
        p_id, p_nome, p_cpf = item[0], item[1], item[2]
        linhas += f"""
        <tr>
            <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;">{p_id}</td>
            <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;">{p_nome}</td>
            <td style="padding: 10px; border-bottom: 1px solid #e2e8f0;">{p_cpf or '-'}</td>
            <td style="padding: 10px; border-bottom: 1px solid #e2e8f0; text-align: center;">
                <a href="/admin/aprovar/{p_id}?chave={CHAVE_MESTRA_ADMIN}" 
                   style="background-color: #16a34a; color: white; padding: 6px 12px; text-decoration: none; border-radius: 4px; margin-right: 5px; font-size: 14px;">
                    🟢 Aprovar
                </a>
                <a href="/admin/recusar/{p_id}?chave={CHAVE_MESTRA_ADMIN}" 
                   style="background-color: #dc2626; color: white; padding: 6px 12px; text-decoration: none; border-radius: 4px; font-size: 14px;"
                   onclick="return confirm('Tem certeza que deseja recusar este cadastro?');">
                    🔴 Recusar
                </a>
            </td>
        </tr>
        """

    if not linhas:
        linhas = '<tr><td colspan="4" style="text-align: center; padding: 20px; color: #64748b;">Nenhuma solicitação pendente no momento.</td></tr>'

    # Layout simples e limpo da gestão de solicitações
    return f"""
    <div style="max-width: 900px; margin: 40px auto; font-family: sans-serif;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
            <h2>🔔 Solicitações de Cadastro Pendentes</h2>
            <span style="background: #e0f2fe; color: #0369a1; padding: 6px 12px; border-radius: 20px; font-weight: bold; font-size: 14px;">
                Pendentes: {len(solicitacoes)}
            </span>
        </div>

        <table style="width: 100%; border-collapse: collapse; background: #fff; box-shadow: 0 1px 3px rgba(0,0,0,0.1); border-radius: 6px; overflow: hidden;">
            <thead>
                <tr style="background-color: #f8fafc; text-align: left; border-bottom: 2px solid #e2e8f0;">
                    <th style="padding: 12px;">ID</th>
                    <th style="padding: 12px;">Nome</th>
                    <th style="padding: 12px;">CPF</th>
                    <th style="padding: 12px; text-align: center;">Ações</th>
                </tr>
            </thead>
            <tbody>
                {linhas}
            </tbody>
        </table>
    </div>
    """


@bp_admin.route("/admin/aprovar/<int:id_pessoa>")
def aprovar_solicitacao(id_pessoa):
    chave = request.args.get("chave")
    if chave != CHAVE_MESTRA_ADMIN:
        return "Acesso Negado", 403

    conn = conectar_banco()
    cursor = conn.cursor()
    cursor.execute("UPDATE public.pessoa SET status = 'APROVADO' WHERE id = %s", (id_pessoa,))
    conn.commit()
    cursor.close()
    conn.close()

    return redirect(f"/admin/solicitacoes?chave={CHAVE_MESTRA_ADMIN}")


@bp_admin.route("/admin/recusar/<int:id_pessoa>")
def recusar_solicitacao(id_pessoa):
    chave = request.args.get("chave")
    if chave != CHAVE_MESTRA_ADMIN:
        return "Acesso Negado", 403

    conn = conectar_banco()
    cursor = conn.cursor()
    # Aqui alteramos para RECUSADO. Caso prefira apagar o registro, use DELETE.
    cursor.execute("UPDATE public.pessoa SET status = 'RECUSADO' WHERE id = %s", (id_pessoa,))
    conn.commit()
    cursor.close()
    conn.close()

    return redirect(f"/admin/solicitacoes?chave={CHAVE_MESTRA_ADMIN}")