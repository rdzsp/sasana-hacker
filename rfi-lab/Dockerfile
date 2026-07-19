FROM php:8.3-apache

# First RFI lab ("Temain") — a "load your profile theme from a URL"
# feature whose include() never distinguishes a local path from a
# remote one. PHP ships with allow_url_fopen=On but allow_url_include=Off
# by default, which would normally make a URL here fail outright — this
# lab deliberately flips allow_url_include back on, modelling the real
# (if increasingly rare) production misconfiguration that a "theme/
# plugin from URL" feature like this one is exactly the kind of thing
# that used to justify enabling it in the first place.
RUN { \
        echo 'allow_url_include = On'; \
        echo 'allow_url_fopen = On'; \
    } > /usr/local/etc/php/conf.d/rfi.ini

COPY public/ /var/www/html/

EXPOSE 80
