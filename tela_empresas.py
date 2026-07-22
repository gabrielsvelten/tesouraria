from flask import Blueprint, render_template_string, redirect, session, request, flash
from layouts import gerar_layout
from contas import conectar_banco  

bp_empresas = Blueprint('empresas_blueprint', __name__)

@bp_empresas.route("/empresas")
def pagina_empresas():
    if "usuario_logado" not in session: return redirect("/login")
    
    conteudo = """
    <div class="card">
        <h2>🏢 Cadastrar Empresa</h2>
        <form action="/salvar_empresa" method="POST" class="form-group">
            <input type="text" name="descricao" placeholder="Descrição/Nome da Empresa" required>
            <input type="text" name="cnpj" placeholder="CNPJ" required>
            <button type="submit" class="btn-salvar">🔹 Salvar Empresa</button>
        </form>
    </div>
    """
    return render_template_string(gerar_layout(conteudo, request.args.get("sucesso"), request.args.get("erro")))
