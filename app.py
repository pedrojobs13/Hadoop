import happybase

HOST = 'localhost'
PORT = 9090

TABLE_NAME = b'usuarios' 
COLUMN_FAMILY_DADOS = b'dados'
COLUMN_FAMILY_CONTATO = b'contato'

def conectar_hbase():
    """Cria e retorna uma conexão com o HBase."""
    try:
        connection = happybase.Connection(host=HOST, port=PORT, timeout=10000, autoconnect=True)
        print("Conexão com HBase estabelecida com sucesso!")
        return connection
    except Exception as e:
        print(f"Erro ao conectar com o HBase: {e}")
        return None

def criar_tabela_se_nao_existir(connection):
    """Cria a tabela 'usuarios' com duas famílias de colunas se ela não existir."""
    tables = connection.tables()
    if TABLE_NAME not in tables:
        print(f"Tabela '{TABLE_NAME.decode()}' não encontrada. Criando...")
        families = {
            COLUMN_FAMILY_DADOS.decode('utf-8'): dict(),  # Dicionário de configuração vazio
            COLUMN_FAMILY_CONTATO.decode('utf-8'): dict()
        }
        connection.create_table(TABLE_NAME, families)
        print("Tabela criada com sucesso!")
    else:
        print(f"Tabela '{TABLE_NAME.decode()}' já existe.")

def create_usuario(connection, user_id, nome, idade, email):
    """(C)reate: Insere ou atualiza um usuário na tabela."""
    try:
        table = connection.table(TABLE_NAME)
        row_key = f'user:{user_id}'.encode('utf-8')
        
        # Dados são inseridos como um dicionário
        # Chave: 'familia:coluna' (em bytes)
        # Valor: valor (em bytes)
        data = {
            f'{COLUMN_FAMILY_DADOS.decode()}:nome'.encode('utf-8'): nome.encode('utf-8'),
            f'{COLUMN_FAMILY_DADOS.decode()}:idade'.encode('utf-8'): str(idade).encode('utf-8'),
            f'{COLUMN_FAMILY_CONTATO.decode()}:email'.encode('utf-8'): email.encode('utf-8')
        }
        
        table.put(row_key, data)
        print(f"Usuário '{user_id}' inserido/atualizado com sucesso.")
    except Exception as e:
        print(f"Erro ao inserir usuário '{user_id}': {e}")

def read_usuario(connection, user_id):
    """(R)ead: Lê e exibe os dados de um único usuário."""
    try:
        table = connection.table(TABLE_NAME)
        row_key = f'user:{user_id}'.encode('utf-8')
        
        row = table.row(row_key)
        
        if row:
            print(f"\n--- Dados do Usuário '{user_id}' ---")
            # Decodifica os bytes para strings para exibição
            # row é um dicionário {b'familia:coluna': b'valor'}
            for key, value in row.items():
                print(f"  {key.decode('utf-8')}: {value.decode('utf-8')}")
            print("-----------------------------------")
            return row
        else:
            print(f"Usuário '{user_id}' não encontrado.")
            return None
    except Exception as e:
        print(f"Erro ao ler usuário '{user_id}': {e}")
        return None

def update_usuario_email(connection, user_id, novo_email):
    """(U)pdate: Atualiza o email de um usuário existente."""
    try:
        table = connection.table(TABLE_NAME)
        row_key = f'user:{user_id}'.encode('utf-8')
        
        # Para atualizar, basta fazer um 'put' na coluna específica
        update_data = {
            f'{COLUMN_FAMILY_CONTATO.decode()}:email'.encode('utf-8'): novo_email.encode('utf-8')
        }
        
        table.put(row_key, update_data)
        print(f"Email do usuário '{user_id}' atualizado para '{novo_email}'.")
    except Exception as e:
        print(f"Erro ao atualizar usuário '{user_id}': {e}")

def delete_usuario(connection, user_id):
    """(D)elete: Remove um usuário da tabela."""
    try:
        table = connection.table(TABLE_NAME)
        row_key = f'user:{user_id}'.encode('utf-8')
        table.delete(row_key)
        print(f"Usuário '{user_id}' deletado com sucesso.")
    except Exception as e:
        print(f"Erro ao deletar usuário '{user_id}': {e}")

def scan_todos_usuarios(connection):
    """Lê e exibe todos os usuários da tabela."""
    try:
        print("\n--- Listando todos os usuários (Scan) ---")
        table = connection.table(TABLE_NAME)
        # O scanner retorna um iterador sobre as linhas da tabela
        for key, data in table.scan():
            user_id = key.decode('utf-8')
            print(f"Usuário: {user_id}")
            for col, val in data.items():
                print(f"  -> {col.decode('utf-8')}: {val.decode('utf-8')}")
        print("------------------------------------------")
    except Exception as e:
        print(f"Erro ao escanear a tabela: {e}")

def main():
    """Função principal que executa o fluxo do CRUD."""
    connection = conectar_hbase()
    if not connection:
        return

    try:
        criar_tabela_se_nao_existir(connection)
        
        print("\n>>> INICIANDO OPERAÇÃO CREATE <<<")
        create_usuario(connection, '001', 'Alice', 30, 'alice@email.com')
        create_usuario(connection, '002', 'Bruno', 25, 'bruno@email.com')
        
        # print("\n>>> INICIANDO OPERAÇÃO READ <<<")
        # read_usuario(connection, '001')
        # read_usuario(connection, '002')
        
        # print("\n>>> INICIANDO OPERAÇÃO UPDATE <<<")
        # update_usuario_email(connection, '001', 'alice.nova@email.com')
        # read_usuario(connection, '001') # Lendo novamente para ver a alteração
        
        # scan_todos_usuarios(connection)
        
        # print("\n>>> INICIANDO OPERAÇÃO DELETE <<<")
        # delete_usuario(connection, '002')
        # read_usuario(connection, '002') # Tentando ler o usuário deletado

    finally:
        if connection:
            connection.close()
            print("\nConexão com HBase fechada.")

if __name__ == "__main__":
    main()