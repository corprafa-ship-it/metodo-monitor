# =============================================================
#  config.py — Configurações do Monitor de Concorrência
# =============================================================

# ─────────────────────────────────────────────
#  DESTINATÁRIOS WhatsApp (CallMeBot)
#  Cada número precisa da sua própria apikey.
#  Ative em: https://www.callmebot.com/blog/free-api-whatsapp-messages/
# ─────────────────────────────────────────────
WHATSAPP_RECIPIENTS = [
    {"phone": "5511931399991", "apikey": "SUA_CHAVE_AQUI_1"},
    {"phone": "5511941111717", "apikey": "SUA_CHAVE_AQUI_2"},
]

# Retrocompatibilidade (usado em whatsapp.py)
WHATSAPP_PHONE = WHATSAPP_RECIPIENTS[0]["phone"]
CALLMEBOT_API_KEY = WHATSAPP_RECIPIENTS[0]["apikey"]

# Horário da verificação diária automática (Horário de Brasília)
CHECK_TIME = "08:30"

# Sites a monitorar
SITES = [
    {
        "nome": "Guararema Imóveis",
        "url_lista": "https://guararemaimoveis.com.br/p-imoveis-todos-ordenacao-7.html?search[form]=PropertySearch",
        "dominio": "guararemaimoveis.com.br",
        "padrao_link": r"/\d+-[a-z0-9\-\']+\.html",
        "seletor_card": "article.box-result",
        "seletor_link": "a[href$='.html']:not([href='#'])",
        "paginas": 1,
    },
    {
        "nome": "Felipe Fraguito",
        "url_lista": "https://www.felipefraguito.com.br/search-results-6/",
        "dominio": "felipefraguito.com.br",
        "padrao_link": r"/propriedade/[a-z0-9\-]+/",
        "seletor_card": None,
        "seletor_link": "a[href*='/propriedade/']",
        "paginas": 1,
    },
    {
        "nome": "Felipe Rodrigues Imóveis",
        "url_lista": "https://www.imoveisfeliperodrigues.com.br/venda",
        "dominio": "imoveisfeliperodrigues.com.br",
        "padrao_link": r"/imovel/[a-z0-9\-]+/\d+",
        "seletor_card": None,
        "seletor_link": "a[href*='/imovel/']",
        "paginas": 1,
        # Site usa Next.js (JS renderizado) → usa sitemap para rastrear
        "sitemap_url": "https://www.imoveisfeliperodrigues.com.br/sitemap-imoveis.xml",
    },
    {
        "nome": "Rosa Maria Imóveis",
        "url_lista": "https://www.rosamariaimoveis.com.br/todos-imoveis/",
        "dominio": "rosamariaimoveis.com.br",
        "padrao_link": r"/imoveis/[a-z0-9\-]+/",
        "seletor_card": None,
        "seletor_link": "a[href*='/imoveis/']",
        "paginas": 1,
    },
    {
        "nome": "Simone Campagnoli",
        "url_lista": "https://simonecampagnoli.com.br/venda/",
        "dominio": "simonecampagnoli.com.br",
        "padrao_link": r"/imovel/[a-z0-9\-]+/",
        "seletor_card": None,
        "seletor_link": "a[href*='/imovel/']",
        "paginas": 1,
    },
    {
        "nome": "Método Imóveis",
        "url_lista": "https://www.metodoimoveis.com.br/imoveis/a-venda",
        "dominio": "metodoimoveis.com.br",
        "padrao_link": r"/imovel/[a-z0-9\-]+/[A-Z0-9\-]+",
        "seletor_card": None,
        "seletor_link": "a[href*='/imovel/']",
        "paginas": 1,
        # Site usa Next.js com SSR — HTML scraping funciona na primeira página
    },
    {
        "nome": "Rosiane Paulo Imóveis",
        "url_lista": "https://rosianepaulo.com.br/imovel-estado/venda/",
        "dominio": "rosianepaulo.com.br",
        "padrao_link": r"/imovel/[a-z0-9\-]+/",
        "seletor_card": None,
        "seletor_link": "a[href*='/imovel/']",
        "paginas": 1,
    },
    {
        "nome": "Habitar Imóveis",
        "url_lista": "https://www.imobiliariahabitar.net/imoveis/a-venda",
        "dominio": "imobiliariahabitar.net",
        "padrao_link": r"/imovel/[a-z0-9\-]+/[A-Z0-9\-]+",
        "seletor_card": None,
        "seletor_link": "a[href*='/imovel/']",
        "paginas": 1,
        # Site usa mesma plataforma → HTML scraping (lista renderizada no servidor)
        # "sitemap_url" removido — usa scraping HTML padrão
    },
]

# Flask
FLASK_HOST = "0.0.0.0"
FLASK_PORT = 5000
SECRET_KEY = "metodo-monitor-2024-secret"

# Banco de dados
DB_PATH = "monitor.db"
