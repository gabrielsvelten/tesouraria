from flask import Blueprint, render_template_string, redirect, session, request
from empresas import verificar_login  # Importa a validação que você já possui

# Criamos o Blueprint para o fluxo de login e logout
bp_login = Blueprint('login_blueprint', __name__)

@bp_login.route("/login")
def login():
    erro = request.args.get("erro")
    msg_erro = '<p style="color: #e74c3c; font-weight: bold; margin-bottom: 15px; font-size: 14px;">❌ Usuário ou senha incorretos!</p>' if erro else ""

    html = f"""
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta charset="UTF-8">
        <title>Login</title>
    </head>
    <body style="font-family: sans-serif; background-color: #f4f6f9; display: flex; align-items: center; justify-content: center; height: 100vh; margin: 0;">
        <div style="background: white; padding: 40px; border-radius: 8px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); width: 320px; text-align: center;">
            <h2 style="color: #1a2a3a; margin-top: 0; margin-bottom: 20px; font-size: 22px;">Acesso ao Sistema 🔒</h2>
            {msg_erro}
            <form action="/validar_login" method="POST" style="display: flex; flex-direction: column; gap: 15px;">
                <input type="text" name="login" placeholder="Nome de Usuário" required style="padding: 12px; border: 1px solid #ccd1d9; border-radius: 4px; box-sizing: border-box;">
                <input type="password" name="senha" placeholder="Sua Senha" required style="padding: 12px; border: 1px solid #ccd1d9; border-radius: 4px; box-sizing: border-box;">
                <button type="submit" style="padding: 12px; background-color: #2980b9; color: white; border: none; border-radius: 4px; font-weight: bold; cursor: pointer; font-size: 16px;">Entrar</button>
            </form>
        </div>
    </body>
    </html>
    """
    return render_template_string(html)

@bp_login.route("/validar_login", methods=["POST"])
def validar_login():
    login_user = request.form.get("login")
    senha = request.form.get("senha")
    
    if verificar_login(login_user, senha):
        session["usuario_logado"] = login_user
        
        conexao = None
        cursor_local = None
        try:
            from contas import conectar_banco
            conexao = conectar_banco()
            cursor_local = conexao.cursor()
            
            # INNER JOIN AJUSTADO: u.id_pessoa agora aponta para p.id
            cursor_local.execute(
                """
                SELECT p.id, p.nome 
                FROM public.usuario u
                INNER JOIN public.pessoa p ON u.id_pessoa = p.id
                WHERE u.login = %s
                """, 
                (login_user,)
            )
            resultado = cursor_local.fetchone()
            
            if resultado:
                session["id_pessoa"] = resultado[0]    # Pega o ID da pessoa para o salvar_conta usar
                session["nome_persona"] = resultado[1]  # Nome da pessoa vinculada
                
        except Exception as e:
            print("Erro ao buscar ID e Nome do usuário logado:", e)
        finally:
            if cursor_local:
                cursor_local.close()
            if conexao:
                conexao.close()
            
        return redirect("/")
    else:
        return redirect("/login?erro=1")
    
@bp_login.route("/sair")
def sair():
    session.clear()  # Limpa toda a sessão (usuario_logado, id_pessoa, nome_persona) de uma vez só
    return redirect("/login")