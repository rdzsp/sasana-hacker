<?php
/**
 * @var array $member
 */
?>
<div class="profile-card profile-card-default">
  <span class="profile-avatar">👤</span>
  <h2><?= htmlspecialchars($member['name']) ?></h2>
  <p class="profile-tag"><?= htmlspecialchars($member['tag']) ?></p>
  <p class="profile-bio"><?= htmlspecialchars($member['bio']) ?></p>
</div>
