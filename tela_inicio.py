from flask import Blueprint, render_template_string, redirect, session, request
from layouts import gerar_layout

bp_inicio = Blueprint('inicio_blueprint', __name__)

def obter_dados_dashboard():
    contas_nomes = []
    contas_saldos = []
    total_entradas = 0.0
    total_saidas = 0.0
    
    try:
        from contas import conectar_banco
        conexao = conectar_banco()
        cursor_local = conexao.cursor()
        
        # 1. Busca saldos das contas ativas
        cursor_local.execute("SELECT nome, saldo FROM public.contas WHERE situacao = 'A' ORDER BY nome ASC")
        for linha in cursor_local.fetchall():
            contas_nomes.append(linha[0])
            contas_saldos.append(float(linha[1]))
            
        # 2. Busca o acumulado total de entradas e saídas
        cursor_local.execute("SELECT tipo, SUM(valor) FROM public.movimentacoes GROUP BY tipo")
        for linha in cursor_local.fetchall():
            if linha[0] == 'E':
                total_entradas = float(linha[1])
            elif linha[0] == 'S':
                total_saidas = float(linha[1])
                
        cursor_local.close()
        conexao.close()
    except Exception as e:
        print("Erro ao coletar dados para o dashboard:", e)
        
    return {
        "contas_nomes": contas_nomes,
        "contas_saldos": contas_saldos,
        "total_entradas": total_entradas,
        "total_saidas": total_saidas
    }

# --- 2. PÁGINA INICIAL (COM GRÁFICOS) ---
@bp_inicio.route("/")
def index():
    if "usuario_logado" not in session: 
        return redirect("/login")
    
    # Coleta os dados reais do banco
    dados = obter_dados_dashboard()
    
    conteudo = f"""
    <div class="card" style="text-align: center; padding: 25px 20px; margin-bottom: 20px;">
        <h2 style="border: none; margin-bottom: 5px;">👋 Olá, {session.get('nome_persona', session.get('usuario_logado', ''))}! Bem-vindo ao Painel</h2>
        <p style="color: #666; font-size: 15px; margin: 0;">
            Abaixo você confere o resumo financeiro atualizado em tempo real.
        </p>
    </div>

    <div class="grid-graficos">
        
        <div class="col-grafico">
            <h3 style="font-size: 16px; margin-bottom: 15px; text-align: center; color: #495057;">📊 Saldos Atuais por Conta</h3>
            <div style="position: relative; height: 260px; width: 100%;">
                <canvas id="chartSaldos"></canvas>
            </div>
        </div>

        <div class="col-grafico">
            <h3 style="font-size: 16px; margin-bottom: 15px; text-align: center; color: #495057;">🍩 Proporção Total: Entradas vs Saídas</h3>
            <div style="position: relative; height: 260px; width: 100%; display: flex; justify-content: center;">
                <canvas id="chartMovimentacoes" style="max-width: 260px;"></canvas>
            </div>
        </div>

    </div>

    <script>
        // Dados vindos do Python
        const nomesContas = {dados['contas_nomes']};
        const saldosContas = {dados['contas_saldos']};
        const totalEntradas = {dados['total_entradas']};
        const totalSaidas = {dados['total_saidas']};

        // --- Configuração do Gráfico de Barras (Saldos) ---
        const ctxSaldos = document.getElementById('chartSaldos').getContext('2d');
        new Chart(ctxSaldos, {{
            type: 'bar',
            data: {{
                labels: nomesContas.length ? nomesContas : ["Nenhuma conta cadastrada"],
                datasets: [{{
                    label: 'Saldo disponível (R$)',
                    data: saldosContas.length ? saldosContas : [0],
                    backgroundColor: '#2980b9',
                    borderColor: '#21618c',
                    borderWidth: 1,
                    borderRadius: 4
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                scales: {{
                    y: {{
                        beginAtZero: true
                    }}
                }},
                plugins: {{
                    legend: {{ display: false }}
                }}
            }}
        }});

        // --- Configuração do Gráfico de Rosca (Movimentações) ---
        const ctxMov = document.getElementById('chartMovimentacoes').getContext('2d');
        new Chart(ctxMov, {{
            type: 'doughnut',
            data: {{
                labels: ['Total Entradas', 'Total Saídas'],
                datasets: [{{
                    data: [totalEntradas, totalSaidas],
                    backgroundColor: ['#27ae60', '#c0392b'],
                    borderWidth: 2
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{
                        position: 'bottom',
                        labels: {{ boxWidth: 12, padding: 15 }}
                    }}
                }}
            }}
        }});
    </script>
    """
    return render_template_string(gerar_layout(conteudo, request.args.get("sucesso"), request.args.get("erro")))
