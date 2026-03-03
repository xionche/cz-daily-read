// Minimal JS for tag filtering on the homepage
document.addEventListener('DOMContentLoaded', function () {
  const tags = document.querySelectorAll('.card-tags .tag');
  let activeTag = null;

  tags.forEach(function (tag) {
    tag.style.cursor = 'pointer';
    tag.addEventListener('click', function () {
      const keyword = this.textContent.trim().toLowerCase();

      // Toggle off if clicking the same tag
      if (activeTag === keyword) {
        activeTag = null;
        document.querySelectorAll('.article-card').forEach(function (card) {
          card.style.display = '';
        });
        document.querySelectorAll('.tag').forEach(function (t) {
          t.style.opacity = '';
        });
        return;
      }

      activeTag = keyword;

      // Filter cards
      document.querySelectorAll('.article-card').forEach(function (card) {
        const cardTags = Array.from(card.querySelectorAll('.tag')).map(function (t) {
          return t.textContent.trim().toLowerCase();
        });
        card.style.display = cardTags.includes(keyword) ? '' : 'none';
      });

      // Dim non-matching tags
      document.querySelectorAll('.tag').forEach(function (t) {
        t.style.opacity = t.textContent.trim().toLowerCase() === keyword ? '1' : '0.4';
      });
    });
  });
});
