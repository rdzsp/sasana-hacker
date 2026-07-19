FROM php:8.3-apache

# Third LFI lab ("Catatin") — not about log poisoning like Bacain/
# Majalahin, but the other classic LFI escalation path: an upload
# feature whose validation (original filename ends in .txt, detected
# MIME type is text/plain) only ever checks that the file LOOKS like a
# plain-text note — neither check says anything about what the text
# actually says, so a note whose entire content is a PHP payload passes
# untouched. preview.php's bare include($_GET[...]) then runs that
# payload once pointed at the uploaded file.

# PHP's own default (upload_max_filesize=2M) is already generous for this
# lab's short text notes.

COPY public/ /var/www/html/

RUN chown -R www-data:www-data /var/www/html/uploads

EXPOSE 80
