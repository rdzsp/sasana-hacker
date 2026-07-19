  </main>

  <footer class="site-footer">
    <p><?= t('footer', ['year' => date('Y')]) ?></p>
    <p class="site-footer-internal">
      <a href="<?= is_safe() ? 'preview-safe.php?file=contoh-draf.txt' : 'preview.php?file=drafts/contoh-draf.txt' ?>"><?= t('footer.internal') ?></a>
    </p>
  </footer>
</body>
</html>
