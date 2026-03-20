# =============================================================
#  app.py — Dashboard Web (Flask) com autenticação por senha
# =============================================================

from flask import (
    Flask, render_template, jsonify, request,
    redirect, url_for, session, make_response
)
from functools import wraps
from datetime import datetime, timedelta
from database import (
    init_db, buscar_novos_do_dia, buscar_todos,
    buscar_verificacoes, estatisticas,
)
from config import FLASK_HOST, FLASK_PORT, SECRET_KEY, SITES

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.permanent_session_lifetime = timedelta(hours=8)

# ───────────────────────────────────────────
#  SENHA DE ACESSO
# ───────────────────────────────────────────
SENHA_ACESSO = "MONITOR @123"


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("autenticado"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


# ───────────────────────────────────────────
#  ROTAS DE AUTENTICAÇÃO
# ───────────────────────────────────────────

@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("autenticado"):
        return redirect(url_for("index"))

    erro = None
    if request.method == "POST":
        senha = request.form.get("senha", "")
        if senha == SENHA_ACESSO:
            session.permanent = True
            session["autenticado"] = True
            return redirect(url_for("index"))
        else:
            erro = "Senha incorreta. Tente novamente."

    return render_template("login.html", erro=erro)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ───────────────────────────────────────────
#  ROTAS PRINCIPAIS (protegidas)
# ───────────────────────────────────────────

@app.route("/")
@login_required
def index():
    data_hoje = datetime.now().strftime("%Y-%m-%d")
    novos_hoje = buscar_novos_do_dia(data_hoje)
    stats = estatisticas()
    sites_monitorados = [s["nome"] for s in SITES]
    return render_template(
        "index.html",
        novos_hoje=novos_hoje,
        stats=stats,
        sites_monitorados=sites_monitorados,
        data_hoje=datetime.now().strftime("%d/%m/%Y"),
    )


@app.route("/historico")
@login_required
def historico():
    dias = int(request.args.get("dias", 7))
    site_filtro = request.args.get("site", "")
    todos = buscar_todos(limit=500)
    if site_filtro:
        todos = [r for r in todos if r["site_nome"] == site_filtro]
    corte = (datetime.now() - timedelta(days=dias)).strftime("%Y-%m-%d")
    todos = [r for r in todos if r["descoberto"] >= corte]
    sites_monitorados = [s["nome"] for s in SITES]
    return render_template(
        "historico.html",
        imoveis=todos,
        sites_monitorados=sites_monitorados,
        dias=dias,
        site_filtro=site_filtro,
    )


@app.route("/api/stats")
@login_required
def api_stats():
    return jsonify(estatisticas())


@app.route("/api/novos")
@login_required
def api_novos():
    data = request.args.get("data", datetime.now().strftime("%Y-%m-%d"))
    return jsonify(buscar_novos_do_dia(data))


@app.route("/api/verificacoes")
@login_required
def api_verificacoes():
    return jsonify(buscar_verificacoes(limit=100))


@app.route("/rodar-agora", methods=["POST"])
@login_required
def rodar_agora():
    try:
        import subprocess, sys, os
        subprocess.Popen(
            [sys.executable, "scraper.py"],
            cwd=os.path.dirname(os.path.abspath(__file__)),
        )
        return jsonify({"ok": True, "msg": "✅ Monitoramento iniciado! Aguarde ~2 minutos e recarregue a página."})
    except Exception as e:
        return jsonify({"ok": False, "msg": str(e)}), 500


# ───────────────────────────────────────────
#  INICIALIZAÇÃO
# ───────────────────────────────────────────

if __name__ == "__main__":
    import os
    init_db()
    port = int(os.environ.get("PORT", FLASK_PORT))
    app.run(host=FLASK_HOST, port=port, debug=False)
