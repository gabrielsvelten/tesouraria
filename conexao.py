# 1. Primeiro você importa a biblioteca para o Python saber o que ela é
import psycopg2


# 2. Depois você cria a função
def conectar():
    conexao = psycopg2.connect(
        host="localhost", database="pessoal", user="postgres", password="PnCdEL", port="5432"
    )

    return conexao


# 3. Para testar se a função funciona, você precisa chamar ela:
try:
    minha_conexao = conectar()
    print("Conexão com o banco de dados realizada com sucesso!")
    minha_conexao.close()  # Sempre feche a conexão depois de usar
except Exception as erro:
    print(f"Erro ao conectar no banco: {erro}")