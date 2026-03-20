# =============================================================
#  whatsapp.py — Envio de mensagens via CallMeBot
# =============================================================

import urllib.request
import urllib.parse
import urllib.error
import time
import logging
from config import WHATSAPP_PHONE, CALLMEBOT_API_KEY

logger = logging.getLogger(__name__)


def enviar_mensagem(texto: str) -> bool:
    """
    Envia uma mensagem WhatsApp via CallMeBot.
    Retorna True se enviado com sucesso.
    """
    if CALLMEBOT_API_KEY == "SUA_CHAVE_AQUI":
        logger.warning("CallMeBot API KEY não configurada. Mensagem não enviada.")
        print(f"[WHATSAPP - SIM. NÃO ENVIADO] {texto}")
        return False

    texto_encoded = urllib.parse.quote(texto)
    url = (
        f"https://api.callmebot.com/whatsapp.php"
        f"?phone={WHATSAPP_PHONE}&text={texto_encoded}&apikey={CALLMEBOT_API_KEY}"
    )
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MetodoMonitor/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="ignore")
            if "Message sent" in body or resp.status == 200:
                logger.info("WhatsApp enviado com sucesso.")
                return True
            else:
                logger.error(f"CallMeBot resposta inesperada: {body[:200]}")
                return False
    except Exception as e:
        logger.error(f"Erro ao enviar WhatsApp: {e}")
        return False


def montar_mensagem_novos(novos: list) -> str:
    """
    Monta o texto da mensagem com os novos imóveis detectados.
    novos = lista de dicts com keys: site_nome, imovel_url, titulo
    """
    if not novos:
        return ""

    linhas = [f"🏠 *Método Imóveis — Monitor de Concorrência*"]
    linhas.append(f"📅 {__import__('datetime').datetime.now().strftime('%d/%m/%Y %H:%M')}")
    linhas.append(f"🆕 *{len(novos)} novo(s) imóvel(is) detectado(s):*\n")

    # Agrupar por site
    por_site = {}
    for item in novos:
        site = item["site_nome"]
        por_site.setdefault(site, []).append(item)

    for site, items in por_site.items():
        linhas.append(f"📌 *{site}* ({len(items)} imóvel(is))")
        for im in items[:5]:  # máx 5 por site na mensagem
            titulo = im.get("titulo") or "Ver imóvel"
            url = im["imovel_url"]
            linhas.append(f"  • {titulo[:60]}")
            linhas.append(f"    {url}")
        if len(items) > 5:
            linhas.append(f"  ...e mais {len(items)-5} imóvel(is)")
        linhas.append("")

    linhas.append("🔗 Acesse o painel para ver todos os detalhes.")
    return "\n".join(linhas)


def notificar_novos(novos: list) -> bool:
    """
    Envia notificação WhatsApp com os novos imóveis.
    Quebra em múltiplas mensagens se necessário (limite ~4000 chars).
    """
    if not novos:
        return True

    # Mensagem principal
    msg = montar_mensagem_novos(novos)

    # Callmebot tem limite de ~1600 chars na URL; quebramos se necessário
    LIMITE = 900  # chars por mensagem (seguro)
    if len(msg) <= LIMITE:
        return enviar_mensagem(msg)

    # Quebrar em partes
    partes = []
    parte_atual = f"🏠 *Método Monitor* — Parte {{n}}\n\n"
    for linha in msg.split("\n"):
        if len(parte_atual) + len(linha) + 1 > LIMITE:
            partes.append(parte_atual)
            parte_atual = f"🏠 *Método Monitor* (cont.)\n\n{linha}\n"
        else:
            parte_atual += linha + "\n"
    if parte_atual.strip():
        partes.append(parte_atual)

    sucesso = True
    for i, parte in enumerate(partes, 1):
        ok = enviar_mensagem(parte)
        if not ok:
            sucesso = False
        if i < len(partes):
            time.sleep(3)  # aguarda entre mensagens

    return sucesso
