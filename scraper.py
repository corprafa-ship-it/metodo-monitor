# =============================================================
#  scraper.py — Motor de scraping dos sites concorrentes
# =============================================================

import re
import time
import logging
import urllib.request
import urllib.parse
from typing import List, Dict, Optional

try:
    from bs4 import BeautifulSoup
except ImportError:
    raise SystemExit("Execute: pip install beautifulsoup4 requests")

from config import SITES
from database import (
    init_db, imovel_existe, salvar_imovel,
    buscar_nao_notificados, marcar_notificados,
    registrar_verificacao,
)
from whatsapp import notificar_novos

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("monitor.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


def fetch_html(url: str, timeout: int = 20) -> Optional[str]:
    """Baixa o HTML de uma URL com retry."""
    for tentativa in range(3):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                charset = resp.headers.get_content_charset() or "utf-8"
                return resp.read().decode(charset, errors="replace")
        except Exception as e:
            logger.warning(f"Tentativa {tentativa+1}/3 falhou para {url}: {e}")
            time.sleep(2 * (tentativa + 1))
    return None


def normalizar_url(href: str, base_url: str) -> str:
    """Garante que a URL seja absoluta."""
    href = href.strip()
    if href.startswith("http"):
        return href
    parsed = urllib.parse.urlparse(base_url)
    base = f"{parsed.scheme}://{parsed.netloc}"
    if href.startswith("/"):
        return base + href
    return base + "/" + href


def extrair_links_imoveis(html: str, site: Dict, base_url: str) -> List[Dict]:
    """Extrai todos os links de imóveis de uma página HTML."""
    soup = BeautifulSoup(html, "html.parser")
    links_encontrados = []
    vistos = set()

    seletor = site.get("seletor_link", "a[href]")
    padrao = site.get("padrao_link")

    for tag in soup.select(seletor):
        href = tag.get("href", "")
        if not href or href in ("#", "javascript:void(0)"):
            continue

        url_abs = normalizar_url(href, base_url)

        # Filtrar pelo domínio correto
        if site["dominio"] not in url_abs:
            continue

        # Filtrar pelo padrão regex da URL de imóvel
        if padrao and not re.search(padrao, url_abs):
            continue

        # Deduplicar
        url_clean = url_abs.split("?")[0].rstrip("/")
        if url_clean in vistos:
            continue
        vistos.add(url_clean)

        # Tentar extrair título do card pai
        titulo = None
        pai = tag.find_parent(["article", "div", "li", "section"])
        if pai:
            for sel in ["h1", "h2", "h3", "h4", ".titulo", ".title", ".property-title"]:
                el = pai.select_one(sel)
                if el and el.get_text(strip=True):
                    titulo = el.get_text(strip=True)[:120]
                    break

        links_encontrados.append({
            "url": url_abs,
            "titulo": titulo,
        })

    return links_encontrados


def extrair_links_sitemap(sitemap_url: str, dominio: str, padrao: str = None) -> List[Dict]:
    """Extrai links de um XML sitemap."""
    html = fetch_html(sitemap_url)
    if not html:
        return []
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, "lxml-xml")
        locs = [loc.text.strip() for loc in soup.find_all("loc")]
        resultado = []
        vistos = set()
        for url in locs:
            if dominio not in url:
                continue
            if padrao and not re.search(padrao, url):
                continue
            url_clean = url.split("?")[0].rstrip("/")
            if url_clean in vistos:
                continue
            vistos.add(url_clean)
            resultado.append({"url": url, "titulo": None})
        return resultado
    except Exception as e:
        logger.error(f"Erro ao parsear sitemap {sitemap_url}: {e}")
        return []


def extrair_links_sitemap_index(sitemap_index_url: str, sub_padrao: str, dominio: str, link_padrao: str) -> List[Dict]:
    """Extrai links de um sitemap index, seguindo os sub-sitemaps relevantes."""
    html = fetch_html(sitemap_index_url)
    if not html:
        return []
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, "lxml-xml")
        sub_urls = [loc.text.strip() for loc in soup.find_all("loc") if re.search(sub_padrao, loc.text)]
        logger.info(f"  Sitemap index: {len(sub_urls)} sub-sitemaps encontrados")

        todos = []
        for sub_url in sub_urls:
            links = extrair_links_sitemap(sub_url, dominio, link_padrao)
            todos.extend(links)
            time.sleep(0.5)  # pausa respeitosa
        return todos
    except Exception as e:
        logger.error(f"Erro ao processar sitemap index {sitemap_index_url}: {e}")
        return []


def scrape_site(site: Dict) -> Dict:
    """
    Faz o scraping completo de um site.
    Retorna dict com: novos, total, erro
    """
    nome = site["nome"]
    url_lista = site["url_lista"]
    logger.info(f"▶ Iniciando scraping: {nome}")

    # --- Estratégia 1: Sitemap index (e.g., Método Imóveis) ---
    if site.get("sitemap_index_url"):
        links = extrair_links_sitemap_index(
            site["sitemap_index_url"],
            site.get("sitemap_padrao", r"/imovel/"),
            site["dominio"],
            site.get("padrao_link", r"/imovel/"),
        )
    # --- Estratégia 2: Sitemap simples (e.g., Felipe Rodrigues, Habitar) ---
    elif site.get("sitemap_url"):
        links = extrair_links_sitemap(
            site["sitemap_url"],
            site["dominio"],
            site.get("padrao_link"),
        )
    # --- Estratégia 3: Scraping HTML padrão ---
    else:
        html = fetch_html(url_lista)
        if html is None:
            msg = f"Falha ao acessar {url_lista}"
            logger.error(msg)
            registrar_verificacao(nome, 0, 0, status="erro", erro=msg)
            return {"novos": [], "total": 0, "erro": msg}
        links = extrair_links_imoveis(html, site, url_lista)

    if not links and not site.get("sitemap_url") and not site.get("sitemap_index_url"):
        # Fallback: tentar HTML se estratégia principal falhou
        pass
    logger.info(f"  {nome}: {len(links)} links encontrados")

    novos = []
    for item in links:
        url = item["url"]
        if not imovel_existe(url):
            inserido = salvar_imovel(
                site_nome=nome,
                site_url=url_lista,
                imovel_url=url,
                titulo=item.get("titulo"),
            )
            if inserido:
                novos.append({
                    "site_nome": nome,
                    "site_url": url_lista,
                    "imovel_url": url,
                    "titulo": item.get("titulo"),
                })
                logger.info(f"  ✨ NOVO: {url}")

    registrar_verificacao(nome, len(links), len(novos))
    logger.info(f"  {nome}: {len(novos)} novos imóveis")
    return {"novos": novos, "total": len(links), "erro": None}


def rodar_monitoramento():
    """Executa o monitoramento completo em todos os sites."""
    logger.info("=" * 60)
    logger.info("🚀 Iniciando rodada de monitoramento")
    logger.info("=" * 60)

    init_db()
    todos_novos = []

    for site in SITES:
        try:
            resultado = scrape_site(site)
            todos_novos.extend(resultado["novos"])
        except Exception as e:
            logger.exception(f"Erro inesperado em {site['nome']}: {e}")
        time.sleep(3)  # pausa entre sites para não sobrecarregar

    logger.info(f"\n{'='*60}")
    logger.info(f"✅ Monitoramento concluído. Total de novos: {len(todos_novos)}")

    if todos_novos:
        logger.info("📱 Enviando notificação WhatsApp...")
        ok = notificar_novos(todos_novos)
        if ok:
            ids = []
            # Buscar IDs dos não notificados e marcá-los
            nao_notif = buscar_nao_notificados()
            ids = [r["id"] for r in nao_notif]
            marcar_notificados(ids)
            logger.info(f"  WhatsApp enviado e {len(ids)} imóvel(is) marcado(s).")
        else:
            logger.warning("  Falha no envio do WhatsApp.")
    else:
        logger.info("  Nenhum imóvel novo encontrado hoje.")

    logger.info("=" * 60)
    return todos_novos


if __name__ == "__main__":
    rodar_monitoramento()
