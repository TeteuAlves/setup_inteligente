import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from database.connection import init_db, get_connection
from controllers.geral_controller import listar_equipe, resumo_dashboard
from controllers.ferramentas_controller import (
    listar_ferramentas, buscar_ferramenta, cadastrar_ferramenta,
    atualizar_ferramenta, excluir_ferramenta,
    ferramentas_estoque_baixo, tipos_ferramentas, resumo_ferramentas
)
from controllers.subitos_controller import (
    listar_subitos, buscar_subito, cadastrar_subito,
    atualizar_subito, excluir_subito, resumo_subitos
)
from controllers.dispositivos_controller import (
    listar_armarios, buscar_armario, cadastrar_armario,
    atualizar_armario, excluir_armario,
    listar_espacos, adicionar_espaco, excluir_espaco,
    listar_dispositivos, buscar_dispositivo,
    cadastrar_dispositivo, atualizar_dispositivo,
    excluir_dispositivo, resumo_dispositivos
)
from controllers.materiais_controller import (
    listar_materiais, buscar_material, cadastrar_material,
    atualizar_material, excluir_material,
    materiais_estoque_baixo, resumo_materiais
)
from controllers.distribuicoes_controller import (
    registrar_distribuicao, registrar_devolucao,
    listar_distribuicoes, buscar_distribuicao
)
from controllers.maquinas_controller import (
    listar_maquinas, buscar_maquina, cadastrar_maquina,
    atualizar_maquina, excluir_maquina,
    listar_ordens, buscar_ordem, cadastrar_ordem,
    atualizar_ordem, atualizar_status_ordem, excluir_ordem,
    listar_ferramentas_op, adicionar_ferramenta_op,
    atualizar_ferramenta_op, excluir_ferramenta_op
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "jbt_setup_v2_2025")


# ══════════════════════════════════════════════════════════════════
#  DASHBOARD
# ══════════════════════════════════════════════════════════════════

@app.route("/")
def dashboard():
    resumo = resumo_dashboard()
    return render_template("dashboard.html", resumo=resumo)


# ══════════════════════════════════════════════════════════════════
#  FERRAMENTAS
# ══════════════════════════════════════════════════════════════════

@app.route("/ferramentas")
def ferramentas():
    filtro_tipo   = request.args.get("tipo")
    filtro_busca  = request.args.get("busca")
    lista  = listar_ferramentas(filtro_tipo, filtro_busca)
    tipos  = tipos_ferramentas()
    resumo = resumo_ferramentas()
    return render_template("ferramentas.html",
                           ferramentas=lista, tipos=tipos, resumo=resumo,
                           filtro_tipo=filtro_tipo, filtro_busca=filtro_busca)

@app.route("/ferramentas/nova", methods=["GET", "POST"])
def nova_ferramenta():
    if request.method == "POST":
        try:
            cadastrar_ferramenta(request.form)
            flash("Ferramenta cadastrada!", "success")
            return redirect(url_for("ferramentas"))
        except Exception as e:
            flash(f"Erro: {e}", "error")
    return render_template("form_ferramenta.html", item=None)

@app.route("/ferramentas/<int:fid>/editar", methods=["GET", "POST"])
def editar_ferramenta(fid):
    item = buscar_ferramenta(fid)
    if not item:
        flash("Não encontrado.", "error")
        return redirect(url_for("ferramentas"))
    if request.method == "POST":
        try:
            atualizar_ferramenta(fid, request.form)
            flash("Ferramenta atualizada!", "success")
            return redirect(url_for("ferramentas"))
        except Exception as e:
            flash(f"Erro: {e}", "error")
    return render_template("form_ferramenta.html", item=item)

@app.route("/ferramentas/<int:fid>/excluir", methods=["POST"])
def deletar_ferramenta(fid):
    excluir_ferramenta(fid)
    flash("Ferramenta removida.", "success")
    return redirect(url_for("ferramentas"))

@app.route("/ferramentas/<int:fid>/ajuste", methods=["POST"])
def ajuste_ferramenta(fid):
    from controllers.ferramentas_controller import ajustar_quantidade
    delta = int(request.form.get("delta", 0))
    ajustar_quantidade(fid, delta)
    return redirect(url_for("ferramentas"))


# ══════════════════════════════════════════════════════════════════
#  SÚBITOS
# ══════════════════════════════════════════════════════════════════

@app.route("/subitos")
def subitos():
    lista  = listar_subitos()
    resumo = resumo_subitos()
    return render_template("subitos.html", subitos=lista, resumo=resumo)

@app.route("/subitos/novo", methods=["GET", "POST"])
def novo_subito():
    if request.method == "POST":
        try:
            cadastrar_subito(request.form)
            flash("Súbito cadastrado!", "success")
            return redirect(url_for("subitos"))
        except Exception as e:
            flash(f"Erro: {e}", "error")
    return render_template("form_subito.html", item=None)

@app.route("/subitos/<int:sid>/editar", methods=["GET", "POST"])
def editar_subito(sid):
    item = buscar_subito(sid)
    if not item:
        flash("Não encontrado.", "error")
        return redirect(url_for("subitos"))
    if request.method == "POST":
        try:
            atualizar_subito(sid, request.form)
            flash("Súbito atualizado!", "success")
            return redirect(url_for("subitos"))
        except Exception as e:
            flash(f"Erro: {e}", "error")
    return render_template("form_subito.html", item=item)

@app.route("/subitos/<int:sid>/excluir", methods=["POST"])
def deletar_subito(sid):
    excluir_subito(sid)
    flash("Súbito removido.", "success")
    return redirect(url_for("subitos"))

@app.route("/subitos/<int:sid>/ajuste", methods=["POST"])
def ajuste_subito(sid):
    from controllers.subitos_controller import ajustar_quantidade
    delta = int(request.form.get("delta", 0))
    ajustar_quantidade(sid, delta)
    return redirect(url_for("subitos"))


# ══════════════════════════════════════════════════════════════════
#  DISPOSITIVOS
# ══════════════════════════════════════════════════════════════════

@app.route("/dispositivos")
def dispositivos():
    filtro_status = request.args.get("status")
    filtro_busca  = request.args.get("busca")
    lista  = listar_dispositivos(filtro_status, filtro_busca)
    resumo = resumo_dispositivos()
    return render_template("dispositivos.html",
                           dispositivos=lista, resumo=resumo,
                           filtro_status=filtro_status, filtro_busca=filtro_busca)

@app.route("/dispositivos/novo", methods=["GET", "POST"])
def novo_dispositivo():
    if request.method == "POST":
        try:
            cadastrar_dispositivo(request.form)
            flash("Dispositivo cadastrado!", "success")
            return redirect(url_for("dispositivos"))
        except Exception as e:
            flash(f"Erro: {e}", "error")
    armarios = listar_armarios()
    espacos  = listar_espacos()
    return render_template("form_dispositivo.html", item=None,
                           armarios=armarios, espacos=espacos)

@app.route("/dispositivos/<int:did>/editar", methods=["GET", "POST"])
def editar_dispositivo(did):
    item = buscar_dispositivo(did)
    if not item:
        flash("Não encontrado.", "error")
        return redirect(url_for("dispositivos"))
    if request.method == "POST":
        try:
            atualizar_dispositivo(did, request.form)
            flash("Dispositivo atualizado!", "success")
            return redirect(url_for("dispositivos"))
        except Exception as e:
            flash(f"Erro: {e}", "error")
    armarios = listar_armarios()
    espacos  = listar_espacos()
    return render_template("form_dispositivo.html", item=item,
                           armarios=armarios, espacos=espacos)

@app.route("/dispositivos/<int:did>/excluir", methods=["POST"])
def deletar_dispositivo(did):
    excluir_dispositivo(did)
    flash("Dispositivo removido.", "success")
    return redirect(url_for("dispositivos"))


# ── Armários ──────────────────────────────────────────────────────

@app.route("/armarios")
def armarios():
    lista = listar_armarios()
    return render_template("armarios.html", armarios=lista)

@app.route("/armarios/novo", methods=["GET", "POST"])
def novo_armario():
    if request.method == "POST":
        try:
            cadastrar_armario(request.form)
            flash("Armário cadastrado!", "success")
            return redirect(url_for("armarios"))
        except Exception as e:
            flash(f"Erro: {e}", "error")
    return render_template("form_armario.html", item=None)

@app.route("/armarios/<int:aid>/editar", methods=["GET", "POST"])
def editar_armario(aid):
    item = buscar_armario(aid)
    if not item:
        flash("Não encontrado.", "error")
        return redirect(url_for("armarios"))
    if request.method == "POST":
        try:
            atualizar_armario(aid, request.form)
            flash("Armário atualizado!", "success")
            return redirect(url_for("armarios"))
        except Exception as e:
            flash(f"Erro: {e}", "error")
    espacos = listar_espacos(aid)
    return render_template("form_armario.html", item=item, espacos=espacos)

@app.route("/armarios/<int:aid>/excluir", methods=["POST"])
def deletar_armario(aid):
    excluir_armario(aid)
    flash("Armário removido.", "success")
    return redirect(url_for("armarios"))

@app.route("/armarios/<int:aid>/espaco/add", methods=["POST"])
def add_espaco(aid):
    codigo   = request.form.get("codigo", "").strip()
    descricao = request.form.get("descricao", "").strip()
    if codigo:
        adicionar_espaco(aid, codigo, descricao)
        flash(f"Espaço '{codigo}' adicionado!", "success")
    return redirect(url_for("editar_armario", aid=aid))

@app.route("/espacos/<int:eid>/excluir", methods=["POST"])
def deletar_espaco(eid):
    from controllers.dispositivos_controller import excluir_espaco as _del
    _del(eid)
    flash("Espaço removido.", "success")
    return redirect(request.referrer or url_for("armarios"))

@app.route("/api/espacos/<int:armario_id>")
def api_espacos(armario_id):
    espacos = listar_espacos(armario_id)
    return jsonify(espacos)


# ══════════════════════════════════════════════════════════════════
#  MATERIAIS
# ══════════════════════════════════════════════════════════════════

@app.route("/materiais")
def materiais():
    lista = listar_materiais()
    return render_template("materiais.html", materiais=lista)

@app.route("/materiais/novo", methods=["GET", "POST"])
def novo_material():
    if request.method == "POST":
        try:
            cadastrar_material(request.form)
            flash("Material cadastrado!", "success")
            return redirect(url_for("materiais"))
        except Exception as e:
            flash(f"Erro: {e}", "error")
    return render_template("form_material.html", item=None)

@app.route("/materiais/<int:mid>/editar", methods=["GET", "POST"])
def editar_material(mid):
    item = buscar_material(mid)
    if not item:
        flash("Não encontrado.", "error")
        return redirect(url_for("materiais"))
    if request.method == "POST":
        try:
            atualizar_material(mid, request.form)
            flash("Material atualizado!", "success")
            return redirect(url_for("materiais"))
        except Exception as e:
            flash(f"Erro: {e}", "error")
    return render_template("form_material.html", item=item)

@app.route("/materiais/<int:mid>/excluir", methods=["POST"])
def deletar_material(mid):
    excluir_material(mid)
    flash("Material removido.", "success")
    return redirect(url_for("materiais"))


# ══════════════════════════════════════════════════════════════════
#  DISTRIBUIÇÕES
# ══════════════════════════════════════════════════════════════════

@app.route("/distribuicoes")
def distribuicoes():
    filtro_status    = request.args.get("status")
    filtro_categoria = request.args.get("categoria")
    filtro_operador  = request.args.get("operador")
    lista = listar_distribuicoes(filtro_status, filtro_categoria, filtro_operador)
    return render_template("distribuicoes.html", distribuicoes=lista,
                           filtro_status=filtro_status,
                           filtro_categoria=filtro_categoria,
                           filtro_operador=filtro_operador)

@app.route("/distribuicoes/nova", methods=["GET", "POST"])
def nova_distribuicao():
    equipe = listar_equipe()
    if request.method == "POST":
        categoria    = request.form.get("categoria")
        item_id      = request.form.get("item_id")
        try:
            quantidade = int(request.form.get("quantidade", 1))
        except (TypeError, ValueError):
            quantidade = 1
        fornecedor_id = request.form.get("fornecedor_id")
        operador     = request.form.get("operador", "").strip()
        observacao   = request.form.get("observacao", "")
        if not operador:
            flash("Informe quem pegou o item.", "error")
        else:
            ok, msg = registrar_distribuicao(
                categoria, item_id, quantidade, fornecedor_id, operador, observacao)
            flash(msg, "success" if ok else "error")
            if ok:
                return redirect(url_for("distribuicoes"))

    # dados para os selects dinâmicos
    ferramentas_lista = listar_ferramentas()
    subitos_lista     = listar_subitos()
    dispositivos_lista = listar_dispositivos()
    materiais_lista   = listar_materiais()
    return render_template("form_distribuicao.html",
                           equipe=equipe,
                           ferramentas=ferramentas_lista,
                           subitos=subitos_lista,
                           dispositivos=dispositivos_lista,
                           materiais=materiais_lista)

@app.route("/distribuicoes/<int:did>/devolver", methods=["POST"])
def devolver_item(did):
    ok, msg = registrar_devolucao(did)
    flash(msg, "success" if ok else "error")
    return redirect(url_for("distribuicoes"))


# ══════════════════════════════════════════════════════════════════
#  MÁQUINAS
# ══════════════════════════════════════════════════════════════════

@app.route("/maquinas")
def maquinas():
    lista = listar_maquinas()
    return render_template("maquinas.html", maquinas=lista)

@app.route("/maquinas/nova", methods=["GET", "POST"])
def nova_maquina():
    if request.method == "POST":
        try:
            cadastrar_maquina(request.form)
            flash("Máquina cadastrada!", "success")
            return redirect(url_for("maquinas"))
        except Exception as e:
            flash(f"Erro: {e}", "error")
    return render_template("form_maquina.html", item=None)

@app.route("/maquinas/<int:mid>/editar", methods=["GET", "POST"])
def editar_maquina(mid):
    item = buscar_maquina(mid)
    if not item:
        flash("Não encontrado.", "error")
        return redirect(url_for("maquinas"))
    if request.method == "POST":
        try:
            atualizar_maquina(mid, request.form)
            flash("Máquina atualizada!", "success")
            return redirect(url_for("maquinas"))
        except Exception as e:
            flash(f"Erro: {e}", "error")
    return render_template("form_maquina.html", item=item)

@app.route("/maquinas/<int:mid>/excluir", methods=["POST"])
def deletar_maquina(mid):
    excluir_maquina(mid)
    flash("Máquina removida.", "success")
    return redirect(url_for("maquinas"))

@app.route("/maquinas/<int:mid>")
def detalhe_maquina(mid):
    maquina = buscar_maquina(mid)
    if not maquina:
        flash("Não encontrado.", "error")
        return redirect(url_for("maquinas"))
    filtro_status = request.args.get("status")
    ordens = listar_ordens(mid, filtro_status)
    equipe = listar_equipe()
    return render_template("detalhe_maquina.html",
                           maquina=maquina, ordens=ordens, equipe=equipe,
                           filtro_status=filtro_status)


# ── Ordens / Programas ────────────────────────────────────────────

@app.route("/maquinas/<int:mid>/ordens/nova", methods=["GET", "POST"])
def nova_ordem(mid):
    maquina = buscar_maquina(mid)
    equipe  = listar_equipe()
    if request.method == "POST":
        dados = dict(request.form)
        dados["maquina_id"] = mid
        try:
            oid = cadastrar_ordem(dados)
            flash("OP/Programa criado!", "success")
            return redirect(url_for("detalhe_ordem", oid=oid))
        except Exception as e:
            flash(f"Erro: {e}", "error")
    return render_template("form_ordem.html", maquina=maquina, equipe=equipe, item=None)

@app.route("/ordens/<int:oid>")
def detalhe_ordem(oid):
    ordem = buscar_ordem(oid)
    if not ordem:
        flash("Não encontrado.", "error")
        return redirect(url_for("maquinas"))
    ferramentas_op = listar_ferramentas_op(oid)
    ferramentas    = listar_ferramentas()
    equipe         = listar_equipe()
    return render_template("detalhe_ordem.html",
                           ordem=ordem,
                           ferramentas_op=ferramentas_op,
                           ferramentas=ferramentas,
                           equipe=equipe)

@app.route("/ordens/<int:oid>/editar", methods=["GET", "POST"])
def editar_ordem(oid):
    ordem   = buscar_ordem(oid)
    equipe  = listar_equipe()
    maquina = buscar_maquina(ordem["maquina_id"]) if ordem else None
    if request.method == "POST":
        try:
            atualizar_ordem(oid, request.form)
            flash("OP atualizada!", "success")
            return redirect(url_for("detalhe_ordem", oid=oid))
        except Exception as e:
            flash(f"Erro: {e}", "error")
    return render_template("form_ordem.html", maquina=maquina, equipe=equipe, item=ordem)

@app.route("/ordens/<int:oid>/status", methods=["POST"])
def mudar_status_ordem(oid):
    status = request.form.get("status")
    atualizar_status_ordem(oid, status)
    flash("Status atualizado!", "success")
    return redirect(url_for("detalhe_ordem", oid=oid))

@app.route("/ordens/<int:oid>/excluir", methods=["POST"])
def deletar_ordem(oid):
    ordem = buscar_ordem(oid)
    mid = ordem["maquina_id"] if ordem else None
    excluir_ordem(oid)
    flash("OP removida.", "success")
    return redirect(url_for("detalhe_maquina", mid=mid) if mid else url_for("maquinas"))

@app.route("/ordens/<int:oid>/ferramentas/add", methods=["POST"])
def add_ferramenta_op(oid):
    try:
        adicionar_ferramenta_op(oid, request.form)
        flash("Ferramenta adicionada à OP!", "success")
    except Exception as e:
        flash(f"Erro: {e}", "error")
    return redirect(url_for("detalhe_ordem", oid=oid))

@app.route("/ordens/ferramentas/<int:opf_id>/editar", methods=["POST"])
def editar_ferramenta_op_route(opf_id):
    try:
        atualizar_ferramenta_op(opf_id, request.form)
        flash("Item atualizado!", "success")
    except Exception as e:
        flash(f"Erro: {e}", "error")
    oid = request.form.get("ordem_id")
    return redirect(url_for("detalhe_ordem", oid=oid))

@app.route("/ordens/ferramentas/<int:opf_id>/excluir", methods=["POST"])
def excluir_ferramenta_op_route(opf_id):
    oid = request.form.get("ordem_id")
    excluir_ferramenta_op(opf_id)
    flash("Item removido da OP.", "success")
    return redirect(url_for("detalhe_ordem", oid=oid))


# ══════════════════════════════════════════════════════════════════
#  ALERTAS (API)
# ══════════════════════════════════════════════════════════════════

@app.route("/api/alertas/count")
def api_alertas_count():
    total = len(ferramentas_estoque_baixo()) + len(materiais_estoque_baixo())
    return jsonify({"count": total})


# ══════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    init_db()
    print("✅ Setup Inteligente v2.0 inicializado.")
    print("🚀 Rodando em http://127.0.0.1:5000")
    app.run(debug=True)
