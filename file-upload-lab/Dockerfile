FROM php:8.3-apache

RUN apt-get update \
    && apt-get install -y --no-install-recommends libsqlite3-dev \
    && rm -rf /var/lib/apt/lists/* \
    && docker-php-ext-install pdo pdo_sqlite

# PHP's own defaults (upload_max_filesize=2M) are smaller than the 5M this
# lab's uploads are meant to allow — bumped here to match the
# client_max_body_size raised for this lab in nginx.conf. post_max_size is
# set a bit above upload_max_filesize since a multipart POST also carries
# the other form fields/boundaries around the file itself.
RUN { \
        echo 'upload_max_filesize = 5M'; \
        echo 'post_max_size = 6M'; \
    } > /usr/local/etc/php/conf.d/uploads.ini

# Note: this container has no idea it's reached at
# /labs/file-upload/fotoin/ — nginx strips that prefix before forwarding
# — so Apache's own automatic "add a trailing slash" redirect for
# directory URLs would, left alone, build a Location header missing that
# prefix entirely. Rather than disabling the redirect (which breaks
# relative links *inside* a directory listing, since those resolve
# against whatever the browser's address bar says), this is fixed on the
# nginx side instead — see the proxy_redirect in this lab's location
# block in nginx.conf, which rewrites Apache's Location header to add the
# prefix back before it reaches the browser.

# Intentionally vulnerable app: this is stock Apache + mod_php, which
# executes *any* .php file under the document root — including inside
# uploads/, once a file lands there. See public/upload.php for exactly
# where that gets exploited; nothing extra needs to be configured here to
# make it exploitable, which is itself the point of the lab.
COPY public/ /var/www/html/

RUN mkdir -p /var/www/html/uploads /var/www/data \
    && chown -R www-data:www-data /var/www/html/uploads /var/www/data \
    && chmod 775 /var/www/html/uploads /var/www/data

EXPOSE 80
