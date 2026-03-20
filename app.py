# =============================================================
#  app.py — Dashboard Web (Flask) + Agendador 8:30 BRT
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


# ───────────────────────────────────────────────────────────────
#  AGENDADOR DIÁRIO 8:30 BRT (APScheduler)
#  Roda o scraper automaticamente todo dia às 8:30 horário Brasília
# ───────────────────────────────────────────────────────────────

def _rodar_monitoramento_agendado():
    """Função chamada pelo agendador todo dia às 8:30 BRT."""
    import subprocess, sys, os, logging
    logging.getLogger(__name__).info("[AGENDADOR] Iniciando monitoramento automático 8:30 BRT...")
    subprocess.Popen(
        [sys.executable, "scraper.py"],
        cwd=os.path.dirname(os.path.abspath(__file__)),
    )


def _iniciar_agendador():
    """Configura e inicia o APScheduler com job diário às 8:30 BRT."""
    try:
        from apscheduler.schedulers.background import BackgroundScheduler
        import pytz

        tz_brasilia = pytz.timezone("America/Sao_Paulo")
        scheduler = BackgroundScheduler(timezone=tz_brasilia)
        scheduler.add_job(
            _rodar_monitoramento_agendado,
            trigger="cron",
            hour=8,
            minute=30,
            timezone=tz_brasilia,
            id="monitor_diario",
            replace_existing=True,
        )
        scheduler.start()

        import logging
        logging.getLogger(__name__).info(
            "[AGENDADOR] ✅ Job diário agendado para 08:30 (Horário de Brasília)"
        )
        return scheduler
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"[AGENDADOR] Erro ao iniciar scheduler: {e}")
        return None


def _iniciar_keepalive(app_url: str):
    """
    Ping periódico (a cada 14 min) para manter o Render free tier ativo.
    Sem isso, o servidor dorme após ~50s de inatividade e perde o agendador.
    """
    import threading
    import urllib.request
    import time
    import logging

    log = logging.getLogger(__name__)

    def _ping():
        while True:
            time.sleep(14 * 60)  # a cada 14 minutos
            try:
                urllib.request.urlopen(f"{app_url}/login", timeout=10)
                log.info("[KEEPALIVE] Ping OK — servidor ativo.")
            except Exception as e:
                log.warning(f"[KEEPALIVE] Ping falhou: {e}")

    t = threading.Thread(target=_ping, daemon=True)
    t.start()
    log.info(f"[KEEPALIVE] Thread iniciada. Ping a cada 14 min em {app_url}/login")


# ───────────────────────────────────────────
#  INICIALIZAÇÃO
# ───────────────────────────────────────────

if __name__ == "__main__":
    import os
    init_db()
    port = int(os.environ.get("PORT", FLASK_PORT))
    app.run(host=FLASK_HOST, port=port, debug=False)

else:
    # Quando iniciado pelo Gunicorn (Render.com)
    import os
    init_db()

    # URL pública do Render para o keep-alive
    _render_url = os.environ.get("RENDER_EXTERNAL_URL", "https://metodo-monitor.onrender.com")

    _iniciar_agendador()
    _iniciar_keepalive(_render_url)
