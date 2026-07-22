from flask import Blueprint, render_template_string, redirect, session, request
from layouts import gerar_layout
from contas import conectar_banco

bp_cadastro_pessoa = Blueprint('cadastro_pessoa_blueprint', __name__)

# Rota para exibir o formulário de cadastro
@bp_cadastro_pessoa.route("/pessoas/novo", methods=["GET"])
def pagina_cadastro_pessoa():
    if "usuario_logado" not in session:
        return redirect("/login")

    conteudo = """
    <style>
        .container-cadastro {
            max-width: 850px;
            margin: 30px auto;
            background: #ffffff;
            border: 1px solid #dbe2ea;
            border-radius: 8px;
            padding: 24px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }

        .titulo-cadastro {
            font-size: 18px;
            font-weight: 700;
            color: #0284c7;
            margin-top: 0;
            margin-bottom: 20px;
            border-bottom: 2px solid #f1f5f9;
            padding-bottom: 10px;
        }

        /* SEÇÃO PARA EMPILHAR OS BLOCOS */
        .secao-form {
            margin-bottom: 25px;
        }

        .subtitulo-secao {
            font-size: 15px;
            font-weight: 700;
            color: #0284c7;
            margin-bottom: 15px;
            border-bottom: 1px solid #e2e8f0;
            padding-bottom: 6px;
        }

        /* GRID PARA OS CAMPOS DENTRO DE CADA SEÇÃO */
        .form-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 16px;
        }

        .form-group {
            display: flex;
            flex-direction: column;
            gap: 6px;
        }

        .form-group.full-width {
            grid-column: span 2;
        }

        .form-group label {
            font-size: 11px;
            font-weight: 700;
            color: #475569;
            text-transform: uppercase;
        }

        .form-group input, .form-group select {
            padding: 10px;
            border: 1px solid #cbd5e1;
            border-radius: 4px;
            font-size: 13px;
            color: #1e293b;
            background-color: #f8fafc;
            box-sizing: border-box;
            transition: all 0.2s;
        }

        .form-group input:focus, .form-group select:focus {
            outline: none;
            border-color: #0284c7;
            background-color: #fff;
            box-shadow: 0 0 0 3px rgba(2, 132, 199, 0.15);
        }

        /* BARRA DE BOTÕES ERP NO RODAPÉ */
        .rodape-acoes-erp {
            margin-top: 25px;
            padding-top: 15px;
            border-top: 1px solid #e2e8f0;
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 10px;
        }

        .btn-erp {
            border: none;
            color: white;
            padding: 9px 20px;
            border-radius: 8px;
            font-size: 13px;
            font-weight: 600;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 8px;
            text-decoration: none;
            transition: opacity 0.2s, transform 0.1s;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .btn-erp:hover {
            opacity: 0.9;
            transform: translateY(-1px);
        }

        .btn-salvar { background-color: #0d9488; }
        .btn-cancelar { background-color: #f59e0b; }
    </style>

    <div class="container-cadastro">
        <h2 class="titulo-cadastro">👤 Cadastro</h2>

        <form action="/salvar_pessoa" method="POST">
            
            <!-- SEÇÃO 1: DADOS PESSOAIS -->
            <div class="secao-form">
                <h3 class="subtitulo-secao">Dados Pessoais</h3>
                <div class="form-grid">
                    <div class="form-group full-width">
                        <label>Nome Completo:*</label>
                        <input type="text" name="nome" placeholder="Digite o nome completo" required>
                    </div>

                    <div class="form-group">
                        <label>CPF:</label>
                        <input type="text" name="cpf" placeholder="000.000.000-00">
                    </div>
    
                    <div class="form-group">
                        <label>Data de Nascimento:</label>
                        <input type="text" name="cpf" placeholder="DD/MM/AAAA">
                    </div>
                </div>
            </div>

            <!-- SEÇÃO 2: ENDEREÇO / CONTATOS (AGORA ABAIXO) -->
            <div class="secao-form">
                <h3 class="subtitulo-secao">Endereço / Contatos</h3>
                <div class="form-grid">
                    <div class="form-group full-width">
                        <label>Endereço:*</label>
                        <input type="text" name="endereco" placeholder="Digite o endereço completo">
                    </div>

                    <div class="form-group">
                        <label>Telefone:</label>
                        <input type="text" name="telefone" placeholder="(00) 00000-0000">
                    </div>
                </div>
            </div>

            <!-- BARRA DE AÇÕES -->
            <div class="rodape-acoes-erp">
                <button type="submit" class="btn-erp btn-salvar">
                    💾 Salvar
                </button>
                <a href="/pessoas" class="btn-erp btn-cancelar">
                    ✖ Cancelar
                </a>
            </div>
        </form>
    </div>
    """
    return render_template_string(
        gerar_layout(conteudo, request.args.get("sucesso"), request.args.get("erro"))
    )


# Rota que processa o salvamento no PostgreSQL
@bp_cadastro_pessoa.route("/salvar_pessoa", methods=["POST"])
def salvar_pessoa():
    if "usuario_logado" not in session:
        return redirect("/login")

    nome = request.form.get("nome")
    cpf = request.form.get("cpf")
    telefone = request.form.get("telefone")
    endereco = request.form.get("endereco")

    conn = conectar_banco()
    cursor = conn.cursor()

    try:
        sql = """
            INSERT INTO public.pessoa (nome, cpf, telefone, endereco)
            VALUES (%s, %s, %s, %s);
        """
        cursor.execute(sql, (nome, cpf, telefone, endereco))
        conn.commit()

        # Redireciona para a listagem com mensagem de sucesso
        return redirect("/pessoas?sucesso=Pessoa+cadastrada+com+sucesso!")

    except Exception as e:
        conn.rollback()
        return redirect(f"/pessoas/novo?erro=Erro+ao+cadastrar:+{str(e)}")

    finally:
        cursor.close()
        conn.close()