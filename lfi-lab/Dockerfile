FROM php:8.3-fpm

# Unlike the other PHP labs in this repo (php:8.3-apache), this one needs
# its own nginx in front of php-fpm — the "log poisoning" case is
# specifically about nginx's access log, so the lab needs a real nginx
# access.log to poison, not Apache's.
RUN apt-get update \
    && apt-get install -y --no-install-recommends nginx \
    && rm -rf /var/lib/apt/lists/*

# Debian's nginx package enables its own default site
# (sites-enabled/default, root /var/www/html) alongside conf.d/*.conf —
# left in place, it wins over our own config below for plain "/" requests
# since it's marked default_server.
RUN rm -f /etc/nginx/sites-enabled/default

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY public/ /var/www/html/public/

# Created (rather than left for nginx to create on first start) so its
# ownership is set up front: nginx's master process runs as root and
# opens this file before dropping its workers to the "www-data" user, so a
# freshly-created log would otherwise be root-owned. Owned by www-data
# instead so php-fpm (also running as www-data) can both read it back via
# include() for the log-poisoning case AND truncate it from reset.php —
# nginx keeps appending to the same inode across that truncation (its
# already-open fd is unaffected by the file's size changing underneath
# it), the same way `copytruncate`-style log rotation works.
RUN mkdir -p /var/log/nginx \
    && touch /var/log/nginx/access.log \
    && chown www-data:www-data /var/log/nginx/access.log \
    && chown -R www-data:www-data /var/www/html/public

EXPOSE 80

CMD php-fpm -D && nginx -g "daemon off;"
