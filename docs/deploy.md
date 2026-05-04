# Guía de Despliegue — GameLytiq

Instrucciones para desplegar GameLytiq en un VPS Ubuntu/Debian con Docker.

---

## Requisitos del servidor

- Ubuntu 22.04 LTS o Debian 12 (recomendado)
- 2 GB RAM mínimo (4 GB recomendado)
- 20 GB disco
- Docker Engine 24+ y Docker Compose v2
- Dominio apuntando al servidor (para SSL)

---

## 1. Preparar el servidor

```bash
# Actualizar sistema
sudo apt-get update && sudo apt-get upgrade -y

# Instalar Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
newgrp docker

# Verificar
docker --version
docker compose version
```

---

## 2. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/gamelytiq.git
cd gamelytiq
```

---

## 3. Configurar variables de entorno

```bash
cp .env.example .env
nano .env
```

Valores a cambiar en producción:

```env
POSTGRES_PASSWORD=una-contraseña-segura
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
ANTHROPIC_API_KEY=sk-ant-...
ENVIRONMENT=production
ALLOWED_ORIGINS='["https://app.gamelytiq.com"]'
NEXT_PUBLIC_API_URL=https://api.gamelytiq.com/api/v1
```

> **Nunca** versiones el archivo `.env` en git.

---

## 4. Levantar los servicios

```bash
# Primera vez — construir imágenes y levantar
docker compose up -d --build

# Ver logs
docker compose logs -f backend
docker compose logs -f frontend

# Verificar estado
docker compose ps
```

El entrypoint del backend ejecuta automáticamente `alembic upgrade head` y el seed del usuario admin antes de iniciar uvicorn.

**Credenciales del admin inicial:**
- Email: `admin@gamelytiq.com`
- Password: `gamelytiq2024`

> Cambia la contraseña del admin en el primer inicio de sesión.

---

## 5. Nginx como reverse proxy (recomendado)

Instalar Nginx en el host:

```bash
sudo apt-get install -y nginx certbot python3-certbot-nginx
```

### Configuración Nginx

Crear `/etc/nginx/sites-available/gamelytiq`:

```nginx
# Redirigir HTTP → HTTPS
server {
    listen 80;
    server_name app.gamelytiq.com api.gamelytiq.com;
    return 301 https://$host$request_uri;
}

# Frontend
server {
    listen 443 ssl http2;
    server_name app.gamelytiq.com;

    ssl_certificate     /etc/letsencrypt/live/app.gamelytiq.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/app.gamelytiq.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;

    location / {
        proxy_pass         http://127.0.0.1:3000;
        proxy_http_version 1.1;
        proxy_set_header   Upgrade $http_upgrade;
        proxy_set_header   Connection 'upgrade';
        proxy_set_header   Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}

# Backend API
server {
    listen 443 ssl http2;
    server_name api.gamelytiq.com;

    ssl_certificate     /etc/letsencrypt/live/api.gamelytiq.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.gamelytiq.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;

    client_max_body_size 10M;

    location / {
        proxy_pass         http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header   Host $host;
        proxy_set_header   X-Real-IP $remote_addr;
        proxy_set_header   X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header   X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
    }
}
```

Activar y obtener certificados:

```bash
sudo ln -s /etc/nginx/sites-available/gamelytiq /etc/nginx/sites-enabled/
sudo nginx -t

# Obtener certificados SSL (reemplaza los dominios)
sudo certbot --nginx -d app.gamelytiq.com -d api.gamelytiq.com

sudo systemctl reload nginx
```

---

## 6. Astromesh (agentes de análisis)

Los agentes Astromesh son un proceso separado que llama a las APIs del backend. **No están incluidos en docker-compose** para simplificar el despliegue inicial.

### Opción A — Ejecutar manualmente en el servidor

```bash
# Instalar Astromesh en el servidor según su documentación oficial
# Luego ejecutar apuntando al backend desplegado:

cd astromesh
astromesh run --agents-dir config/agents --providers-dir config/providers
```

### Opción B — Ejecutar como servicio systemd

Crear `/etc/systemd/system/gamelytiq-astromesh.service`:

```ini
[Unit]
Description=GameLytiq Astromesh Agents
After=network.target docker.service

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/gamelytiq/astromesh
ExecStart=astromesh run --agents-dir config/agents --providers-dir config/providers
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable gamelytiq-astromesh
sudo systemctl start gamelytiq-astromesh
sudo journalctl -u gamelytiq-astromesh -f
```

---

## 7. Operaciones comunes

### Actualizar a nueva versión

```bash
git pull origin main
docker compose up -d --build
```

Las migraciones se ejecutan automáticamente al reiniciar el backend.

### Ver logs

```bash
docker compose logs -f              # todos los servicios
docker compose logs -f backend      # solo backend
docker compose logs --tail=100 backend
```

### Acceder a la base de datos

```bash
docker compose exec db psql -U gamelytiq gamelytiq
```

### Backup de la base de datos

```bash
docker compose exec db pg_dump -U gamelytiq gamelytiq > backup_$(date +%Y%m%d).sql
```

### Restaurar backup

```bash
cat backup_20240101.sql | docker compose exec -T db psql -U gamelytiq gamelytiq
```

### Reiniciar un servicio

```bash
docker compose restart backend
docker compose restart frontend
```

---

## 8. Firewall recomendado

```bash
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
# NO abrir 8000 ni 3000 directamente — Nginx hace el proxy
sudo ufw enable
```

---

## 9. Variables de entorno — referencia completa

| Variable | Descripción | Valor por defecto |
|---|---|---|
| `POSTGRES_USER` | Usuario de PostgreSQL | `gamelytiq` |
| `POSTGRES_PASSWORD` | Contraseña de PostgreSQL | `gamelytiq` |
| `POSTGRES_DB` | Nombre de la base de datos | `gamelytiq` |
| `SECRET_KEY` | Clave para firmar JWT | *(requerida)* |
| `ANTHROPIC_API_KEY` | API key de Anthropic | *(requerida)* |
| `ENVIRONMENT` | `development` o `production` | `development` |
| `LOG_LEVEL` | `DEBUG`, `INFO`, `WARNING` | `INFO` |
| `ALLOWED_ORIGINS` | JSON array de orígenes CORS | `["http://localhost:3000"]` |
| `NEXT_PUBLIC_API_URL` | URL del backend desde el navegador | `http://localhost:8000/api/v1` |

> En `production`, FastAPI deshabilita `/docs` y `/redoc` automáticamente.
