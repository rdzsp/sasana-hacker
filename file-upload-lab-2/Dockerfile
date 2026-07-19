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

# Same reasoning as file-upload-lab (Fotoin): Apache doesn't know it's
# reached via /labs/file-upload/simpanin/ (nginx strips that prefix), so
# its automatic directory-slash redirect is missing that prefix — fixed
# on the nginx side via proxy_redirect instead of disabled here, see
# nginx.conf.

# Intentionally vulnerable app: same underlying flaw as file-upload-lab
# (Fotoin) -- Apache + mod_php execute any .php file under the document
# root, including inside uploads/ -- but this app adds a Content-Type
# check first. See public/upload.php for exactly why that check doesn't
# actually stop anything.
COPY public/ /var/www/html/

RUN mkdir -p /var/www/html/uploads /var/www/data \
    && chown -R www-data:www-data /var/www/html/uploads /var/www/data \
    && chmod 775 /var/www/html/uploads /var/www/data

EXPOSE 80
