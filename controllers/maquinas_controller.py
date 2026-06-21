from database.connection import get_connection


# ── Máquinas ──────────────────────────────────────────────────────────────────

def listar_maquinas():
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("""SELECT m.*,
                            COUNT(o.id) as total_ops,
                            SUM(o.status='em_andamento') as ops_ativas
                     FROM maquinas m
                     LEFT JOIN ordens_programa o ON o.maquina_id = m.id
                     GROUP BY m.id
                     ORDER BY m.codigo""")
        result = c.fetchall()
    conn.close()
    return result


def buscar_maquina(mid):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT * FROM maquinas WHERE id=%s", (mid,))
        result = c.fetchone()
    conn.close()
    return result


def cadastrar_maquina(dados):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute(
            "INSERT INTO maquinas (codigo, nome, descricao) VALUES (%s, %s, %s)",
            (dados["codigo"], dados["nome"], dados.get("descricao", ""))
        )
    conn.commit()
    conn.close()


def atualizar_maquina(mid, dados):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute(
            "UPDATE maquinas SET codigo=%s, nome=%s, descricao=%s WHERE id=%s",
            (dados["codigo"], dados["nome"], dados.get("descricao", ""), mid)
        )
    conn.commit()
    conn.close()


def excluir_maquina(mid):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("DELETE FROM maquinas WHERE id=%s", (mid,))
    conn.commit()
    conn.close()


# ── Ordens / Programas ────────────────────────────────────────────────────────

def listar_ordens(maquina_id=None, filtro_status=None):
    conn = get_connection()
    with conn.cursor() as c:
        q = """SELECT o.*,
                      m.nome as maquina_nome, m.codigo as maquina_codigo,
                      eq.nome as responsavel_nome,
                      COUNT(opf.id) as total_ferramentas
               FROM ordens_programa o
               JOIN maquinas m ON m.id = o.maquina_id
               LEFT JOIN equipe eq ON eq.id = o.responsavel_id
               LEFT JOIN op_ferramentas opf ON opf.ordem_id = o.id
               WHERE 1=1"""
        p = []
        if maquina_id:
            q += " AND o.maquina_id = %s"; p.append(maquina_id)
        if filtro_status:
            q += " AND o.status = %s"; p.append(filtro_status)
        q += " GROUP BY o.id ORDER BY o.atualizado_em DESC"
        c.execute(q, p)
        result = c.fetchall()
    conn.close()
    return result


def buscar_ordem(oid):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("""SELECT o.*,
                            m.nome as maquina_nome, m.codigo as maquina_codigo,
                            eq.nome as responsavel_nome
                     FROM ordens_programa o
                     JOIN maquinas m ON m.id = o.maquina_id
                     LEFT JOIN equipe eq ON eq.id = o.responsavel_id
                     WHERE o.id=%s""", (oid,))
        result = c.fetchone()
    conn.close()
    return result


def cadastrar_ordem(dados):
    conn = get_connection()
    with conn.cursor() as c:
        resp = dados.get("responsavel_id") or None
        numero_op = dados.get("numero_op", "").strip()
        programa = dados.get("programa", "").strip()
        if not programa:
            raise ValueError("Informe o numero do programa.")
        c.execute(
            """INSERT INTO ordens_programa
               (maquina_id, numero_op, programa, responsavel_id, observacao)
               VALUES (%s, %s, %s, %s, %s)""",
            (dados["maquina_id"], numero_op, programa, resp, dados.get("observacao", ""))
        )
        oid = c.lastrowid
    conn.commit()
    conn.close()
    return oid


def atualizar_status_ordem(oid, status):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("UPDATE ordens_programa SET status=%s WHERE id=%s", (status, oid))
    conn.commit()
    conn.close()


def atualizar_ordem(oid, dados):
    conn = get_connection()
    with conn.cursor() as c:
        resp = dados.get("responsavel_id") or None
        numero_op = dados.get("numero_op", "").strip()
        programa = dados.get("programa", "").strip()
        if not programa:
            raise ValueError("Informe o numero do programa.")
        c.execute(
            """UPDATE ordens_programa SET numero_op=%s, programa=%s,
               responsavel_id=%s, observacao=%s, status=%s WHERE id=%s""",
            (numero_op, programa,
             resp, dados.get("observacao", ""),
             dados.get("status", "em_andamento"), oid)
        )
    conn.commit()
    conn.close()


# ── Ferramentas da OP ─────────────────────────────────────────────────────────

def listar_ferramentas_op(ordem_id):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("""SELECT opf.*,
                            f.nome as ferramenta_nome, f.codigo as ferramenta_codigo
                     FROM op_ferramentas opf
                     LEFT JOIN ferramentas f ON f.id = opf.ferramenta_id
                     WHERE opf.ordem_id=%s
                     ORDER BY opf.posicao, opf.id""", (ordem_id,))
        result = c.fetchall()
    conn.close()
    return result


def adicionar_ferramenta_op(ordem_id, dados):
    conn = get_connection()
    with conn.cursor() as c:
        fid = dados.get("ferramenta_id") or None
        nome_livre = dados.get("nome_livre", "").strip() or None
        c.execute(
            """INSERT INTO op_ferramentas
               (ordem_id, ferramenta_id, nome_livre, quantidade, posicao, observacao)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (ordem_id, fid, nome_livre,
             int(dados.get("quantidade", 1)),
             dados.get("posicao", ""), dados.get("observacao", ""))
        )
    conn.commit()
    conn.close()


def atualizar_ferramenta_op(opf_id, dados):
    conn = get_connection()
    with conn.cursor() as c:
        fid = dados.get("ferramenta_id") or None
        nome_livre = dados.get("nome_livre", "").strip() or None
        c.execute(
            """UPDATE op_ferramentas SET ferramenta_id=%s, nome_livre=%s,
               quantidade=%s, posicao=%s, observacao=%s WHERE id=%s""",
            (fid, nome_livre, int(dados.get("quantidade", 1)),
             dados.get("posicao", ""), dados.get("observacao", ""), opf_id)
        )
    conn.commit()
    conn.close()


def excluir_ferramenta_op(opf_id):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("DELETE FROM op_ferramentas WHERE id=%s", (opf_id,))
    conn.commit()
    conn.close()


def excluir_ordem(oid):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("DELETE FROM ordens_programa WHERE id=%s", (oid,))
    conn.commit()
    conn.close()
