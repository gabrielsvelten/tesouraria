from flask import session

def gerar_layout(conteudo, msg_sucesso=None, msg_erro=None):
    alerta = ""
    if msg_sucesso:
        alerta = f'<div class="alert alert-success">✨ {msg_sucesso}</div>'
    elif msg_erro:
        alerta = f'<div class="alert alert-danger">⚠️ {msg_erro}</div>'

    return f"""
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta charset="UTF-8">
        <title>Sistema de Gestão</title>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background-color: #f4f6f9;
                margin: 0;
                padding: 0;
                color: #333;
            }}
            nav {{
                background-color: #1a2a3a;
                padding: 0 40px;
                height: 60px;
                display: flex;
                justify-content: space-between;
                align-items: center;
                box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            }}
            .menu-links {{
                display: flex;
                gap: 10px;
                height: 100%;
                align-items: center;
            }}
            .menu-links a {{
                color: #ffffff;
                text-decoration: none;
                padding: 8px 14px;
                border-radius: 4px;
                font-size: 14px;
                font-weight: 500;
                transition: background 0.2s;
            }}
            .menu-links a:hover {{
                background-color: #2c3e50;
            }}
            
            /* ESTILOS DO SUBMENU (DROPDOWN) */
            .dropdown {{
                position: relative;
                display: inline-block;
            }}
            .dropdown-content {{
                display: none;
                position: absolute;
                background-color: #1a2a3a;
                min-width: 160px;
                box-shadow: 0px 8px 16px 0px rgba(0,0,0,0.2);
                z-index: 1000;
                border-radius: 4px;
                margin-top: 5px;
            }}
            .dropdown-content a {{
                color: #ffffff;
                padding: 12px 16px;
                text-decoration: none;
                display: block;
                font-size: 14px;
                font-weight: normal;
                border-radius: 0px;
            }}
            .dropdown-content a:first-child {{
                border-radius: 4px 4px 0 0;
            }}
            .dropdown-content a:last-child {{
                border-radius: 0 0 4px 4px;
            }}
            .dropdown-content a:hover {{
                background-color: #2c3e50;
            }}
            .dropdown:hover .dropdown-content {{
                display: block;
            }}
            .dropdown:hover > a {{
                background-color: #2c3e50;
            }}
            
            .menu-user {{
                display: flex;
                align-items: center;
                gap: 15px;
                color: #ecf0f1;
                font-size: 14px;
            }}
            .container {{
                max-width: 1200px;
                margin: 40px auto;
                padding: 0 20px;
            }}
            .card {{
                background: #ffffff;
                padding: 30px;
                border-radius: 8px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.05);
                margin-bottom: 30px;
            }}
            .card h2, .card h3 {{
                margin-top: 0;
                color: #1a2a3a;
                border-bottom: 2px solid #eaeaea;
                padding-bottom: 12px;
                margin-bottom: 20px;
                font-weight: 600;
            }}
            .form-group {{
                display: flex;
                flex-direction: column;
                gap: 15px;
            }}
            .form-group input, .form-group select {{
                padding: 11px 14px;
                border: 1px solid #ccd1d9;
                border-radius: 4px;
                font-size: 14px;
                background-color: #ffffff;
                box-sizing: border-box;
            }}
            .form-group input:focus, .form-group select:focus {{
                border-color: #3498db;
                outline: none;
            }}
            .btn-salvar {{
                padding: 12px;
                background-color: #2980b9;
                color: white;
                border: none;
                border-radius: 4px;
                font-weight: bold;
                font-size: 14px;
                cursor: pointer;
                transition: background-color 0.2s, transform 0.1s;
            }}
            .btn-salvar:hover {{
                background-color: #21618c;
            }}
            .btn-salvar:active {{
                transform: scale(0.99);
            }}
            .btn-logout {{
                color: #e74c3c;
                text-decoration: none;
                font-weight: bold;
                border: 1px solid #e74c3c;
                padding: 6px 12px;
                border-radius: 4px;
                font-size: 13px;
                transition: all 0.2s;
            }}
            .btn-logout:hover {{
                background-color: #e74c3c;
                color: white;
            }}
            .alert {{
                padding: 12px;
                border-radius: 6px;
                font-weight: bold;
                margin-bottom: 20px;
                font-size: 14px;
            }}
            .alert-success {{
                background-color: #d4edda;
                color: #155724;
                border: 1px solid #c3e6cb;
            }}
            .alert-danger {{
                background-color: #f8d7da;
                color: #721c24;
                border: 1px solid #f5c6cb;
            }}
            
            /* ESTILOS DE DASHBOARD */
            .grid-graficos {{
                display: flex;
                flex-wrap: wrap;
                gap: 20px;
                margin-top: 20px;
            }}
            .col-grafico {{
                flex: 1;
                min-width: 300px;
                background: white;
                padding: 20px;
                border-radius: 8px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.05);
                box-sizing: border-box;
            }}
        </style>
    </head>
    <body>
        <nav>
            <div class="menu-links">
                <a href="/">🔹 Início</a>
                <a href="/pessoas">👤 Pessoas</a>
                <a href="/usuarios">🔑 Usuários</a>
                <a href="/empresas">🏢 Empresas</a>
                
                <div class="dropdown">
                    <a href="/contas">💳 Contas ▾</a>
                    <div class="dropdown-content">
                        <a href="/contas">🟢 Ativa</a>
                        <a href="/contas_inativas">📁 Inativa</a>
                    </div>
                </div>

                <div class="dropdown">
                    <a href="/eventos">🎉 Eventos ▾</a>
                    <div class="dropdown-content">
                        <a href="/eventos">🟢 Eventos Ativos</a>
                        <a href="/eventos_inativos">📁 Eventos Inativos</a>
                    </div>
                </div>
            </div>
            <div class="menu-user">
                <span>Bem-vindo (a): <strong>{session.get('nome_persona', session.get('usuario_logado', ''))}</strong></span>
                <a href="/sair" class="btn-logout">Sair 🚪</a>
            </div>
        </nav>
        <div class="container">
            {alerta}
            {conteudo}
        </div>
    </body>
    </html>
    """
