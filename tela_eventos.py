from flask import Blueprint, render_template_string, redirect, session, request, jsonify
from layouts import gerar_layout
from eventos import listar_eventos, cadastrar_evento, alternar_situacao_evento, registrar_movimentacao_evento, buscar_extrato_evento

# Definindo o Blueprint
bp_eventos = Blueprint('eventos_blueprint', __name__)

def renderizar_tela_eventos(situacao_filtro, titulo_pagina):
    if "usuario_logado" not in session: return redirect("/login")
    
    try:
        lista_de_eventos = listar_eventos(situacao_filtro)
    except Exception as e:
        print(f"Erro ao listar eventos ({situacao_filtro}) do banco:", e)
        lista_de_eventos = []
    
    cards_html = ""
    for ev in lista_de_eventos:
        id_evento, nome, data_evento, tipo_evento, empresa_id, situacao, id_usuario_logado, saldo = ev
        
        saldo_formatado = f"R$ {saldo:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if saldo is not None else "R$ 0,00"
        cor_saldo = "#27ae60" if (saldo or 0.0) >= 0 else "#c0392b"
        
        texto_situacao = "Ativa" if situacao == "A" else "Inativa"
        cor_situacao = "#27ae60" if situacao == "A" else "#7f8c8d"
        
        cards_html += f"""
        <div style="background: white; border: 1px solid #dee2e6; border-radius: 4px; padding: 20px; min-width: 320px; flex: 1 1 calc(33.333% - 20px); box-sizing: border-box; box-shadow: 0 1px 3px rgba(0,0,0,0.05); margin-bottom: 10px; position: relative;">
            <span style="position: absolute; top: 15px; right: 15px; font-size: 10px; font-weight: bold; background: {cor_situacao}15; color: {cor_situacao}; padding: 2px 6px; border-radius: 3px;">{texto_situacao}</span>
            
            <h4 style="margin: 0 0 12px 0; font-size: 14px; color: #495057; text-transform: uppercase; font-weight: bold; font-family: sans-serif;">{nome}</h4>
            <p style="margin: 0 0 4px 0; font-size: 11px; color: #6c757d;">Saldo atual do evento</p>
            <h3 style="margin: 0 0 18px 0; font-size: 22px; color: {cor_saldo}; font-weight: bold;">{saldo_formatado}</h3>
            
            <div style="display: flex; flex-wrap: wrap; gap: 6px;">
                <button onclick="window.abrirModalMovimentacao({id_evento}, 'E', '{nome}')" style="background: #2ecc71; color: white; border: none; padding: 6px 10px; font-size: 11px; font-weight: bold; border-radius: 3px; cursor: pointer;">🟢 Entrada</button>
                <button onclick="window.abrirModalMovimentacao({id_evento}, 'S', '{nome}')" style="background: #e74c3c; color: white; border: none; padding: 6px 10px; font-size: 11px; font-weight: bold; border-radius: 3px; cursor: pointer;">🔴 Saída</button>
                <button onclick="window.abrirModalExtrato({id_evento}, '{nome}')" style="background: #34495e; color: white; border: none; padding: 6px 10px; font-size: 11px; font-weight: bold; border-radius: 3px; cursor: pointer;">📄 Extrato</button>
                <a href="/alternar_situacao_evento/{id_evento}" style="background: #e2e3e5; color: #212529; border: none; padding: 6px 10px; font-size: 11px; font-weight: bold; border-radius: 3px; text-decoration: none; cursor: pointer;">⚙️ Status</a>
            </div>
        </div>
        """
        
    if not cards_html:
        cards_html = f'<p style="color: #6c757d; font-size: 14px; width: 100%; text-align: center; padding: 20px;">Nenhum evento registrado no momento.</p>'

    conteudo = f"""
    <h2 style="color: #1a2a3a; font-weight: 600; margin-bottom: 20px; border-bottom: 2px solid #eaeaea; padding-bottom: 10px;">📋 {titulo_pagina}</h2>
    
    <div style="display: flex; flex-wrap: wrap; gap: 15px; width: 100%; align-items: stretch; margin-top: 10px;">
        {cards_html}
    </div>

    <div style="text-align: center; margin-top: 30px; margin-bottom: 20px; width: 100%;">
        <button type="button" onclick="document.getElementById('modal_cadastro_evento').style.display = 'flex'" class="btn-salvar" style="background-color: #2980b9; padding: 12px 24px;">
            ➕ Cadastrar Novo Evento
        </button>
    </div>

    <!-- MODAL DE CADASTRO -->
    <div id="modal_cadastro_evento" style="display: none; position: fixed; z-index: 9999; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.5); align-items: center; justify-content: center;">
        <div class="card" style="width: 100%; max-width: 500px; margin: 0 20px; box-shadow: 0 5px 15px rgba(0,0,0,0.3); position: relative; background: white; padding: 25px; border-radius: 4px;">
            <span onclick="document.getElementById('modal_cadastro_evento').style.display = 'none'" style="position: absolute; right: 20px; top: 15px; font-size: 24px; cursor: pointer; color: #aaa; font-weight: bold;">&times;</span>
            <h2>🎉 Abrir Novo Evento</h2>
            <form action="/salvar_evento" method="POST" class="form-group">
                <input type="text" name="nome" placeholder="Nome do Evento / Secretaria" required style="width:100%; margin-bottom:10px; padding:10px; box-sizing:border-box;">
                <div style="position: relative; display: flex; align-items: center; margin-bottom:10px;">
                    <span style="position: absolute; left: 14px; color: #888; font-weight: bold; font-size: 14px;">R$</span>
                    <input type="text" id="saldo_ev_input" placeholder="0,00" required 
                           style="width: 100%; padding-left: 38px; padding-top: 11px; padding-bottom: 11px; border: 1px solid #ccd1d9; border-radius: 4px; font-size: 14px; box-sizing: border-box;">
                    <input type="hidden" name="saldo" id="saldo_ev_real">
                </div>
                <label style="font-size: 14px; font-weight: 500; color: #555;">Situação:</label>
                <select name="situacao" required style="width:100%; margin-bottom:15px; padding:10px;">
                    <option value="A">Ativa</option>
                    <option value="I">Inativa</option>
                </select>
                <button type="submit" class="btn-salvar" style="background-color: #2980b9; width:100%;">🔷 Salvar Cadastro</button>
            </form>
        </div>
    </div>

    <!-- MODAL DE MOVIMENTAÇÃO (ENTRADA/SAÍDA) -->
    <div id="modal_movimentacao_evento" style="display: none; position: fixed; z-index: 9999; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.5); align-items: center; justify-content: center;">
        <div class="card" style="width: 100%; max-width: 450px; margin: 0 20px; box-shadow: 0 5px 15px rgba(0,0,0,0.3); position: relative; background: white; padding: 25px; border-radius: 4px;">
            <span onclick="document.getElementById('modal_movimentacao_evento').style.display = 'none'" style="position: absolute; right: 20px; top: 15px; font-size: 24px; cursor: pointer; color: #aaa; font-weight: bold;">&times;</span>
            <h2 id="titulo_modal_mov">Lançamento</h2>
            <p id="subtitulo_modal_mov" style="color: #6c757d; font-size: 13px; margin-top:-10px; margin-bottom:15px;"></p>
            
            <form action="/lancar_movimentacao_evento" method="POST" class="form-group">
                <input type="hidden" name="evento_id" id="mov_evento_id">
                <input type="hidden" name="tipo" id="mov_tipo">
                
                <div style="position: relative; display: flex; align-items: center; margin-bottom:12px;">
                    <span style="position: absolute; left: 14px; color: #888; font-weight: bold; font-size: 14px;">R$</span>
                    <input type="text" id="valor_mov_input" placeholder="0,00" required 
                           style="width: 100%; padding-left: 38px; padding-top: 11px; padding-bottom: 11px; border: 1px solid #ccd1d9; border-radius: 4px; font-size: 14px; box-sizing: border-box;">
                    <input type="hidden" name="valor" id="valor_mov_real">
                </div>
                
                <input type="text" name="descricao" placeholder="Descrição / Motivo do lançamento" required style="width:100%; margin-bottom:15px; padding:10px; box-sizing:border-box; border: 1px solid #ccd1d9; border-radius:4px;">
                
                <button type="submit" id="btn_submit_mov" class="btn-salvar" style="width:100%;">Confirmar Lançamento</button>
            </form>
        </div>
    </div>

    <!-- MODAL DE EXTRATO EM DIALOG -->
    <div id="modal_extrato_evento" style="display: none; position: fixed; z-index: 9999; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.5); align-items: center; justify-content: center;">
        <div class="card" style="width: 100%; max-width: 600px; margin: 0 20px; box-shadow: 0 5px 15px rgba(0,0,0,0.3); position: relative; background: white; padding: 25px; border-radius: 4px; display: flex; flex-direction: column; max-height: 85vh;">
            <span onclick="document.getElementById('modal_extrato_evento').style.display = 'none'" style="position: absolute; right: 20px; top: 15px; font-size: 24px; cursor: pointer; color: #aaa; font-weight: bold;">&times;</span>
            <h2 style="margin: 0 0 5px 0;">📄 Extrato de Movimentações</h2>
            <p id="titulo_modal_extrato" style="color: #6c757d; font-size: 14px; margin: 0 0 15px 0; border-bottom: 1px solid #dee2e6; padding-bottom: 10px; font-weight: bold; text-transform: uppercase;"></p>
            
            <div id="conteudo_modal_extrato" style="overflow-y: auto; flex: 1; padding-right: 5px;">
                <p style="text-align: center; color: #888;">Carregando lançamentos...</p>
            </div>
        </div>
    </div>

    <script>
        window.abrirModalMovimentacao = function(id, tipo, nomeEvento) {{
            document.getElementById('mov_evento_id').value = id;
            document.getElementById('mov_tipo').value = tipo;
            document.getElementById('valor_mov_input').value = "";
            document.getElementById('valor_mov_real').value = "";
            
            const titulo = document.getElementById('titulo_modal_mov');
            const sub = document.getElementById('subtitulo_modal_mov');
            const btn = document.getElementById('btn_submit_mov');
            
            sub.innerText = "Evento: " + nomeEvento;
            
            if(tipo === 'E') {{
                titulo.innerHTML = "🟢 Registrar Entrada";
                btn.style.backgroundColor = "#2ecc71";
            }} else {{
                titulo.innerHTML = "🔴 Registrar Saída";
                btn.style.backgroundColor = "#e74c3c";
            }}
            
            document.getElementById('modal_movimentacao_evento').style.display = 'flex';
        }};

        window.abrirModalExtrato = function(id, nomeEvento) {{
            document.getElementById('titulo_modal_extrato').innerText = "Evento: " + nomeEvento;
            const container = document.getElementById('conteudo_modal_extrato');
            container.innerHTML = '<p style="text-align: center; color: #888; padding: 20px;">🔄 Buscando lançamentos...</p>';
            
            document.getElementById('modal_extrato_evento').style.display = 'flex';
            
            fetch('/api/extrato_evento/' + id)
                .then(response => response.text())
                .then(html => {{
                    container.innerHTML = html;
                }})
                .catch(err => {{
                    container.innerHTML = '<p style="text-align: center; color: #e74c3c; padding: 20px;">❌ Erro ao carregar o extrato.</p>';
                }});
        }};

        (function() {{
            const inputExibicao = document.getElementById('saldo_ev_input');
            const inputOculto = document.getElementById('saldo_ev_real');
            if (inputExibicao && inputOculto) {{
                inputExibicao.addEventListener('input', function(e) {{
                    let valor = e.target.value.replace(/\\D/g, "");
                    if (!valor) {{ inputExibicao.value = ""; inputOculto.value = ""; return; }}
                    let valorFloat = parseFloat(valor) / 100;
                    inputOculto.value = valorFloat.toFixed(2);
                    e.target.value = valorFloat.toLocaleString('pt-BR', {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});
                }});
            }}
            
            const inputMovExibicao = document.getElementById('valor_mov_input');
            const inputMovOculto = document.getElementById('valor_mov_real');
            if (inputMovExibicao && inputMovOculto) {{
                inputMovExibicao.addEventListener('input', function(e) {{
                    let valor = e.target.value.replace(/\\D/g, "");
                    if (!valor) {{ inputMovExibicao.value = ""; inputMovOculto.value = ""; return; }}
                    let valorFloat = parseFloat(valor) / 100;
                    inputMovOculto.value = valorFloat.toFixed(2);
                    e.target.value = valorFloat.toLocaleString('pt-BR', {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});
                }});
            }}
            
            window.addEventListener('click', function(event) {{
                if (event.target == document.getElementById('modal_cadastro_evento')) {{
                    document.getElementById('modal_cadastro_evento').style.display = 'none';
                }}
                if (event.target == document.getElementById('modal_movimentacao_evento')) {{
                    document.getElementById('modal_movimentacao_evento').style.display = 'none';
                }}
                if (event.target == document.getElementById('modal_extrato_evento')) {{
                    document.getElementById('modal_extrato_evento').style.display = 'none';
                }}
            }});
        }})();
    </script>
    """
    return conteudo

@bp_eventos.route("/eventos")
def pagina_eventos():
    return render_template_string(gerar_layout(renderizar_tela_eventos('A', 'Eventos Ativos'), request.args.get("sucesso"), request.args.get("erro")))

@bp_eventos.route("/eventos_inativos")
def pagina_eventos_inativos():
    return render_template_string(gerar_layout(renderizar_tela_eventos('I', 'Histórico de Eventos Inativos'), request.args.get("sucesso"), request.args.get("erro")))

@bp_eventos.route("/salvar_evento", methods=["POST"])
def salvar_evento():
    if "usuario_logado" not in session: return redirect("/login")
    
    nome = request.form.get("nome")
    saldo_raw = request.form.get("saldo")
    situacao = request.form.get("situacao", "A")
    
    # Busca prioritária para rastrear o ID do usuário real logado na Session
    id_usuario_logado = session.get("id_usuario") or session.get("id_persona") or session.get("id_pessoa") or session.get("id") or 1
    
    try:
        saldo_num = float(saldo_raw) if saldo_raw else 0.00
    except ValueError:
        saldo_num = 0.00

    try:
        cadastrar_evento(
            nome=nome,
            data_evento=None,
            tipo_evento=None,
            empresa_id=None,
            id_usuario_logado=id_usuario_logado,
            situacao=situacao,
            saldo=saldo_num
        )
        return redirect("/eventos?sucesso=Evento cadastrado com sucesso!")
    except Exception as e:
        print("Erro real cadastrado no banco:", e)
        return redirect("/eventos?erro=Erro interno ao salvar o evento no banco de dados.")

@bp_eventos.route("/alternar_situacao_evento/<int:id_evento>")
def salvar_evento_rota(id_evento):
    if "usuario_logado" not in session: return redirect("/login")
    try:
        alternar_situacao_evento(id_evento)
        return redirect("/eventos?sucesso=Situação do evento alterada com sucesso!")
    except Exception as e:
        print("Erro real capturado ao alternar status:", e)
        return redirect("/eventos?erro=Erro ao processar a mudança de situação do evento.")
    
@bp_eventos.route("/lancar_movimentacao_evento", methods=["POST"])
def lancar_movimentacao_evento():
    if "usuario_logado" not in session: return redirect("/login")
    
    evento_id = request.form.get("evento_id")
    tipo = request.form.get("tipo")
    valor_raw = request.form.get("valor")
    descricao = request.form.get("descricao")
    
    # Busca prioritária para rastrear o ID do usuário real logado na Session
    id_usuario_logado = session.get("id_usuario") or session.get("id_persona") or session.get("id_pessoa") or session.get("id") or 1
    
    try:
        valor_num = float(valor_raw) if valor_raw else 0.00
        if valor_num <= 0:
            return redirect("/eventos?erro=O valor do lançamento deve ser maior que zero.")
            
        registrar_movimentacao_evento(evento_id, tipo, valor_num, descricao, id_usuario_logado)
        texto_sucesso = "Entrada registrada com sucesso!" if tipo == 'E' else "Saída registrada com sucesso!"
        return redirect(f"/eventos?sucesso={texto_sucesso}")
    except Exception as e:
        print("Erro ao lançar movimentação:", e)
        return redirect("/eventos?erro=Erro interno ao processar lançamento.")

@bp_eventos.route("/api/extrato_evento/<int:evento_id>")
def extrato_evento_api(evento_id):
    if "usuario_logado" not in session: return "<p>Sessão expirada.</p>", 401
    
    try:
        historico = buscar_extrato_evento(evento_id)
    except Exception as e:
        print("Erro ao buscar extrato para API:", e)
        historico = []
    
    cards_movimentacoes = ""
    for mov in historico:
        id_mov, tipo, valor, descricao, data, feito_por = mov
        
        valor_formatado = f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        sinal = "+" if tipo == 'E' else "-"
        cor_tipo = "#27ae60" if tipo == 'E' else "#c0392b"
        label_tipo = "🟢 Entrada" if tipo == 'E' else "🔴 Saída"
        
        # Garante exibição amigável caso o nome venha nulo do banco
        nome_usuario_exibicao = feito_por if feito_por else "Sistema / Não identificado"
        
        cards_movimentacoes += f"""
        <div style="background: white; border: 1px solid #dee2e6; border-radius: 4px; padding: 12px 15px; box-sizing: border-box; box-shadow: 0 1px 2px rgba(0,0,0,0.05); margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; gap: 10px; width: 100%;">
            <div style="flex: 1; min-width: 150px;">
                <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
                    <span style="font-size: 11px; font-weight: bold; background: {cor_tipo}15; color: {cor_tipo}; padding: 1px 5px; border-radius: 3px;">{label_tipo}</span>
                    <span style="font-size: 11px; color: #7f8c8d;">{data}</span>
                </div>
                <h4 style="margin: 0; font-size: 13px; color: #495057; font-family: sans-serif; font-weight: 500;">{descricao}</h4>
                <p style="margin: 2px 0 0 0; font-size: 10px; color: #95a5a6;">Por: {nome_usuario_exibicao}</p>
            </div>
            <div style="text-align: right; min-width: 100px;">
                <h3 style="margin: 0; font-size: 16px; color: {cor_tipo}; font-weight: bold;">{sinal} {valor_formatado}</h3>
            </div>
        </div>
        """
        
    if not cards_movimentacoes:
        cards_movimentacoes = f'<p style="color: #6c757d; font-size: 14px; width: 100%; text-align: center; padding: 30px 0;">Nenhum lançamento encontrado para este evento.</p>'
        
    return cards_movimentacoes