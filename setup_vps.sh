#!/bin/bash
# =============================================================
#  setup_vps.sh — Instalação no VPS (Ubuntu 20.04/22.04)
#  Execute como root ou com sudo:
#    chmod +x setup_vps.sh && sudo bash setup_vps.sh
# =============================================================

set -e

PROJETO_DIR="/opt/metodo-monitor"
USUARIO="monitorapp"
PORTA=5000

echo ""
echo "====================================================="
echo " Monitor de Concorrência — Método Imóveis"
echo " Setup automático para VPS Ubuntu"
echo "====================================================="
echo ""

# 1. Atualizar sistema e instalar dependências
echo "[1/7] Atualizando sistema..."
apt-get update -qq
apt-get install -y python3 python3-pip python3-venv nginx curl git -qq

# 2. Criar usuário do sistema (sem login)
echo "[2/7] Criando usuário do sistema '$USUARIO'..."
if ! id "$USUARIO" &>/dev/null; then
    useradd -r -s /bin/false -d "$PROJETO_DIR" "$USUARIO"
fi

# 3. Copiar arquivos do projeto
echo "[3/7] Copiando arquivos do projeto..."
mkdir -p "$PROJETO_DIR"
cp -r . "$PROJETO_DIR/"
chown -R "$USUARIO:$USUARIO" "$PROJETO_DIR"

# 4. Criar ambiente virtual e instalar dependências Python
echo "[4/7] Instalando dependências Python..."
cd "$PROJETO_DIR"
python3 -m venv venv
venv/bin/pip install --quiet --upgrade pip
venv/bin/pip install --quiet -r requirements.txt

# 5. Criar serviço systemd para o dashboard Flask
echo "[5/7] Criando serviço systemd..."
cat > /etc/systemd/system/metodo-monitor.service << EOF
[Unit]
Description=Monitor de Concorrência — Método Imóveis
After=network.target

[Service]
Type=simple
User=$USUARIO
WorkingDirectory=$PROJETO_DIR
ExecStart=$PROJETO_DIR/venv/bin/python app.py
Restart=always
RestartSec=5
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable metodo-monitor
systemctl start metodo-monitor

# 6. Configurar cron job para verificação diária às 08:00
echo "[6/7] Configurando cron job (diário às 08:00)..."
CRON_CMD="0 8 * * * $USUARIO cd $PROJETO_DIR && $PROJETO_DIR/venv/bin/python scraper.py >> $PROJETO_DIR/cron.log 2>&1"
# Remover entrada antiga se existir
grep -v "metodo-monitor" /etc/crontab > /tmp/crontab.tmp || true
echo "$CRON_CMD # metodo-monitor" >> /tmp/crontab.tmp
cp /tmp/crontab.tmp /etc/crontab

# 7. Configurar Nginx como proxy reverso
echo "[7/7] Configurando Nginx..."
cat > /etc/nginx/sites-available/metodo-monitor << EOF
server {
    listen 80;
    server_name _;  # Substitua pelo seu domínio ou IP

    location / {
        proxy_pass http://127.0.0.1:$PORTA;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_read_timeout 120s;
    }

    location /static/ {
        alias $PROJETO_DIR/static/;
        expires 7d;
    }
}
EOF

ln -sf /etc/nginx/sites-available/metodo-monitor /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t && systemctl reload nginx

echo ""
echo "====================================================="
echo " ✅ Instalação concluída com sucesso!"
echo "====================================================="
echo ""
echo " 📌 Próximos passos obrigatórios:"
echo ""
echo " 1. Configure sua chave CallMeBot:"
echo "    nano $PROJETO_DIR/config.py"
echo "    → Altere CALLMEBOT_API_KEY = 'SUA_CHAVE_AQUI'"
echo "    → Instruções para obter a chave: veja o README.md"
echo ""
echo " 2. Acesse o painel no navegador:"
echo "    http://$(curl -s ifconfig.me 2>/dev/null || echo 'SEU-IP-DO-VPS')"
echo ""
echo " 3. Rode a primeira verificação:"
echo "    cd $PROJETO_DIR && venv/bin/python scraper.py"
echo ""
echo " 📅 Verificação automática: todo dia às 08:00 (horário do servidor)"
echo "    Para ajustar: nano /etc/crontab"
echo ""
echo " 🔍 Ver logs:"
echo "    tail -f $PROJETO_DIR/monitor.log"
echo "    systemctl status metodo-monitor"
echo ""
