from database.connection import get_connection


def listar_subitos():
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT * FROM subitos ORDER BY nome")
        result = c.fetchall()
    conn.close()
    return result


def buscar_subito(sid):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT * FROM subitos WHERE id=%s", (sid,))
        result = c.fetchone()
    conn.close()
    return result


def cadastrar_subito(dados):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute(
            """INSERT INTO subitos (nome, codigo, descricao, estoque_minimo, quantidade)
               VALUES (%s, %s, %s, %s, %s)""",
            (dados["nome"], dados["codigo"], dados.get("descricao", ""),
             int(dados.get("estoque_minimo", 1)), int(dados.get("quantidade", 0)))
        )
    conn.commit()
    conn.close()


def atualizar_subito(sid, dados):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute(
            """UPDATE subitos SET nome=%s, codigo=%s, descricao=%s,
               estoque_minimo=%s, quantidade=%s WHERE id=%s""",
            (dados["nome"], dados["codigo"], dados.get("descricao", ""),
             int(dados.get("estoque_minimo", 1)),
             int(dados.get("quantidade", 0)), sid)
        )
    conn.commit()
    conn.close()


def excluir_subito(sid):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("DELETE FROM subitos WHERE id=%s", (sid,))
    conn.commit()
    conn.close()


def ajustar_quantidade(sid, delta):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute(
            "UPDATE subitos SET quantidade = GREATEST(0, quantidade + %s) WHERE id=%s",
            (delta, sid))
    conn.commit()
    conn.close()


def resumo_subitos():
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT COUNT(*) as t FROM subitos"); total = c.fetchone()["t"]
        c.execute("SELECT COUNT(*) as t FROM subitos WHERE quantidade <= estoque_minimo"); baixo = c.fetchone()["t"]
    conn.close()
    return {"total": total, "baixo": baixo}
