import os
import pymysql
import pymysql.cursors

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "port": int(os.getenv("DB_PORT", 3306)),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME"),
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": False,
    "ssl": {"ssl": {}}
}


def get_connection():
    return pymysql.connect(**DB_CONFIG)


def init_db():
    conn = get_connection()

    with conn.cursor() as c:

        # equipe
        c.execute("""
        CREATE TABLE IF NOT EXISTS equipe (
            id   INT AUTO_INCREMENT PRIMARY KEY,
            nome VARCHAR(100) NOT NULL UNIQUE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)

        # armários
        c.execute("""
        CREATE TABLE IF NOT EXISTS armarios (
            id        INT AUTO_INCREMENT PRIMARY KEY,
            codigo    VARCHAR(50)  NOT NULL UNIQUE,
            descricao VARCHAR(200),
            criado_em DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)

        # espaços
        c.execute("""
        CREATE TABLE IF NOT EXISTS espacos (
            id         INT AUTO_INCREMENT PRIMARY KEY,
            armario_id INT NOT NULL,
            codigo     VARCHAR(50) NOT NULL,
            descricao  VARCHAR(200),
            FOREIGN KEY (armario_id) REFERENCES armarios(id)
                ON DELETE CASCADE ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)

        # ferramentas
        c.execute("""
        CREATE TABLE IF NOT EXISTS ferramentas (
            id             INT AUTO_INCREMENT PRIMARY KEY,
            nome           VARCHAR(150) NOT NULL,
            tipo           VARCHAR(80)  NOT NULL,
            codigo         VARCHAR(80)  UNIQUE NOT NULL,
            descricao      TEXT,
            unidade        VARCHAR(10)  DEFAULT 'un',
            estoque_minimo INT          DEFAULT 2,
            quantidade     INT          DEFAULT 0,
            criado_em      DATETIME     DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)

        # subitos
        c.execute("""
        CREATE TABLE IF NOT EXISTS subitos (
            id             INT AUTO_INCREMENT PRIMARY KEY,
            nome           VARCHAR(150) NOT NULL,
            codigo         VARCHAR(80)  UNIQUE NOT NULL,
            descricao      TEXT,
            estoque_minimo INT          DEFAULT 1,
            quantidade     INT          DEFAULT 0,
            criado_em      DATETIME     DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)

        # dispositivos
        c.execute("""
        CREATE TABLE IF NOT EXISTS dispositivos (
            id         INT AUTO_INCREMENT PRIMARY KEY,
            codigo     VARCHAR(80)  UNIQUE NOT NULL,
            nome       VARCHAR(150) NOT NULL,
            descricao  TEXT,
            armario_id INT,
            espaco_id  INT,
            status     ENUM('disponivel','emprestado') DEFAULT 'disponivel',
            criado_em  DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (armario_id) REFERENCES armarios(id)
                ON DELETE SET NULL ON UPDATE CASCADE,
            FOREIGN KEY (espaco_id) REFERENCES espacos(id)
                ON DELETE SET NULL ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)

        # materiais
        c.execute("""
        CREATE TABLE IF NOT EXISTS materiais (
            id             INT AUTO_INCREMENT PRIMARY KEY,
            nome           VARCHAR(150) NOT NULL,
            codigo         VARCHAR(80) UNIQUE NOT NULL,
            descricao      TEXT,
            unidade        VARCHAR(20) DEFAULT 'un',
            estoque_minimo INT DEFAULT 5,
            quantidade     INT DEFAULT 0,
            criado_em      DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)

        # distribuições
        c.execute("""
        CREATE TABLE IF NOT EXISTS distribuicoes (
            id             INT AUTO_INCREMENT PRIMARY KEY,
            categoria      ENUM('ferramenta','subito','dispositivo','material') NOT NULL,
            item_id        INT NOT NULL,
            quantidade     INT NOT NULL DEFAULT 1,
            fornecedor_id  INT NOT NULL,
            operador       VARCHAR(150) NOT NULL,
            observacao     TEXT,
            status         ENUM('aberto','devolvido') DEFAULT 'aberto',
            data_saida     DATETIME DEFAULT CURRENT_TIMESTAMP,
            data_devolucao DATETIME,
            FOREIGN KEY (fornecedor_id) REFERENCES equipe(id)
                ON DELETE RESTRICT ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)

        # máquinas
        c.execute("""
        CREATE TABLE IF NOT EXISTS maquinas (
            id        INT AUTO_INCREMENT PRIMARY KEY,
            codigo    VARCHAR(80) UNIQUE NOT NULL,
            nome      VARCHAR(150) NOT NULL,
            descricao TEXT,
            criado_em DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)

        # ordens/programa
        c.execute("""
        CREATE TABLE IF NOT EXISTS ordens_programa (
            id              INT AUTO_INCREMENT PRIMARY KEY,
            maquina_id      INT NOT NULL,
            numero_op       VARCHAR(80) NOT NULL,
            programa        VARCHAR(150),
            responsavel_id  INT,
            observacao      TEXT,
            status          ENUM('em_andamento','concluido','cancelado')
                            DEFAULT 'em_andamento',
            criado_em       DATETIME DEFAULT CURRENT_TIMESTAMP,
            atualizado_em   DATETIME DEFAULT CURRENT_TIMESTAMP
                            ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (maquina_id)
                REFERENCES maquinas(id)
                ON DELETE RESTRICT ON UPDATE CASCADE,
            FOREIGN KEY (responsavel_id)
                REFERENCES equipe(id)
                ON DELETE SET NULL ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)

        # ferramentas por OP
        c.execute("""
        CREATE TABLE IF NOT EXISTS op_ferramentas (
            id            INT AUTO_INCREMENT PRIMARY KEY,
            ordem_id      INT NOT NULL,
            ferramenta_id INT,
            nome_livre    VARCHAR(200),
            quantidade    INT DEFAULT 1,
            posicao       VARCHAR(50),
            observacao    TEXT,
            FOREIGN KEY (ordem_id)
                REFERENCES ordens_programa(id)
                ON DELETE CASCADE ON UPDATE CASCADE,
            FOREIGN KEY (ferramenta_id)
                REFERENCES ferramentas(id)
                ON DELETE SET NULL ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)

        # seed equipe
        c.execute("SELECT COUNT(*) AS t FROM equipe")

        if c.fetchone()["t"] == 0:
            c.executemany(
                "INSERT IGNORE INTO equipe (nome) VALUES (%s)",
                [
                    ("Vanderlei",),
                    ("Pedro",),
                    ("Matheus",),
                    ("Eduardo",),
                    ("Miguel",)
                ]
            )

    conn.commit()
    conn.close()

    print("✅ Banco de dados inicializado com sucesso.")
