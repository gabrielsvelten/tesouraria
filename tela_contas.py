from flask import Blueprint, render_template_string, redirect, session, request, jsonify
from layouts import gerar_layout
from contas import conectar_banco, listar_contas  # Adicionado listar_contas aqui

bp_contas = Blueprint('contas_blueprint', __name__)

# Função fictícia ou importada para alternar situação
def alternar_situacao_conta(id_conta):
    try:
        conexao = conectar_banco()
        cursor_local = conexao.cursor()
        # Busca a situação atual para inverter
        cursor_local.execute("SELECT situacao FROM public.contas WHERE id = %s", (id_conta,))
        res = cursor_local.fetchone()
        if res:
            nova_situacao = 'I' if res[0] == 'A' else 'A'
            cursor_local.execute("UPDATE public.contas SET situacao = %s WHERE id = %s", (nova_situacao, id_conta))
            conexao.commit()
        cursor_local.close()
        conexao.close()
    except Exception as e:
        print("Erro ao alternar situação no banco:", e)
        raise e

def renderizar_tela_contas(situacao_filtro, titulo_pagina):
    if "usuario_logado" not in session: return redirect("/login")
    
    try:
        lista_de_contas = listar_contas(situacao_filtro)
    except Exception as e:
        print(f"Erro ao listar contas ({situacao_filtro}) do banco:", e)
        lista_de_contas = []
    
    cards_html = ""
    for c in lista_de_contas:
        id_conta, nome_conta, saldo, situacao = c[0], c[1], c[2], c[3]
        data_criacao = c[4] if len(c) > 4 and c[4] else "Não informada"
        criado_por = c[5] if len(c) > 5 and c[5] else "Sistema"
        
        saldo_formatado = f"R$ {saldo:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        cor_saldo = "#0056b3" if saldo > 0 else "#ff0000"
        
        texto_situacao = "Ativa" if situacao == "A" else "Inativa"
        cor_situacao = "#27ae60" if situacao == "A" else "#7f8c8d"
        
        if situacao == "I":
            btn_entrada_attr = "disabled"
            btn_entrada_style = "background: #e2e3e5; color: #858796; cursor: not-allowed;"
            btn_saida_attr = "disabled"
            btn_saida_style = "background: #e2e3e5; color: #858796; cursor: not-allowed;"
        else:
            btn_entrada_attr = ""
            btn_entrada_style = "background: #f8cbad; color: #212529; cursor: pointer;"
            btn_saida_attr = ""
            btn_saida_style = "background: #c6e0b4; color: #212529; cursor: pointer;"
        
        cards_html += f"""
        <div style="background: white; border: 1px solid #dee2e6; border-radius: 4px; padding: 20px; min-width: 320px; flex: 1 1 calc(33.333% - 20px); box-sizing: border-box; box-shadow: 0 1px 3px rgba(0,0,0,0.05); margin-bottom: 10px; position: relative;">
            <span style="position: absolute; top: 15px; right: 15px; font-size: 10px; font-weight: bold; background: {cor_situacao}15; color: {cor_situacao}; padding: 2px 6px; border-radius: 3px;">{texto_situacao}</span>
            
            <h4 style="margin: 0 0 12px 0; font-size: 14px; color: #495057; text-transform: uppercase; font-weight: bold; font-family: sans-serif;">{nome_conta}</h4>
            <p style="margin: 0 0 4px 0; font-size: 11px; color: #6c757d;">Saldo disponível</p>
            <h3 id="saldo_card_{id_conta}" data-valor-real="{saldo}" style="margin: 0 0 18px 0; font-size: 22px; color: {cor_saldo}; font-weight: bold;">{saldo_formatado}</h3>
            
            <div style="display: flex; flex-wrap: wrap; gap: 6px;">
                <button type="button" {btn_entrada_attr} onclick="abrirModalEntrada('{id_conta}', '{nome_conta}')" style="border: none; padding: 6px 10px; font-size: 11px; font-weight: bold; border-radius: 3px; {btn_entrada_style}">
                    📥 Entradas
                </button>
                <button type="button" {btn_saida_attr} onclick="abrirModalSaida('{id_conta}', '{nome_conta}')" style="border: none; padding: 6px 10px; font-size: 11px; font-weight: bold; border-radius: 3px; {btn_saida_style}">
                    📤 Saídas
                </button>
                <button type="button" onclick="abrirModalExtrato('{id_conta}', '{nome_conta}')" style="background: #b4c6e7; border: none; padding: 6px 10px; font-size: 11px; font-weight: bold; color: #212529; border-radius: 3px; cursor: pointer;">
                    📄 Extrato
                </button>
                <button type="button" onclick="abrirModalAcoes('{id_conta}', '{nome_conta}', '{situacao}', '{saldo_formatado}', '{data_criacao}', '{criado_por}')" style="background: #e2e3e5; border: none; padding: 6px 10px; font-size: 11px; font-weight: bold; color: #212529; border-radius: 3px; cursor: pointer;">
                    ⚙️ Ações
                </button>
            </div>
        </div>
        """
        
    if not cards_html:
        cards_html = f'<p style="color: #6c757d; font-size: 14px; width: 100%; text-align: center; padding: 20px;">Nenhuma conta cadastrada no momento.</p>'

    conteudo = f"""
    <h2 style="color: #1a2a3a; font-weight: 600; margin-bottom: 20px; border-bottom: 2px solid #eaeaea; padding-bottom: 10px;">📋 {titulo_pagina}</h2>
    
    <div style="display: flex; flex-wrap: wrap; gap: 15px; width: 100%; align-items: stretch; margin-top: 10px;">
        {cards_html}
    </div>

    <div style="text-align: center; margin-top: 30px; margin-bottom: 20px; width: 100%;">
        <button type="button" onclick="abrirModalCadastro()" class="btn-salvar" style="background-color: #2980b9; padding: 12px 24px;">
            ➕ Cadastrar Nova Conta
        </button>
    </div>

    <div id="modal_cadastro" style="display: none; position: fixed; z-index: 9999; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.5); align-items: center; justify-content: center;">
        <div class="card" style="width: 100%; max-width: 500px; margin: 0 20px; box-shadow: 0 5px 15px rgba(0,0,0,0.3); position: relative;">
            <span onclick="fecharModalCadastro()" style="position: absolute; right: 20px; top: 15px; font-size: 24px; cursor: pointer; color: #aaa; font-weight: bold;">&times;</span>
            <h2>💳 Cadastrar Conta Bancária</h2>
            <form action="/salvar_conta" method="POST" class="form-group">
                <input type="text" name="nome" placeholder="Nome da Conta / Secretaria" required>
                <div style="position: relative; display: flex; align-items: center;">
                    <span style="position: absolute; left: 14px; color: #888; font-weight: bold; font-size: 14px;">R$</span>
                    <input type="text" id="saldo_input" placeholder="0,00" required 
                           style="width: 100%; padding-left: 38px; padding-top: 11px; padding-bottom: 11px; border: 1px solid #ccd1d9; border-radius: 4px; font-size: 14px; box-sizing: border-box;">
                    <input type="hidden" name="saldo" id="saldo_real">
                </div>
                <label style="font-size: 14px; font-weight: 500; color: #555;">Situação da Conta:</label>
                <select name="situacao" required>
                    <option value="A">Ativa</option>
                    <option value="I">Inativa</option>
                </select>
                <button type="submit" class="btn-salvar" style="background-color: #2980b9; margin-top: 10px;">🔷 Salvar Conta</button>
            </form>
        </div>
    </div>

    <div id="modal_entrada" style="display: none; position: fixed; z-index: 9999; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.5); align-items: center; justify-content: center;">
        <div class="card" style="width: 100%; max-width: 500px; margin: 0 20px; box-shadow: 0 5px 15px rgba(0,0,0,0.3); position: relative;">
            <span onclick="fecharModalEntrada()" style="position: absolute; right: 20px; top: 15px; font-size: 24px; cursor: pointer; color: #aaa; font-weight: bold;">&times;</span>
            <h2>📥 Registrar Entrada de Valor</h2>
            <h3 id="entrada_nome_conta" style="color: #2980b9; border: none; padding: 0; margin-bottom: 20px;">📍 Conta</h3>
            <form action="/salvar_entrada" method="POST" class="form-group">
                <input type="hidden" name="conta_id" id="entrada_conta_id">
                <label style="font-size: 14px; font-weight: 500; color: #555;">Descrição da Entrada:</label>
                <input type="text" name="descricao" placeholder="Ex: Recebimento de Mensalidade, Aporte, etc." required>
                <label style="font-size: 14px; font-weight: 500; color: #555;">Valor da Entrada:</label>
                <div style="position: relative; display: flex; align-items: center;">
                    <span style="position: absolute; left: 14px; color: #888; font-weight: bold; font-size: 14px;">R$</span>
                    <input type="text" id="valor_entrada_input" placeholder="0,00" required 
                           style="width: 100%; padding-left: 38px; padding-top: 11px; padding-bottom: 11px; border: 1px solid #ccd1d9; border-radius: 4px; font-size: 14px; box-sizing: border-box;">
                    <input type="hidden" name="valor" id="valor_entrada_real">
                </div>
                <button type="submit" class="btn-salvar" style="background-color: #2980b9; margin-top: 15px;">🔷 Confirmar Entrada</button>
            </form>
        </div>
    </div>

    <div id="modal_saida" style="display: none; position: fixed; z-index: 9999; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.5); align-items: center; justify-content: center;">
        <div class="card" style="width: 100%; max-width: 500px; margin: 0 20px; box-shadow: 0 5px 15px rgba(0,0,0,0.3); position: relative;">
            <span onclick="fecharModalSaida()" style="position: absolute; right: 20px; top: 15px; font-size: 24px; cursor: pointer; color: #aaa; font-weight: bold;">&times;</span>
            <h2>📤 Registrar Saída / Retirada</h2>
            <h3 id="saida_nome_conta" style="color: #c0392b; border: none; padding: 0; margin-bottom: 20px;">📍 Conta</h3>
            <form action="/salvar_saida" method="POST" class="form-group">
                <input type="hidden" name="conta_id" id="saida_conta_id">
                <label style="font-size: 14px; font-weight: 500; color: #555;">Descrição da Saída:</label>
                <input type="text" name="descricao" placeholder="Ex: Pagamento de Fornecedor, Luz, Internet, etc." required>
                <label style="font-size: 14px; font-weight: 500; color: #555;">Valor da Saída:</label>
                <div style="position: relative; display: flex; align-items: center;">
                    <span style="position: absolute; left: 14px; color: #888; font-weight: bold; font-size: 14px;">R$</span>
                    <input type="text" id="valor_saida_input" placeholder="0,00" required 
                           style="width: 100%; padding-left: 38px; padding-top: 11px; padding-bottom: 11px; border: 1px solid #ccd1d9; border-radius: 4px; font-size: 14px; box-sizing: border-box;">
                    <input type="hidden" name="valor" id="valor_saida_real">
                </div>
                <button type="submit" class="btn-salvar" style="background-color: #2980b9; margin-top: 15px;">🔷 Confirmar Saída</button>
            </form>
        </div>
    </div>

    <div id="modal_extrato" style="display: none; position: fixed; z-index: 9999; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.5); align-items: center; justify-content: center;">
        <div class="card" style="width: 100%; max-width: 700px; margin: 0 20px; box-shadow: 0 5px 15px rgba(0,0,0,0.3); position: relative; max-height: 80vh; overflow-y: auto;">
            <span onclick="fecharModalExtrato()" style="position: absolute; right: 20px; top: 15px; font-size: 24px; cursor: pointer; color: #aaa; font-weight: bold;">&times;</span>
            <h2>📄 Extrato de Movimentações</h2>
            <h3 id="extrato_nome_conta" style="color: #7f8c8d; border: none; padding: 0; margin-bottom: 15px;">📍 Conta</h3>
            
            <div style="display: flex; flex-wrap: wrap; gap: 8px; background: #f8f9fa; padding: 8px 12px; border-radius: 4px; margin-bottom: 15px; align-items: center;">
                <input type="hidden" id="extrato_id_atual">
                
                <div style="display: flex; align-items: center; gap: 4px;">
                    <label style="font-size: 11px; font-weight: bold; color: #555;">Início:</label>
                    <input type="date" id="filtro_data_inicio" style="max-width: 115px; padding: 4px 6px; border: 1px solid #ccc; border-radius: 4px; font-size: 12px; height: 28px; box-sizing: border-box;">
                </div>
                
                <div style="display: flex; align-items: center; gap: 4px;">
                    <label style="font-size: 11px; font-weight: bold; color: #555;">Fim:</label>
                    <input type="date" id="filtro_data_fim" style="max-width: 115px; padding: 4px 6px; border: 1px solid #ccc; border-radius: 4px; font-size: 12px; height: 28px; box-sizing: border-box;">
                </div>
                
                <div style="display: flex; gap: 4px; margin-left: auto;">
                    <button type="button" onclick="carregarDadosExtrato()" style="background: #2980b9; color: white; border: none; padding: 0 12px; font-size: 11px; font-weight: bold; border-radius: 4px; cursor: pointer; height: 28px;">
                        🔍 Filtrar
                    </button>
                    <button type="button" onclick="limparFiltrosExtrato()" style="background: #e2e3e5; color: #212529; border: none; padding: 0 12px; font-size: 11px; font-weight: bold; border-radius: 4px; cursor: pointer; height: 28px;">
                        Limpar
                    </button>
                </div>
            </div>
            
            <div style="overflow-x: auto;">
                <table style="width: 100%; border-collapse: collapse; font-family: sans-serif; font-size: 13px;">
                    <thead>
                        <tr style="background-color: #f8f9fa; border-bottom: 2px solid #dee2e6; text-align: left;">
                            <th style="padding: 10px;">Data</th>
                            <th style="padding: 10px;">Descrição</th>
                            <th style="padding: 10px; text-align: center;">Tipo</th>
                            <th style="padding: 10px; text-align: right;">Valor</th>
                        </tr>
                    </thead>
                    <tbody id="tabela_extrato_corpo">
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <div id="modal_acoes" style="display: none; position: fixed; z-index: 9999; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.5); align-items: center; justify-content: center;">
        <div class="card" style="width: 100%; max-width: 400px; margin: 0 20px; box-shadow: 0 5px 15px rgba(0,0,0,0.3); position: relative; padding: 25px;">
            <span onclick="fecharModalAcoes()" style="position: absolute; right: 20px; top: 15px; font-size: 24px; cursor: pointer; color: #aaa; font-weight: bold;">&times;</span>
            <h2 style="margin-bottom: 5px;">⚙️ Painel de Ações</h2>
            <h3 id="acoes_nome_conta" style="color: #495057; border: none; padding: 0; margin-bottom: 20px; font-size: 15px;">Conta</h3>
            
            <div style="display: flex; flex-direction: column; gap: 12px; margin-top: 10px;">
                <button type="button" onclick="verDetalhesConta()" style="background: #2980b9; color: white; border: none; padding: 12px; font-size: 14px; font-weight: bold; border-radius: 4px; cursor: pointer; display: flex; align-items: center; justify-content: center; gap: 8px;">
                    📁 Detalhes da Conta
                </button>
                
                <button type="button" id="btn_status_acao" onclick="executarAlternarStatus()" style="width: 100%; color: white; border: none; padding: 12px; font-size: 14px; font-weight: bold; border-radius: 4px; cursor: pointer; display: flex; align-items: center; justify-content: center; gap: 8px;">
                    Alterar Status
                </button>
            </div>
        </div>
    </div>

    <div id="modal_detalhes" style="display: none; position: fixed; z-index: 10000; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.6); align-items: center; justify-content: center;">
        <div class="card" style="width: 100%; max-width: 450px; margin: 0 20px; box-shadow: 0 5px 15px rgba(0,0,0,0.4); position: relative; padding: 25px;">
            <span onclick="fecharModalDetalhes()" style="position: absolute; right: 20px; top: 15px; font-size: 24px; cursor: pointer; color: #aaa; font-weight: bold;">&times;</span>
            <h2>📋 Ficha Cadastral da Conta</h2>
            <hr style="border: 0; border-top: 1px solid #eee; margin: 15px 0;">
            
            <div style="display: flex; flex-direction: column; gap: 12px; font-family: sans-serif; font-size: 14px;">
                <div><strong style="color: #555;">ID de Registro:</strong> <span id="detalhe_id" style="color: #222;"></span></div>
                <div><strong style="color: #555;">Nome / Secretaria:</strong> <span id="detalhe_nome" style="color: #222; font-weight: bold;"></span></div>
                <div><strong style="color: #555;">Saldo em Caixa:</strong> <span id="detalhe_saldo" style="color: #0056b3; font-weight: bold;"></span></div>
                <div><strong style="color: #555;">Status Atual:</strong> <span id="detalhe_status"></span></div>
                <div><strong style="color: #555;">Data de Criação:</strong> <span id="detalhe_data_criacao" style="color: #222;"></span></div>
                <div><strong style="color: #555;">Cadastrado Por:</strong> <span id="detalhe_criado_por" style="color: #222; font-weight: 500;"></span></div>
            </div>
            
            <button type="button" onclick="fecharModalDetalhes()" style="width: 100%; background: #e2e3e5; color: #212529; border: none; padding: 10px; font-size: 13px; font-weight: bold; border-radius: 4px; cursor: pointer; margin-top: 20px;">
                Fechar Detalhes
            </button>
        </div>
    </div>

    <script>
        function abrirModalCadastro() {{ document.getElementById('modal_cadastro').style.display = 'flex'; }}
        function fecharModalCadastro() {{ document.getElementById('modal_cadastro').style.display = 'none'; }}

        function abrirModalEntrada(id, nome) {{
            document.getElementById('entrada_conta_id').value = id;
            document.getElementById('entrada_nome_conta').innerText = "📍 " + nome;
            document.getElementById('modal_entrada').style.display = 'flex';
        }}
        function fecharModalEntrada() {{ document.getElementById('modal_entrada').style.display = 'none'; }}

        function abrirModalSaida(id, nome) {{
            document.getElementById('saida_conta_id').value = id;
            document.getElementById('saida_nome_conta').innerText = "📍 " + nome;
            document.getElementById('modal_saida').style.display = 'flex';
        }}
        function fecharModalSaida() {{ document.getElementById('modal_saida').style.display = 'none'; }}

        let dadosContaAtiva = {{}};
        let idContaSelecionadaParaStatus = null;

        function abrirModalAcoes(id, nome, situacao, saldoFormatado, dataCriacao, criadoPor) {{
            dadosContaAtiva = {{ 
                id: id, 
                nome: nome, 
                situacao: situacao, 
                saldoFormatado: saldoFormatado,
                dataCriacao: dataCriacao,
                criadoPor: criadoPor
            }};
            idContaSelecionadaParaStatus = id;
            document.getElementById('acoes_nome_conta').innerText = "📍 " + nome;
            
            const btnStatus = document.getElementById('btn_status_acao');
            if(situacao === 'A') {{
                btnStatus.style.background = '#c0392b';
                btnStatus.innerHTML = '⚠️ Inativar Conta';
            }} else {{
                btnStatus.style.background = '#27ae60';
                btnStatus.innerHTML = '✅ Ativar Conta';
            }}
            
            document.getElementById('modal_acoes').style.display = 'flex';
        }}
        function fecharModalAcoes() {{ document.getElementById('modal_acoes').style.display = 'none'; }}

        function executarAlternarStatus() {{
            if(idContaSelecionadaParaStatus) {{
                window.location.href = "/alternar_situacao/" + idContaSelecionadaParaStatus;
            }}
        }}

        function verDetalhesConta() {{
            document.getElementById('detalhe_id').innerText = dadosContaAtiva.id;
            document.getElementById('detalhe_nome').innerText = dadosContaAtiva.nome;
            document.getElementById('detalhe_saldo').innerText = dadosContaAtiva.saldoFormatado;
            document.getElementById('detalhe_data_criacao').innerText = dadosContaAtiva.dataCriacao;
            document.getElementById('detalhe_criado_por').innerText = dadosContaAtiva.criadoPor;
            
            const statusLabel = document.getElementById('detalhe_status');
            if(dadosContaAtiva.situacao === 'A') {{
                statusLabel.innerText = "ATIVA";
                statusLabel.style.color = "#27ae60";
                statusLabel.style.fontWeight = "bold";
            }} else {{
                statusLabel.innerText = "INATIVA";
                statusLabel.style.color = "#c0392b";
                statusLabel.style.fontWeight = "bold";
            }}
            
            document.getElementById('modal_detalhes').style.display = 'flex';
        }}
        function fecharModalDetalhes() {{ document.getElementById('modal_detalhes').style.display = 'none'; }}

        function abrirModalExtrato(id, nome) {{
            document.getElementById('extrato_nome_conta').innerText = "📍 " + nome;
            document.getElementById('extrato_id_atual').value = id;
            
            const hoje = new Date();
            const trintaDiasAtras = new Date();
            trintaDiasAtras.setDate(hoje.getDate() - 30);
            
            const formatarData = (data) => data.toISOString().split('T')[0];
            
            document.getElementById('filtro_data_inicio').value = formatarData(trintaDiasAtras);
            document.getElementById('filtro_data_fim').value = formatarData(hoje);
            
            carregarDadosExtrato();
            document.getElementById('modal_extrato').style.display = 'flex';
        }}

        function carregarDadosExtrato() {{
            const id = document.getElementById('extrato_id_atual').value;
            const dataInicio = document.getElementById('filtro_data_inicio').value;
            const dataFim = document.getElementById('filtro_data_fim').value;
            const tabelaCorpo = document.getElementById('tabela_extrato_corpo');
            
            tabelaCorpo.innerHTML = '<tr><td colspan="4" style="text-align:center; padding:20px; color:#aaa;">Carregando histórico...</td></tr>';
            
            const elementoSaldoCard = document.getElementById('saldo_card_' + id);
            const saldoAtualTotal = elementoSaldoCard ? parseFloat(elementoSaldoCard.getAttribute('data-valor-real')) || 0 : 0;
            
            let url = '/obter_extrato/' + id;
            let params = [];
            if (dataInicio) params.push('data_inicio=' + dataInicio);
            if (dataFim) params.push('data_fim=' + dataFim);
            if (params.length > 0) url += '?' + params.join('&');

            fetch(url)
                .then(response => response.json())
                .then(dados => {{
                    tabelaCorpo.innerHTML = "";
                    
                    if(!dados || dados.length === 0) {{
                        tabelaCorpo.innerHTML = '<tr><td colspan="4" style="text-align:center; padding:20px; color:#999;">Nenhuma movimentação encontrada neste período.</td></tr>';
                        return;
                    }}
                    
                    function converterParaDataJS(stringData) {{
                        if(!stringData) return new Date(0);
                        let partes = stringData.split(' ')[0].split('/');
                        return new Date(partes[2], partes[1] - 1, partes[0]);
                    }}

                    dados.sort((a, b) => converterParaDataJS(a.data) - converterParaDataJS(b.data));

                    let impactoTotalExtrato = 0;
                    dados.forEach(mov => {{
                        let valorFloat = parseFloat(mov.valor) || 0;
                        if (mov.tipo === 'E') {{
                            impactoTotalExtrato += valorFloat;
                        }} else {{
                            impactoTotalExtrato -= valorFloat;
                        }}
                    }});
                    
                    let saldoAcumulado = saldoAtualTotal - impactoTotalExtrato;
                    let dataAnterior = null;

                    dados.forEach(mov => {{
                        let diaFormatado = mov.data.split(' ')[0];
                        
                        if (diaFormatado !== dataAnterior) {{
                            let linhaDia = '<tr style="background-color: #f1f3f5; font-weight: bold;">' +
                                '<td colspan="4" style="padding: 8px 10px; color: #2c3e50; font-size: 13px; border-bottom: 1px solid #dbe2e8;">' +
                                    '⌛ Dia ' + diaFormatado +
                                '</td>' +
                            '</tr>';
                            tabelaCorpo.innerHTML += linhaDia;
                            dataAnterior = diaFormatado;
                        }}

                        let corTipo = mov.tipo === 'E' ? '#27ae60' : '#c0392b';
                        let sinal = mov.tipo === 'E' ? '+' : '-';
                        let labelTipo = mov.tipo === 'E' ? 'Entrada' : 'Saída';
                        let valorFloat = parseFloat(mov.valor) || 0;
                        let valorFormatado = valorFloat.toLocaleString('pt-BR', {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});
                        
                        if (mov.tipo === 'E') {{
                            saldoAcumulado += valorFloat;
                        }} else {{
                            saldoAcumulado -= valorFloat;
                        }}

                        let linha = '<tr style="border-bottom: 1px solid #eee;">' +
                            '<td style="padding: 10px; color:#aaa; font-size: 11px;">#</td>' +
                            '<td style="padding: 10px; font-weight:500;">' + mov.descricao + '</td>' +
                            '<td style="padding: 10px; text-align: center;"><span style="background:' + corTipo + '15; color:' + corTipo + '; padding:3px 8px; border-radius:3px; font-size:11px; font-weight:bold;">' + labelTipo + '</span></td>' +
                            '<td style="padding: 10px; text-align: right; font-weight: bold; color: ' + corTipo + '">' + sinal + ' R$ ' + valorFormatado + '</td>' +
                        '</tr>';
                        
                        tabelaCorpo.innerHTML += linha;

                        let indexMov = dados.indexOf(mov);
                        let proximaMov = dados[indexMov + 1];
                        let proximoDiaFormatado = proximaMov ? proximaMov.data.split(' ')[0] : null;

                        if (diaFormatado !== proximoDiaFormatado) {{
                            let corSaldoDia = saldoAcumulado >= 0 ? '#2980b9' : '#c0392b';
                            let valorSaldoFormatado = saldoAcumulado.toLocaleString('pt-BR', {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});

                            let linhaSaldoDia = '<tr style="background-color: #fafbfc; border-bottom: 2px solid #dee2e6;">' +
                                '<td></td>' +
                                '<td colspan="2" style="padding: 8px 10px; text-align: right; font-weight: bold; color: #7f8c8d; font-size: 12px;">Saldo ao final do dia:</td>' +
                                '<td style="padding: 8px 10px; text-align: right; font-weight: bold; color: ' + corSaldoDia + '; font-size: 13px;">R$ ' + valorSaldoFormatado + '</td>' +
                            '</tr>';
                            tabelaCorpo.innerHTML += linhaSaldoDia;
                        }}
                    }});
                }})
                .catch(erro => {{
                    console.error("Erro ao carregar o extrato:", erro);
                    tabelaCorpo.innerHTML = '<tr><td colspan="4" style="text-align:center; padding:20px; color:#c0392b;">Erro ao carregar dados do extrato.</td></tr>';
                }});
        }}

        function limparFiltrosExtrato() {{
            document.getElementById('filtro_data_inicio').value = "";
            document.getElementById('filtro_data_fim').value = "";
            carregarDadosExtrato();
        }}

        function fecharModalExtrato() {{ 
            document.getElementById('modal_extrato').style.display = 'none'; 
        }}

        window.onclick = function(event) {{
            if (event.target == document.getElementById('modal_cadastro')) fecharModalCadastro();
            if (event.target == document.getElementById('modal_entrada')) fecharModalEntrada();
            if (event.target == document.getElementById('modal_saida')) fecharModalSaida();
            if (event.target == document.getElementById('modal_extrato')) fecharModalExtrato();
            if (event.target == document.getElementById('modal_acoes')) fecharModalAcoes();
            if (event.target == document.getElementById('modal_detalhes')) fecharModalDetalhes();
        }}

        function aplicarMascara(idExibicao, idOculto) {{
            const inputExibicao = document.getElementById(idExibicao);
            const inputOculto = document.getElementById(idOculto);
            if (inputExibicao && inputOculto) {{
                inputExibicao.addEventListener('input', function(e) {{
                    let valor = e.target.value.replace(/\D/g, "");
                    if (!valor) {{ inputExibicao.value = ""; inputOculto.value = ""; return; }}
                    let valorFloat = parseFloat(valor) / 100;
                    inputOculto.value = valorFloat.toFixed(2);
                    e.target.value = valorFloat.toLocaleString('pt-BR', {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});
                }});
            }}
        }}
        aplicarMascara('saldo_input', 'saldo_real');
        aplicarMascara('valor_entrada_input', 'valor_entrada_real');
        aplicarMascara('valor_saida_input', 'valor_saida_real');
    </script>
    """
    return conteudo

@bp_contas.route("/contas")
def pagina_contas():
    return render_template_string(gerar_layout(renderizar_tela_contas('A', 'Contas Ativas'), request.args.get("sucesso"), request.args.get("erro")))

@bp_contas.route("/contas_inativas")
def pagina_contas_inativas():
    return render_template_string(gerar_layout(renderizar_tela_contas('I', 'Contas Inativas'), request.args.get("sucesso"), request.args.get("erro")))

@bp_contas.route("/alternar_situacao/<int:id_conta>", methods=["GET", "POST"])
def rota_alternar_situacao(id_conta):
    if "usuario_logado" not in session: 
        return redirect("/login")
    try:
        alternar_situacao_conta(id_conta)
        return redirect("/contas?sucesso=Situação da conta atualizada com sucesso!")
    except Exception as e:
        print("Erro ao alternar situação:", e)
        return redirect("/contas?erro=Não foi possível alterar a situação da conta.")

# --- 7. TELA DE ENTRADAS ---
@bp_contas.route("/entradas")
def pagina_entradas():
    if "usuario_logado" not in session: return redirect("/login")
    conta_id = request.args.get("conta_id")
    nome_conta = "Conta Selecionada"
    if conta_id:
        try:
            conexao = conectar_banco()
            cursor_local = conexao.cursor()
            cursor_local.execute("SELECT nome FROM public.contas WHERE id = %s", (conta_id,))
            resultado = cursor_local.fetchone()
            if resultado:
                nome_conta = resultado[0]
            cursor_local.close()
            conexao.close()
        except Exception as e:
            print("Erro ao buscar nome da conta:", e)

    conteudo = f"""
    <div class="card">
        <h2>📥 Registrar Entrada</h2>
        <h3 style="color: #2980b9; border: none; padding: 0; margin-bottom: 20px;">
            💳 Conta: {nome_conta}
        </h3>
        
        <form action="/salvar_entrada" method="POST" class="form-group">
            <input type="hidden" name="conta_id" value="{conta_id}">
            
            <label style="font-size: 14px; font-weight: 500; color: #555;">Descrição da Entrada:</label>
            <input type="text" name="descricao" placeholder="Ex: Recebimento de Mensalidade, Aporte, etc." required>
            
            <label style="font-size: 14px; font-weight: 500; color: #555;">Valor da Entrada:</label>
            <div style="position: relative; display: flex; align-items: center;">
                <span style="position: absolute; left: 14px; color: #888; font-weight: bold; font-size: 14px;">R$</span>
                <input type="text" id="valor_input" placeholder="0,00" required 
                       style="width: 100%; padding-left: 38px; padding-top: 11px; padding-bottom: 11px; border: 1px solid #ccd1d9; border-radius: 4px; font-size: 14px; box-sizing: border-box;">
                <input type="hidden" name="valor" id="valor_real">
            </div>
            
            <button type="submit" class="btn-salvar" style="background-color: #2980b9;">✨ Confirmar Entrada</button>
            <a href="/contas" style="text-align: center; color: #7f8c8d; text-decoration: none; font-size: 14px; margin-top: 10px;">Voltar para Contas</a>
        </form>
    </div>

    <script>
        (function() {{
            const inputExibicao = document.getElementById('valor_input');
            const inputOculto = document.getElementById('valor_real');

            if (inputExibicao && inputOculto) {{
                inputExibicao.addEventListener('input', function(e) {{
                    let valor = e.target.value.replace(/\D/g, "");
                    if (!valor) {{
                        inputExibicao.value = "";
                        inputOculto.value = "";
                        return;
                    }}
                    let valorFloat = parseFloat(valor) / 100;
                    inputOculto.value = valorFloat.toFixed(2);
                    e.target.value = valorFloat.toLocaleString('pt-BR', {{
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2
                    }});
                }});
            }}
        }})();
    </script>
    """
    return render_template_string(gerar_layout(conteudo, request.args.get("sucesso"), request.args.get("erro")))

@bp_contas.route("/salvar_conta", methods=["POST"])
def salvar_conta():
    if "usuario_logado" not in session: 
        return redirect("/login")
        
    nome = request.form.get("nome")
    saldo_texto = request.form.get("saldo")  
    situacao = request.form.get("situacao", "A")
    
    # Captura a chave exata definida no login
    usuario_id = session.get("id_pessoa")
    
    try:
        saldo_float = float(saldo_texto) if saldo_texto else 0.0
        
        conexao = conectar_banco()
        cursor_local = conexao.cursor()
        
        # Insere mapeando o 'criado_por_id' perfeitamente
        cursor_local.execute(
            """
            INSERT INTO public.contas (nome, saldo, situacao, criado_por_id) 
            VALUES (%s, %s, %s, %s)
            """,
            (nome, saldo_float, situacao, usuario_id)
        )
        
        conexao.commit()
        cursor_local.close()
        conexao.close()
        
        return redirect("/contas?sucesso=Conta bancária cadastrada com sucesso!")
    except Exception as e:
        print("Erro ao salvar conta:", e)
        return redirect("/contas?erro=Não foi possível cadastrar a conta bancária.")
    
@bp_contas.route("/salvar_entrada", methods=["POST"])
def salvar_entrada():
    if "usuario_logado" not in session: return redirect("/login")
    conta_id = request.form.get("conta_id")
    descricao = request.form.get("descricao")
    valor_texto = request.form.get("valor")
    
    try:
        valor_float = float(valor_texto) if valor_texto else 0.0
        conexao = conectar_banco()
        cursor_local = conexao.cursor()
        cursor_local.execute(
            "INSERT INTO public.movimentacoes (conta_id, tipo, descricao, valor) VALUES (%s, 'E', %s, %s)",
            (conta_id, descricao, valor_float)
        )
        cursor_local.execute(
            "UPDATE public.contas SET saldo = saldo + %s WHERE id = %s",
            (valor_float, conta_id)
        )
        conexao.commit()
        cursor_local.close()
        conexao.close()
        return redirect("/contas?sucesso=Entrada cadastrada com sucesso!")
    except Exception as e:
        print("Erro ao salvar entrada:", e)
        return redirect("/contas?erro=Não foi possível registrar a entrada.")

@bp_contas.route("/salvar_saida", methods=["POST"])
def salvar_saida():
    if "usuario_logado" not in session: return redirect("/login")
    conta_id = request.form.get("conta_id")
    descricao = request.form.get("descricao")
    valor_texto = request.form.get("valor")
    
    try:
        valor_float = float(valor_texto) if valor_texto else 0.0
        conexao = conectar_banco()
        cursor_local = conexao.cursor()
        cursor_local.execute(
            "INSERT INTO public.movimentacoes (conta_id, tipo, descricao, valor) VALUES (%s, 'S', %s, %s)",
            (conta_id, descricao, valor_float)
        )
        cursor_local.execute(
            "UPDATE public.contas SET saldo = saldo - %s WHERE id = %s",
            (valor_float, conta_id)
        )
        conexao.commit()
        cursor_local.close()
        conexao.close()
        return redirect("/contas?sucesso=Saída registrada com sucesso!")
    except Exception as e:
        print("Erro ao salvar saída:", e)
        return redirect("/contas?erro=Não foi possível registrar a saída.")

@bp_contas.route("/obter_extrato/<int:conta_id>")
def obter_extrato(conta_id):
    if "usuario_logado" not in session: return jsonify({"erro": "Não autorizado"}), 401
    data_inicio = request.args.get("data_inicio")
    data_fim = request.args.get("data_fim")
    
    try:
        conexao = conectar_banco()
        cursor_local = conexao.cursor()
        sql = """
            SELECT TO_CHAR(data_movimentacao, 'DD/MM/YYYY HH24:MI'), tipo, descricao, valor 
            FROM public.movimentacoes 
            WHERE conta_id = %s
        """
        parametros = [conta_id]
        if data_inicio:
            sql += " AND data_movimentacao >= %s"
            parametros.append(f"{data_inicio} 00:00:00")
        if data_fim:
            sql += " AND data_movimentacao <= %s"
            parametros.append(f"{data_fim} 23:59:59")
        sql += " ORDER BY data_movimentacao ASC"
        
        cursor_local.execute(sql, tuple(parametros))
        movimentacoes = cursor_local.fetchall()
        cursor_local.close()
        conexao.close()
        
        lista_mov = []
        for m in movimentacoes:
            lista_mov.append({
                "data": m[0],
                "tipo": m[1],
                "descricao": m[2],
                "valor": float(m[3])
            })
        return jsonify(lista_mov)
    except Exception as e:
        print("Erro interno no Python ao obter extrato:", e)
        return jsonify({"erro": str(e)}), 500