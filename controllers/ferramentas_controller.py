from database.connection import get_connection


def listar_ferramentas(filtro_tipo=None, filtro_busca=None):
    conn = get_connection()
    with conn.cursor() as c:
        q = "SELECT * FROM ferramentas WHERE 1=1"
        p = []
        if filtro_tipo:
            q += " AND tipo = %s"; p.append(filtro_tipo)
        if filtro_busca:
            q += " AND (nome LIKE %s OR codigo LIKE %s)"
            p += [f"%{filtro_busca}%", f"%{filtro_busca}%"]
        q += " ORDER BY tipo, nome"
        c.execute(q, p)
        result = c.fetchall()
    conn.close()
    return result


def buscar_ferramenta(fid):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT * FROM ferramentas WHERE id = %s", (fid,))
        result = c.fetchone()
    conn.close()
    return result


def cadastrar_ferramenta(dados):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute(
            """INSERT INTO ferramentas
               (nome, tipo, codigo, descricao, unidade, estoque_minimo, quantidade)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (dados["nome"], dados["tipo"], dados["codigo"],
             dados.get("descricao", ""), dados.get("unidade", "un"),
             int(dados.get("estoque_minimo", 2)),
             int(dados.get("quantidade", 0)))
        )
    conn.commit()
    conn.close()


def atualizar_ferramenta(fid, dados):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute(
            """UPDATE ferramentas SET
               nome=%s, tipo=%s, codigo=%s, descricao=%s, unidade=%s,
               estoque_minimo=%s
               WHERE id=%s""",
            (dados["nome"], dados["tipo"], dados["codigo"],
             dados.get("descricao", ""), dados.get("unidade", "un"),
             int(dados.get("estoque_minimo", 2)), fid)
        )
    conn.commit()
    conn.close()


def excluir_ferramenta(fid):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("DELETE FROM ferramentas WHERE id=%s", (fid,))
    conn.commit()
    conn.close()


def ajustar_quantidade(fid, delta):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute(
            "UPDATE ferramentas SET quantidade = GREATEST(0, quantidade + %s) WHERE id=%s",
            (delta, fid))
    conn.commit()
    conn.close()


def ferramentas_estoque_baixo():
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT * FROM ferramentas WHERE quantidade <= estoque_minimo ORDER BY quantidade ASC")
        result = c.fetchall()
    conn.close()
    return result


def tipos_ferramentas():
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT DISTINCT tipo FROM ferramentas ORDER BY tipo")
        result = [r["tipo"] for r in c.fetchall()]
    conn.close()
    return result


def resumo_ferramentas():
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT COUNT(*) as t FROM ferramentas"); total = c.fetchone()["t"]
        c.execute("SELECT COUNT(*) as t FROM ferramentas WHERE quantidade <= estoque_minimo"); baixo = c.fetchone()["t"]
        c.execute("SELECT COUNT(*) as t FROM ferramentas WHERE quantidade = 0"); zerado = c.fetchone()["t"]
    conn.close()
    return {"total": total, "baixo": baixo, "zerado": zerado}
