from flask import Blueprint, render_template_string, redirect, session, request
from layouts import gerar_layout
from contas import conectar_banco  # Função de conexão com o PostgreSQL

bp_pessoas = Blueprint('pessoas_blueprint', __name__)

@bp_pessoas.route("/pessoas", methods=["GET"])
def pagina_pessoas():
    if "usuario_logado" not in session: 
        return redirect("/login")

    # Parâmetros de busca
    campo_pesquisa = request.args.get("campo_pesquisa", "nome")
    palavra_chave = request.args.get("palavra_chave", "").strip()

    # Filtros do cabeçalho da tabela
    filtro_codigo = request.args.get("filtro_codigo", "").strip()
    filtro_nome = request.args.get("filtro_nome", "").strip()
    filtro_sexo = request.args.get("filtro_sexo", "").strip()
    filtro_data_nasc = request.args.get("filtro_data_nasc", "").strip()
    filtro_cpf = request.args.get("filtro_cpf", "").strip()

    pessoas = []
    erro_banco = None
    conn = None
    cursor = None

    try:
        conn = conectar_banco()
        cursor = conn.cursor()

        sql = """
            SELECT 
                id, 
                nome, 
                cpf
            FROM public.pessoa 
            WHERE 1=1
        """
        params = []

        if palavra_chave:
            if campo_pesquisa == "nome":
                sql += " AND nome ILIKE %s"
                params.append(f"%{palavra_chave}%")
            elif campo_pesquisa == "cpf":
                sql += " AND cpf ILIKE %s"
                params.append(f"%{palavra_chave}%")
            elif campo_pesquisa == "id":
                sql += " AND CAST(id AS TEXT) ILIKE %s"
                params.append(f"%{palavra_chave}%")

        if filtro_codigo:
            sql += " AND CAST(id AS TEXT) ILIKE %s"
            params.append(f"%{filtro_codigo}%")
        if filtro_nome:
            sql += " AND nome ILIKE %s"
            params.append(f"%{filtro_nome}%")
        if filtro_cpf:
            sql += " AND cpf ILIKE %s"
            params.append(f"%{filtro_cpf}%")

        sql += " ORDER BY id DESC"

        cursor.execute(sql, tuple(params))
        pessoas = cursor.fetchall()

    except Exception as e:
        erro_banco = str(e)
        print("❌ [ERRO BANCO PESSOAS]:", e)
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    # Montagem do HTML das linhas da tabela
    linhas_tabela = ""
    if erro_banco:
        linhas_tabela = f"""
        <tr>
            <td colspan="5" class="td-erro">
                ⚠️ Erro ao consultar banco de dados: {erro_banco}
            </td>
        </tr>
        """
    elif pessoas:
        for p in pessoas:
            p_id = p[0]
            p_nome = p[1] if len(p) > 1 and p[1] else ""
            p_cpf = p[2] if len(p) > 2 and p[2] else ""
            
            p_sexo = "-"
            p_data_nasc = "-"

            linhas_tabela += f"""
            <tr class="linha-dado">
                <td style="font-weight: bold; color: #475569;">{p_id}</td>
                <td style="font-weight: 500; color: #1e293b;">{p_nome}</td>
                <td style="color: #64748b;">{p_sexo}</td>
                <td style="color: #64748b;">{p_data_nasc}</td>
                <td>{p_cpf}</td>
            </tr>
            """
    else:
        linhas_tabela = """
        <tr>
            <td colspan="5" class="td-vazio">
                Nenhum registro encontrado
            </td>
        </tr>
        """

    conteudo = f"""
    <style>
        main, .container, .content, body {{
            max-width: 100% !important;
            width: 100% !important;
            padding: 0 !important;
            margin: 0 !important;
        }}

        .wrapper-ERP {{
            display: flex;
            gap: 15px;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            padding: 15px;
            box-sizing: border-box;
            width: 100%;
            background-color: #f4f6f9;
            min-height: calc(100vh - 60px);
        }}

        /* PAINEL LATERAL ESQUERDO */
        .painel-lateral {{
            width: 240px;
            min-width: 240px;
            background: #ffffff;
            border: 1px solid #dbe2ea;
            border-radius: 6px;
            padding: 16px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.03);
            box-sizing: border-box;
            height: fit-content;
        }}

        .painel-lateral label {{
            display: block;
            font-size: 11px;
            font-weight: 700;
            color: #4a5568;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 5px;
            margin-top: 14px;
        }}
        .painel-lateral label:first-child {{ margin-top: 0; }}

        .painel-lateral input, .painel-lateral select {{
            width: 100%;
            padding: 8px 10px;
            border: 1px solid #cbd5e1;
            border-radius: 4px;
            font-size: 13px;
            color: #1e293b;
            background-color: #f8fafc;
            box-sizing: border-box;
            transition: all 0.2s;
        }}
        .painel-lateral input:focus, .painel-lateral select:focus {{
            outline: none;
            border-color: #0284c7;
            background-color: #fff;
            box-shadow: 0 0 0 3px rgba(2, 132, 199, 0.15);
        }}

        .btn-pesquisar {{
            width: 100%;
            margin-top: 20px;
            background-color: #0284c7;
            color: white;
            border: none;
            padding: 10px;
            border-radius: 4px;
            font-size: 13px;
            font-weight: 600;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            box-shadow: 0 2px 4px rgba(2, 132, 199, 0.2);
            transition: background 0.2s;
        }}
        .btn-pesquisar:hover {{ background-color: #0369a1; }}

        /* ÁREA DIREITA (TABELA E AÇÕES) */
        .painel-tabela {{
            flex: 1;
            background: #ffffff;
            border: 1px solid #dbe2ea;
            border-radius: 6px;
            padding: 15px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.03);
            box-sizing: border-box;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }}

        .area-scroll-tabela {{
            overflow-x: auto;
            width: 100%;
        }}

        .tabela-erp {{
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
            table-layout: fixed;
        }}

        .tabela-erp th, 
        .tabela-erp td {{
            text-align: center !important;
            padding: 10px 8px;
            border-bottom: 1px solid #f1f5f9;
            color: #334155;
            word-wrap: break-word;
            vertical-align: middle;
        }}

        .tabela-erp th {{
            background-color: #f8fafc;
            color: #475569;
            font-weight: 600;
            border-bottom: 1px solid #e2e8f0;
            white-space: nowrap;
        }}

        .linha-dado:hover {{
            background-color: #f8fafc;
        }}

        .input-filtro-coluna {{
            width: 100%;
            padding: 5px 8px;
            border: 1px solid #cbd5e1;
            border-radius: 4px;
            font-size: 12px;
            box-sizing: border-box;
            background-color: #fff;
            text-align: center !important;
        }}
        .input-filtro-coluna:focus {{
            outline: none;
            border-color: #0284c7;
        }}

        /* BARRA DE BOTÕES ESTILO ERP */
        .rodape-acoes-erp {{
            margin-top: 20px;
            padding-top: 15px;
            border-top: 1px solid #e2e8f0;
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 10px;
            flex-wrap: wrap;
        }}

        .btn-erp {{
            border: none;
            color: white;
            padding: 8px 18px;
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
        }}
        .btn-erp:hover {{
            opacity: 0.9;
            transform: translateY(-1px);
        }}

        .btn-alterar-senha {{ background-color: #3b82f6; }}
        .btn-novo          {{ background-color: #1d4ed8; }}
        .btn-salvar        {{ background-color: #0d9488; }}
        .btn-cancelar      {{ background-color: #f59e0b; }}
        .btn-remover       {{ background-color: #ef4444; }}

        .td-vazio {{
            padding: 30px;
            text-align: center !important;
            color: #94a3b8;
            font-size: 13px;
            font-style: italic;
        }}
        .td-erro {{
            padding: 15px;
            text-align: center !important;
            color: #dc2626;
            background-color: #fef2f2;
            font-weight: bold;
        }}
    </style>

    <div class="wrapper-ERP">
        <!-- PAINEL LATERAL ESQUERDO DE PESQUISA -->
        <form method="GET" action="/pessoas" class="painel-lateral">
            <label>Campo de Pesquisa</label>
            <select name="campo_pesquisa">
                <option value="nome" {"selected" if campo_pesquisa == "nome" else ""}>Nome do Usuário</option>
                <option value="cpf" {"selected" if campo_pesquisa == "cpf" else ""}>CPF</option>
                <option value="id" {"selected" if campo_pesquisa == "id" else ""}>Código</option>
            </select>

            <label>Palavra Chave</label>
            <input type="text" name="palavra_chave" value="{palavra_chave}" placeholder="Digite para buscar...">

            <button type="submit" class="btn-pesquisar">
                🔍 Pesquisar
            </button>
        </form>

        <!-- PAINEL DIREITO DE DADOS -->
        <div class="painel-tabela">
            <div class="area-scroll-tabela">
                <form method="GET" action="/pessoas" id="formFiltrosTabela">
                    <table class="tabela-erp">
                        <colgroup>
                            <col style="width: 100px;">
                            <col style="width: auto;">
                            <col style="width: 100px;">
                            <col style="width: 140px;">
                            <col style="width: 160px;">
                        </colgroup>
                        <thead>
                            <tr>
                                <th>CÓDIGO </th>
                                <th>Nome </th>
                                <th>Sexo</th>
                                <th>Data Nascimento</th>
                                <th>CPF</th>
                            </tr>
                            <tr>
                                <th><input type="text" name="filtro_codigo" class="input-filtro-coluna" value="{filtro_codigo}" onchange="this.form.submit()"></th>
                                <th><input type="text" name="filtro_nome" class="input-filtro-coluna" value="{filtro_nome}" onchange="this.form.submit()"></th>
                                <th><input type="text" name="filtro_sexo" class="input-filtro-coluna" value="{filtro_sexo}" onchange="this.form.submit()"></th>
                                <th><input type="text" name="filtro_data_nasc" class="input-filtro-coluna" value="{filtro_data_nasc}" onchange="this.form.submit()"></th>
                                <th><input type="text" name="filtro_cpf" class="input-filtro-coluna" value="{filtro_cpf}" onchange="this.form.submit()"></th>
                            </tr>
                        </thead>
                        <tbody>
                            {linhas_tabela}
                        </tbody>
                    </table>
                </form>
            </div>

            <!-- BARRA DE BOTÕES ESTILO ERP -->
            <div class="rodape-acoes-erp">
                <a href="/pessoas/novo" class="btn-erp btn-novo">
                    + Novo
                </a>
                </button>
            </div>
        </div>
    </div>
    """
    return render_template_string(
        gerar_layout(conteudo, request.args.get("sucesso"), request.args.get("erro"))
    )