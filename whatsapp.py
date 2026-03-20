# =============================================================
#  whatsapp.py — Envio de mensagens via CallMeBot
#  Suporte a múltiplos destinatários
# =============================================================

import urllib.request
import urllib.parse
import urllib.error
import time
import logging
from config import WHATSAPP_RECIPIENTS

logger = logging.getLogger(__name__)


def enviar_mensagem(texto: str, phone: str, apikey: str) -> bool:
    """
    Envia uma mensagem WhatsApp via CallMeBot para um número específico.
    Retorna True se enviado com sucesso.
    """
    if not apikey or apikey.startswith("SUA_CHAVE"):
        logger.warning(f"CallMeBot API KEY não configurada para {phone}. Mensagem não enviada.")
        print(f"[WHATSAPP SIMULADO → {phone}] {texto[:80]}...")
        return False

    texto_encoded = urllib.parse.quote(texto)
    url = (
        f"https://api.callmebot.com/whatsapp.php"
        f"?phone={phone}&text={texto_encoded}&apikey={apikey}"
    )
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MetodoMonitor/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="ignore")
            if "Message sent" in body or resp.status == 200:
                logger.info(f"WhatsApp enviado com sucesso para {phone}.")
                return True
            else:
                logger.error(f"CallMeBot resposta inesperada ({phone}): {body[:200]}")
                return False
    except Exception as e:
        logger.error(f"Erro ao enviar WhatsApp para {phone}: {e}")
        return False


def enviar_para_todos(texto: str) -> bool:
    """
    Envia o texto para TODOS os destinatários configurados em WHATSAPP_RECIPIENTS.
    Aguarda 3s entre cada envio para não sobrecarregar a API.
    """
    sucesso_geral = True
    for i, dest in enumerate(WHATSAPP_RECIPIENTS):
        ok = enviar_mensagem(texto, dest["phone"], dest["apikey"])
        if not ok:
            sucesso_geral = False
        if i < len(WHATSAPP_RECIPIENTS) - 1:
            time.sleep(3)
    return sucesso_geral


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
    Envia notificação WhatsApp com os novos imóveis para TODOS os destinatários.
    Quebra em múltiplas mensagens se o texto for muito longo.
    """
    if not novos:
        return True

    msg = montar_mensagem_novos(novos)
    LIMITE = 900  # chars por mensagem (limite seguro da CallMeBot)

    if len(msg) <= LIMITE:
        return enviar_para_todos(msg)

    # Quebrar em partes e enviar cada parte para todos
    partes = []
    parte_atual = ""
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
        ok = enviar_para_todos(parte)
        if not ok:
            sucesso = False
        if i < len(partes):
            time.sleep(5)  # pausa entre partes

    return sucesso
