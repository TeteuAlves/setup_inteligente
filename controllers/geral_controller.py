from database.connection import get_connection


def listar_equipe():
    conn = get_connection()
    with conn.cursor() as c:
        c.execute("SELECT * FROM equipe ORDER BY nome")
        result = c.fetchall()
    conn.close()
    return result


def resumo_dashboard():
    conn = get_connection()
    with conn.cursor() as c:
        # Ferramentas
        c.execute("SELECT COUNT(*) as t FROM ferramentas"); f_total = c.fetchone()["t"]
        c.execute("SELECT COUNT(*) as t FROM ferramentas WHERE quantidade <= estoque_minimo"); f_baixo = c.fetchone()["t"]
        # Súbitos
        c.execute("SELECT COUNT(*) as t FROM subitos"); s_total = c.fetchone()["t"]
        c.execute("SELECT COUNT(*) as t FROM subitos WHERE quantidade <= estoque_minimo"); s_baixo = c.fetchone()["t"]
        # Dispositivos
        c.execute("SELECT COUNT(*) as t FROM dispositivos"); d_total = c.fetchone()["t"]
        c.execute("SELECT COUNT(*) as t FROM dispositivos WHERE status='emprestado'"); d_emp = c.fetchone()["t"]
        # Materiais
        c.execute("SELECT COUNT(*) as t FROM materiais"); m_total = c.fetchone()["t"]
        c.execute("SELECT COUNT(*) as t FROM materiais WHERE quantidade <= estoque_minimo"); m_baixo = c.fetchone()["t"]
        # Distribuições abertas
        c.execute("SELECT COUNT(*) as t FROM distribuicoes WHERE status='aberto'"); dist_abertos = c.fetchone()["t"]
        c.execute("SELECT COUNT(*) as t FROM distribuicoes WHERE DATE(data_saida)=CURDATE()"); dist_hoje = c.fetchone()["t"]
        # Máquinas com OP ativa
        c.execute("SELECT COUNT(DISTINCT maquina_id) as t FROM ordens_programa WHERE status='em_andamento'"); maq_ativas = c.fetchone()["t"]

        # Últimas distribuições
        c.execute("""SELECT d.*, e.nome as fornecedor_nome,
                            CASE d.categoria
                              WHEN 'ferramenta'  THEN (SELECT nome FROM ferramentas  WHERE id=d.item_id)
                              WHEN 'subito'      THEN (SELECT nome FROM subitos       WHERE id=d.item_id)
                              WHEN 'dispositivo' THEN (SELECT nome FROM dispositivos  WHERE id=d.item_id)
                              WHEN 'material'    THEN (SELECT nome FROM materiais     WHERE id=d.item_id)
                            END as item_nome
                     FROM distribuicoes d
                     JOIN equipe e ON e.id = d.fornecedor_id
                     ORDER BY d.data_saida DESC LIMIT 6""")
        ultimas_dist = c.fetchall()

        # Ferramentas com estoque baixo para alerta
        c.execute("SELECT nome, quantidade, estoque_minimo FROM ferramentas WHERE quantidade <= estoque_minimo ORDER BY quantidade LIMIT 5")
        alertas_ferramentas = c.fetchall()

        c.execute("SELECT nome, quantidade, estoque_minimo FROM materiais WHERE quantidade <= estoque_minimo ORDER BY quantidade LIMIT 5")
        alertas_materiais = c.fetchall()

    conn.close()
    return {
        "ferramentas": {"total": f_total, "baixo": f_baixo},
        "subitos":     {"total": s_total, "baixo": s_baixo},
        "dispositivos":{"total": d_total, "emprestados": d_emp},
        "materiais":   {"total": m_total, "baixo": m_baixo},
        "distribuicoes":{"abertos": dist_abertos, "hoje": dist_hoje},
        "maquinas_ativas": maq_ativas,
        "ultimas_dist": ultimas_dist,
        "alertas": list(alertas_ferramentas) + list(alertas_materiais),
    }
