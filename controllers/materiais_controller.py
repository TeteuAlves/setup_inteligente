from database.connection import get_connection


def listar_materiais():
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT * FROM materiais ORDER BY nome")
        result = c.fetchall()
    conn.close()
    return result


def buscar_material(mid):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT * FROM materiais WHERE id=%s", (mid,))
        result = c.fetchone()
    conn.close()
    return result


def cadastrar_material(dados):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute(
            """INSERT INTO materiais (nome, codigo, descricao, unidade, estoque_minimo, quantidade)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (dados["nome"], dados["codigo"], dados.get("descricao", ""),
             dados.get("unidade", "un"), int(dados.get("estoque_minimo", 5)),
             int(dados.get("quantidade", 0)))
        )
    conn.commit()
    conn.close()


def atualizar_material(mid, dados):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute(
            """UPDATE materiais SET nome=%s, codigo=%s, descricao=%s,
               unidade=%s, estoque_minimo=%s, quantidade=%s WHERE id=%s""",
            (dados["nome"], dados["codigo"], dados.get("descricao", ""),
             dados.get("unidade", "un"), int(dados.get("estoque_minimo", 5)),
             int(dados.get("quantidade", 0)), mid)
        )
    conn.commit()
    conn.close()


def excluir_material(mid):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("DELETE FROM materiais WHERE id=%s", (mid,))
    conn.commit()
    conn.close()


def ajustar_quantidade(mid, delta):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute(
            "UPDATE materiais SET quantidade = GREATEST(0, quantidade + %s) WHERE id=%s",
            (delta, mid))
    conn.commit()
    conn.close()


def materiais_estoque_baixo():
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT * FROM materiais WHERE quantidade <= estoque_minimo ORDER BY quantidade")
        result = c.fetchall()
    conn.close()
    return result


def resumo_materiais():
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT COUNT(*) as t FROM materiais"); total = c.fetchone()["t"]
        c.execute("SELECT COUNT(*) as t FROM materiais WHERE quantidade <= estoque_minimo"); baixo = c.fetchone()["t"]
    conn.close()
    return {"total": total, "baixo": baixo}
