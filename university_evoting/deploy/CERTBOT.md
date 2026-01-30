# Certbot quick start (with the provided nginx.conf.template)

1) Create webroot for ACME challenges on the host:
   ```
   mkdir -p /var/www/certbot
   ```

2) Run certbot in webroot mode (replace example.com):
   ```
   certbot certonly --webroot -w /var/www/certbot -d example.com -d www.example.com
   ```

3) Update nginx.conf.template:
   - Set `server_name example.com www.example.com;`
   - Add SSL section:
     ```
     listen 443 ssl;
     ssl_certificate /etc/letsencrypt/live/example.com/fullchain.pem;
     ssl_certificate_key /etc/letsencrypt/live/example.com/privkey.pem;
     ssl_protocols TLSv1.2 TLSv1.3;
     ssl_ciphers HIGH:!aNULL:!MD5;
     add_header Strict-Transport-Security "max-age=31536000" always;
     ```

4) Redirect HTTP to HTTPS:
   Add a server block on :80 that returns 301 to https://$host$request_uri.

5) Reload nginx after copying the certs into the container (bind-mount /etc/letsencrypt and /var/www/certbot).

6) Set up auto-renew (host cron):
   ```
   0 3 * * * /usr/bin/certbot renew --quiet && docker compose -f docker-compose.prod.yml exec nginx nginx -s reload
   ```
