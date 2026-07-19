FROM php:8.3-apache

RUN apt-get update \
    && apt-get install -y --no-install-recommends libsqlite3-dev openssh-server \
    && rm -rf /var/lib/apt/lists/* \
    && docker-php-ext-install pdo pdo_sqlite

# Same upload-size bump as the other File Upload labs.
RUN { \
        echo 'upload_max_filesize = 5M'; \
        echo 'post_max_size = 6M'; \
    } > /usr/local/etc/php/conf.d/uploads.ini

# --- Intentionally vulnerable SSH setup, the whole point of this lab ---
# www-data (the account this PHP app itself runs as) is given a real
# login shell and a writable ~/.ssh it doesn't need for anything Apache
# does — a hardened server would leave it as the nologin shell / no home
# directory it gets by default. Combined with the path-traversal upload
# sink in public/upload.php, this is what turns "upload an image" into
# full RCE: an attacker doesn't need Apache to ever execute a file they
# upload (the extension blocklist in upload.php stops that path) — they
# just need to write ONE file, their own SSH public key, to
# ~www-data/.ssh/authorized_keys, then log in directly.
RUN mkdir -p /run/sshd \
    && ssh-keygen -A \
    && usermod -s /bin/bash www-data \
    && mkdir -p /var/www/.ssh \
    && touch /var/www/.ssh/authorized_keys \
    && chown -R www-data:www-data /var/www/.ssh \
    && chmod 700 /var/www/.ssh \
    && chmod 600 /var/www/.ssh/authorized_keys

# Intentionally vulnerable app: public/upload.php blocks .php and other
# server-side script extensions by name, but the filename itself is used
# completely as-is otherwise -- no basename(), no path sanitization, no
# renaming -- so "../" sequences in it are honored by the filesystem
# exactly like they would be from a shell. A filename with no extension
# at all (like "../../.ssh/authorized_keys") never matches the blocklist
# in the first place, and lands wherever its path says to.
COPY public/ /var/www/html/

RUN mkdir -p /var/www/html/uploads /var/www/data \
    && chown -R www-data:www-data /var/www/html/uploads /var/www/data \
    && chmod 775 /var/www/html/uploads /var/www/data

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 80 22
ENTRYPOINT ["/entrypoint.sh"]
