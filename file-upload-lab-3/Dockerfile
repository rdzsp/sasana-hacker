FROM php:8.3-apache

RUN apt-get update \
    && apt-get install -y --no-install-recommends libsqlite3-dev \
    && rm -rf /var/lib/apt/lists/* \
    && docker-php-ext-install pdo pdo_sqlite

# Same upload-size bump as the other two File Upload labs.
RUN { \
        echo 'upload_max_filesize = 5M'; \
        echo 'post_max_size = 6M'; \
    } > /usr/local/etc/php/conf.d/uploads.ini

# Intentionally vulnerable, on top of the plain unrestricted-upload flaw
# the other two File Upload labs have: this app never links to a CV once
# it's uploaded (no <img>/<a href="uploads/...">  anywhere in its own
# HTML, unlike Fotoin/Simpanin), and directory listing (mod_autoindex) is
# turned on for uploads/ -- so finding a file here means brute-forcing
# for the uploads/ directory itself (it's not linked from the site nav
# either), then just browsing what autoindex shows once you're in it.
# See public/upload.php for the actual (missing) validation.
#
# -FancyIndexing drops mod_autoindex's icon column entirely (each icon is
# an absolute /icons/... image src Apache generates from its own,
# proxy-unaware view of the URL tree — see the nginx.conf comment on this
# lab's location block for the same problem with the "Parent Directory"
# link, which nginx's sub_filter fixes instead since it's just a plain
# link, not an image).
RUN a2enmod autoindex \
    && { \
        echo '<Directory "/var/www/html/uploads">'; \
        echo '    Options +Indexes'; \
        echo '    IndexOptions -FancyIndexing'; \
        echo '    Require all granted'; \
        echo '</Directory>'; \
    } > /etc/apache2/conf-available/uploads-listing.conf \
    && a2enconf uploads-listing

COPY public/ /var/www/html/

RUN mkdir -p /var/www/html/uploads/cv /var/www/data \
    && chown -R www-data:www-data /var/www/html/uploads /var/www/data \
    && chmod -R 775 /var/www/html/uploads /var/www/data

EXPOSE 80
