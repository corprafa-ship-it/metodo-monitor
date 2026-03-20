# 🏠 Monitor de Concorrência — Método Imóveis

Sistema de monitoramento automático de imóveis cadastrados nos sites concorrentes,
com painel web e alertas via **WhatsApp**.

---

## 📋 Sites Monitorados

| Site | URL |
|------|-----|
| Guararema Imóveis | guararemaimoveis.com.br |
| Felipe Fraguito | felipefraguito.com.br |
| Felipe Rodrigues Imóveis | imoveisfeliperodrigues.com.br |
| Rosa Maria Imóveis | rosamariaimoveis.com.br |
| Simone Campagnoli | simonecampagnoli.com.br |
| Método Imóveis | metodoimoveis.com.br |
| Rosiane Paulo Imóveis | rosianepaulo.com.br |
| Habitar Imóveis | imobiliariahabitar.net |

---

## 🚀 Instalação no VPS (Ubuntu 20.04 / 22.04)

### Passo 1 — Copiar arquivos para o VPS

```bash
# No seu computador, compacte a pasta e envie para o VPS
scp -r metodo-monitor/ usuario@IP_DO_VPS:/tmp/

# Acesse o VPS
ssh usuario@IP_DO_VPS
cd /tmp/metodo-monitor
```

### Passo 2 — Rodar o setup automático

```bash
chmod +x setup_vps.sh
sudo bash setup_vps.sh
```

Isso instala automaticamente:
- Python + dependências
- Serviço systemd (dashboard sempre online)
- Cron job (verificação diária às 08:00)
- Nginx (proxy reverso na porta 80)

---

## 📱 Configurar WhatsApp (CallMeBot — GRATUITO)

### Passo 1 — Ativar o número no CallMeBot

1. Adicione o número **+34 644 59 62 39** aos seus contatos do WhatsApp (salve como "CallMeBot")
2. Envie a seguinte mensagem para esse contato:
   ```
   I allow callmebot to send me messages
   ```
3. Aguarde a resposta — você receberá sua **API Key** por WhatsApp

### Passo 2 — Configurar no sistema

```bash
nano /opt/metodo-monitor/config.py
```

Altere a linha:
```python
CALLMEBOT_API_KEY = "SUA_CHAVE_AQUI"
```
→ Substitua pelo código recebido (ex: `"123456"`)

### Passo 3 — Testar

```bash
cd /opt/metodo-monitor
venv/bin/python -c "from whatsapp import enviar_mensagem; enviar_mensagem('✅ Teste do Monitor Método Imóveis funcionando!')"
```

---

## 🖥️ Uso do Painel

Acesse no navegador: `http://IP_DO_SEU_VPS`

| Função | Descrição |
|--------|-----------|
| **Painel Principal** | Novos imóveis detectados hoje, estatísticas |
| **Verificar Agora** | Dispara verificação manual imediata |
| **Histórico** | Todos os imóveis por período e site |

---

## ⚙️ Comandos Úteis no VPS

```bash
# Ver logs em tempo real
tail -f /opt/metodo-monitor/monitor.log

# Rodar verificação manualmente
cd /opt/metodo-monitor && venv/bin/python scraper.py

# Reiniciar o dashboard
sudo systemctl restart metodo-monitor

# Ver status do serviço
sudo systemctl status metodo-monitor

# Alterar horário da verificação automática (padrão: 08:00)
sudo nano /etc/crontab
```

---

## 📁 Estrutura dos Arquivos

```
metodo-monitor/
├── config.py         ← ⭐ Configurações (API Key WhatsApp, etc.)
├── scraper.py        ← Motor de scraping
├── database.py       ← Banco de dados SQLite
├── whatsapp.py       ← Envio de mensagens
├── app.py            ← Dashboard Web (Flask)
├── requirements.txt  ← Dependências Python
├── setup_vps.sh      ← Script de instalação automática
├── templates/
│   ├── index.html    ← Página principal
│   └── historico.html
└── static/
    └── style.css
```

---

## 🔧 Personalização

### Adicionar novo site para monitorar

Edite `config.py` e adicione na lista `SITES`:

```python
{
    "nome": "Nome da Imobiliária",
    "url_lista": "https://site.com.br/imoveis",
    "dominio": "site.com.br",
    "padrao_link": r"/imovel/[a-z0-9\-]+/",
    "seletor_card": None,
    "seletor_link": "a[href*='/imovel/']",
    "paginas": 1,
},
```

### Alterar horário da verificação automática

```bash
sudo nano /etc/crontab
# Altere a linha: 0 8 * * * → ex: 0 7 * * * para 07:00
```

---

## 🆘 Suporte / Problemas

- **WhatsApp não chega**: Verifique se ativou o CallMeBot e se a API key está correta em `config.py`
- **Site não está sendo monitorado**: Verifique o `monitor.log` para erros de acesso
- **Painel não abre**: `sudo systemctl status metodo-monitor` para ver o erro
