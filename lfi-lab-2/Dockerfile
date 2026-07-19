FROM php:8.3-apache

# Unlike Bacain (lfi-lab, nginx+php-fpm), this lab uses plain mod_php on
# Apache — same LFI bug pattern, but the log-poisoning case here targets
# Apache's own access log instead of nginx's. Debian's apache2 package
# already logs the "combined" format (which includes the User-Agent
# header verbatim) to ${APACHE_LOG_DIR}/access.log out of the box via the
# default site's CustomLog directive — no config change needed to make
# that case work, unlike Bacain which had to declare it explicitly.

COPY public/ /var/www/html/

# The base php:8.3-apache image ships access.log/error.log as symlinks to
# /dev/stdout//dev/stderr (so `docker logs` shows them) — standard
# container practice, but it means there is no real, seekable file on
# disk for the log-poisoning case to target: include()-ing /dev/stdout
# reads whatever's currently flowing through the container's own stdout
# fd, not past request history. Replaced with a real file instead, and
# created www-data-owned up front (Apache's master process opens this as
# root before dropping its workers to www-data, so a log Apache created
# itself would be root-owned and unreadable by mod_php code running as
# www-data — which would make both the log-poisoning include() and
# reset.php's truncation impossible).
RUN rm -f /var/log/apache2/access.log \
    && touch /var/log/apache2/access.log \
    && chown www-data:www-data /var/log/apache2/access.log \
    && chown -R www-data:www-data /var/www/html

EXPOSE 80
