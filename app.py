from flask import Flask, render_template_string, redirect, session, request, jsonify
from pessoas import cadastrar_pessoa_simples, listar_pessoas_sem_usuario
from empresas import vincular_usuario_a_pessoa, listar_usuarios_sistema, verificar_login, cadastrar_empresa
from contas import cadastrar_conta, listar_contas, alternar_situacao_conta
from eventos import listar_eventos, cadastrar_evento, alternar_situacao_evento
from layouts import gerar_layout
from tela_login import bp_login
from tela_inicio import bp_inicio
from tela_pessoas import bp_pessoas
from tela_usuarios import bp_usuarios
from tela_empresas import bp_empresas
from tela_contas import bp_contas
from tela_eventos import bp_eventos
from tela_cadastro_pessoa import bp_cadastro_pessoa
from tela_admin_aprovacao import bp_admin

app = Flask(__name__)
app.secret_key = "chave_secreta_para_seguranca_do_sistema"

app.register_blueprint(bp_login)
app.register_blueprint(bp_inicio)
app.register_blueprint(bp_pessoas)
app.register_blueprint(bp_usuarios)
app.register_blueprint(bp_empresas)
app.register_blueprint(bp_contas)
app.register_blueprint(bp_eventos)
app.register_blueprint(bp_cadastro_pessoa)
app.register_blueprint(bp_admin)

@app.route("/salvar_pessoa", methods=["POST"])
def salvar_pessoa():
    if "usuario_logado" not in session: return redirect("/login")
    nome = request.form.get("nome")
    cpf = request.form.get("cpf")
    telefone = request.form.get("telefone")
    cadastrar_pessoa_simples(nome, cpf, telefone)
    return redirect("/pessoas?sucesso=Pessoa cadastrada!")

@app.route("/salvar_usuario", methods=["POST"])
def salvar_usuario():
    if "usuario_logado" not in session: return redirect("/login")
    pessoa_id = request.form.get("pessoa_id")
    login_user = request.form.get("login")
    senha = request.form.get("senha")
    if vincular_usuario_a_pessoa(login_user, senha, pessoa_id): 
        return redirect("/usuarios?sucesso=Usuário cadastrado com sucesso!")
    else:
        return redirect("/usuarios?erro=Não foi possível vincular o usuário.")

@app.route("/salvar_empresa", methods=["POST"])
def salvar_empresa():
    if "usuario_logado" not in session: return redirect("/login")
    descricao = request.form.get("descricao")
    cnpj_sujo = request.form.get("cnpj")
    cnpj = "".join(caractere for caractere in cnpj_sujo if caractere.isdigit())
    try:
        cadastrar_empresa(descricao, cnpj)
        return redirect("/empresas?sucesso=Empresa registrada!")
    except Exception as e:
        print("Erro ao salvar empresa:", e)
        return redirect("/empresas?erro=Erro ao processar empresa.")

if __name__ == "__main__":
    app.run(debug=True)

