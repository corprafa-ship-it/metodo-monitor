# =============================================================
#  config.py — Configurações do Monitor de Concorrência
# =============================================================

# Número WhatsApp que receberá os alertas (com código do país)
WHATSAPP_PHONE = "5511931399991"

# Chave da API CallMeBot — obtenha seguindo as instruções do README
CALLMEBOT_API_KEY = "SUA_CHAVE_AQUI"

# Horário da verificação diária (usado no cron do VPS)
CHECK_TIME = "08:00"  # Horário de Brasília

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
