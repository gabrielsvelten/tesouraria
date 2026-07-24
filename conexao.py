import psycopg2


def conectar():
    conexao = psycopg2.connect(
        host="db.dtbmzabrlsddhchscqla.supabase.co",
        database="postgres",
        user="postgres",
        password="Saude2026**",
        port="5432",
        sslmode="require"
    )

    return conexao


try:
    minha_conexao = conectar()
    print("Conexão com o banco de dados realizada com sucesso!")

    minha_conexao.close()

except Exception as erro:
    print(f"Erro ao conectar no banco: {erro}")
