from database.connection import get_connection
import controllers.ferramentas_controller as fc
import controllers.subitos_controller as sc
import controllers.materiais_controller as mc


def registrar_distribuicao(categoria, item_id, quantidade, fornecedor_id, operador, observacao=""):
    conn = get_connection()
    try:
        with conn.cursor() as c:
            categoria = (categoria or "").strip()
            try:
                item_id = int(item_id)
                quantidade = int(quantidade)
            except (TypeError, ValueError):
                return False, "Informe um item e uma quantidade validos."

            if quantidade < 1:
                return False, "A quantidade precisa ser maior que zero."

            tabelas_estoque = {
                "ferramenta": "ferramentas",
                "subito": "subitos",
                "material": "materiais",
            }

            if categoria in tabelas_estoque:
                tabela = tabelas_estoque[categoria]
                c.execute(
                    f"SELECT id, nome, quantidade FROM {tabela} WHERE id=%s FOR UPDATE",
                    (item_id,)
                )
                item = c.fetchone()
                if not item:
                    return False, "Item nao encontrado."
                if item["quantidade"] <= 0:
                    return False, f"{item['nome']} nao possui estoque disponivel."
                if item["quantidade"] < quantidade:
                    return False, (
                        f"Estoque insuficiente para {item['nome']}. "
                        f"Disponivel: {item['quantidade']}."
                    )
            elif categoria == "dispositivo":
                quantidade = 1
                c.execute(
                    "SELECT id, nome, status FROM dispositivos WHERE id=%s FOR UPDATE",
                    (item_id,)
                )
                item = c.fetchone()
                if not item:
                    return False, "Dispositivo nao encontrado."
                if item["status"] != "disponivel":
                    return False, f"{item['nome']} nao esta disponivel para distribuicao."
            else:
                return False, "Categoria invalida."

            status = "devolvido" if categoria == "material" else "aberto"
            c.execute(
                """INSERT INTO distribuicoes
                   (categoria, item_id, quantidade, fornecedor_id, operador, observacao, status)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (categoria, item_id, quantidade, fornecedor_id, operador, observacao, status)
            )
            # Baixa o estoque conforme categoria
            if categoria == "ferramenta":
                c.execute(
                    "UPDATE ferramentas SET quantidade = quantidade - %s WHERE id=%s",
                    (quantidade, item_id))
            elif categoria == "subito":
                c.execute(
                    "UPDATE subitos SET quantidade = quantidade - %s WHERE id=%s",
                    (quantidade, item_id))
            elif categoria == "material":
                c.execute(
                    "UPDATE materiais SET quantidade = quantidade - %s WHERE id=%s",
                    (quantidade, item_id))
            elif categoria == "dispositivo":
                c.execute(
                    "UPDATE dispositivos SET status='emprestado' WHERE id=%s",
                    (item_id,))
        conn.commit()
        return True, "Distribuição registrada com sucesso!"
    except Exception as e:
        conn.rollback()
        return False, f"Erro: {e}"
    finally:
        conn.close()


def registrar_devolucao(dist_id):
    conn = get_connection()
    try:
        with conn.cursor() as c:
            c.execute("SELECT * FROM distribuicoes WHERE id=%s", (dist_id,))
            dist = c.fetchone()
            if not dist:
                return False, "Distribuição não encontrada."
            if dist["categoria"] == "material":
                return False, "Materiais nao precisam de devolucao."
            if dist["status"] == "devolvido":
                return False, "Este item já foi devolvido."

            c.execute(
                "UPDATE distribuicoes SET status='devolvido', data_devolucao=NOW() WHERE id=%s",
                (dist_id,))

            cat = dist["categoria"]
            qty = dist["quantidade"]
            iid = dist["item_id"]

            if cat == "ferramenta":
                c.execute("UPDATE ferramentas SET quantidade = quantidade + %s WHERE id=%s", (qty, iid))
            elif cat == "subito":
                c.execute("UPDATE subitos SET quantidade = quantidade + %s WHERE id=%s", (qty, iid))
            elif cat == "dispositivo":
                c.execute("UPDATE dispositivos SET status='disponivel' WHERE id=%s", (iid,))

        conn.commit()
        return True, "Devolução registrada com sucesso!"
    except Exception as e:
        conn.rollback()
        return False, f"Erro: {e}"
    finally:
        conn.close()


def listar_distribuicoes(filtro_status=None, filtro_categoria=None,
                         filtro_operador=None, limite=200):
    conn = get_connection()
    with conn.cursor() as c:
        q = """SELECT d.*,
                      e.nome as fornecedor_nome,
                      CASE d.categoria
                        WHEN 'ferramenta'  THEN (SELECT nome FROM ferramentas  WHERE id=d.item_id)
                        WHEN 'subito'      THEN (SELECT nome FROM subitos       WHERE id=d.item_id)
                        WHEN 'dispositivo' THEN (SELECT nome FROM dispositivos  WHERE id=d.item_id)
                        WHEN 'material'    THEN (SELECT nome FROM materiais     WHERE id=d.item_id)
                      END as item_nome
               FROM distribuicoes d
               JOIN equipe e ON e.id = d.fornecedor_id
               WHERE 1=1"""
        p = []
        if filtro_status:
            q += " AND d.status = %s"; p.append(filtro_status)
            if filtro_status == "aberto":
                q += " AND d.categoria <> 'material'"
        if filtro_categoria:
            q += " AND d.categoria = %s"; p.append(filtro_categoria)
        if filtro_operador:
            q += " AND d.operador LIKE %s"; p.append(f"%{filtro_operador}%")
        q += " ORDER BY d.data_saida DESC LIMIT %s"
        p.append(limite)
        c.execute(q, p)
        result = c.fetchall()
    conn.close()
    return result


def buscar_distribuicao(dist_id):
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("""SELECT d.*,
                            e.nome as fornecedor_nome,
                            CASE d.categoria
                              WHEN 'ferramenta'  THEN (SELECT nome FROM ferramentas  WHERE id=d.item_id)
                              WHEN 'subito'      THEN (SELECT nome FROM subitos       WHERE id=d.item_id)
                              WHEN 'dispositivo' THEN (SELECT nome FROM dispositivos  WHERE id=d.item_id)
                              WHEN 'material'    THEN (SELECT nome FROM materiais     WHERE id=d.item_id)
                            END as item_nome
                     FROM distribuicoes d
                     JOIN equipe e ON e.id = d.fornecedor_id
                     WHERE d.id=%s""", (dist_id,))
        result = c.fetchone()
    conn.close()
    return result


def resumo_distribuicoes():
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT COUNT(*) as t FROM distribuicoes WHERE status='aberto' AND categoria <> 'material'"); abertos = c.fetchone()["t"]
        c.execute("SELECT COUNT(*) as t FROM distribuicoes WHERE DATE(data_saida)=CURDATE()"); hoje = c.fetchone()["t"]
    conn.close()
    return {"abertos": abertos, "hoje": hoje}
