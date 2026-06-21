from database.connection import get_connection


# ── Armários ──────────────────────────────────────────────────────────────────

def listar_armarios():
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT * FROM armarios ORDER BY codigo")
        result = c.fetchall()
    conn.close()
    return result


def buscar_armario(aid):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT * FROM armarios WHERE id=%s", (aid,))
        result = c.fetchone()
    conn.close()
    return result


def cadastrar_armario(dados):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute(
            "INSERT INTO armarios (codigo, descricao) VALUES (%s, %s)",
            (dados["codigo"], dados.get("descricao", ""))
        )
        aid = c.lastrowid
        espacos = dados.getlist("espacos") if hasattr(dados, "getlist") else []
        for esp in espacos:
            esp = esp.strip()
            if esp:
                c.execute("INSERT INTO espacos (armario_id, codigo) VALUES (%s, %s)", (aid, esp))
    conn.commit()
    conn.close()


def atualizar_armario(aid, dados):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute(
            "UPDATE armarios SET codigo=%s, descricao=%s WHERE id=%s",
            (dados["codigo"], dados.get("descricao", ""), aid)
        )
    conn.commit()
    conn.close()


def excluir_armario(aid):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("DELETE FROM armarios WHERE id=%s", (aid,))
    conn.commit()
    conn.close()


def listar_espacos(armario_id=None):
    conn = get_connection()
    with conn.cursor() as c:
        if armario_id:
            c.execute(
                "SELECT e.*, a.codigo as armario_codigo FROM espacos e "
                "JOIN armarios a ON a.id = e.armario_id "
                "WHERE e.armario_id=%s ORDER BY e.codigo", (armario_id,))
        else:
            c.execute(
                "SELECT e.*, a.codigo as armario_codigo FROM espacos e "
                "JOIN armarios a ON a.id = e.armario_id ORDER BY a.codigo, e.codigo")
        result = c.fetchall()
    conn.close()
    return result


def adicionar_espaco(armario_id, codigo, descricao=""):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute(
            "INSERT INTO espacos (armario_id, codigo, descricao) VALUES (%s, %s, %s)",
            (armario_id, codigo, descricao)
        )
    conn.commit()
    conn.close()


def excluir_espaco(eid):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("DELETE FROM espacos WHERE id=%s", (eid,))
    conn.commit()
    conn.close()


# ── Dispositivos ──────────────────────────────────────────────────────────────

def listar_dispositivos(filtro_status=None, filtro_busca=None):
    conn = get_connection()
    with conn.cursor() as c:
        q = """SELECT d.*,
                      a.codigo  as armario_codigo,
                      e.codigo  as espaco_codigo
               FROM dispositivos d
               LEFT JOIN armarios a ON a.id = d.armario_id
               LEFT JOIN espacos  e ON e.id = d.espaco_id
               WHERE 1=1"""
        p = []
        if filtro_status:
            q += " AND d.status = %s"; p.append(filtro_status)
        if filtro_busca:
            q += " AND (d.nome LIKE %s OR d.codigo LIKE %s)"
            p += [f"%{filtro_busca}%", f"%{filtro_busca}%"]
        q += " ORDER BY d.codigo"
        c.execute(q, p)
        result = c.fetchall()
    conn.close()
    return result


def buscar_dispositivo(did):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("""SELECT d.*,
                            a.codigo as armario_codigo,
                            e.codigo as espaco_codigo
                     FROM dispositivos d
                     LEFT JOIN armarios a ON a.id = d.armario_id
                     LEFT JOIN espacos  e ON e.id = d.espaco_id
                     WHERE d.id=%s""", (did,))
        result = c.fetchone()
    conn.close()
    return result


def cadastrar_dispositivo(dados):
    conn = get_connection()
    with conn.cursor() as c:
        arm = dados.get("armario_id") or None
        esp = dados.get("espaco_id") or None
        c.execute(
            """INSERT INTO dispositivos (codigo, nome, descricao, armario_id, espaco_id)
               VALUES (%s, %s, %s, %s, %s)""",
            (dados["codigo"], dados["nome"], dados.get("descricao", ""), arm, esp)
        )
    conn.commit()
    conn.close()


def atualizar_dispositivo(did, dados):
    conn = get_connection()
    with conn.cursor() as c:
        arm = dados.get("armario_id") or None
        esp = dados.get("espaco_id") or None
        c.execute(
            """UPDATE dispositivos SET codigo=%s, nome=%s, descricao=%s,
               armario_id=%s, espaco_id=%s WHERE id=%s""",
            (dados["codigo"], dados["nome"], dados.get("descricao", ""), arm, esp, did)
        )
    conn.commit()
    conn.close()


def excluir_dispositivo(did):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("DELETE FROM dispositivos WHERE id=%s", (did,))
    conn.commit()
    conn.close()


def resumo_dispositivos():
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT COUNT(*) as t FROM dispositivos"); total = c.fetchone()["t"]
        c.execute("SELECT COUNT(*) as t FROM dispositivos WHERE status='emprestado'"); emp = c.fetchone()["t"]
    conn.close()
    return {"total": total, "emprestados": emp, "disponiveis": total - emp}
