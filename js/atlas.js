/* Carry the chosen subject from the homepage to the full map. */
(function () {
  'use strict';
  const atlas = document.querySelector('.environment-atlas');
  if (!atlas) return;

  const choices = atlas.querySelectorAll('input[name="atlas-temat"]');
  const full = atlas.querySelector('[data-atlas-full]');
  if (full) {
    const target = new URL(full.href);
    function updateLink() {
      const current = atlas.querySelector('input[name="atlas-temat"]:checked');
      if (current.defaultChecked) target.searchParams.delete('temat');
      else target.searchParams.set('temat', current.value);
      full.href = target.href;
    }
    atlas.addEventListener('change', updateLink);
    window.addEventListener('pageshow', updateLink);
    updateLink();
  } else {
    const topic = new URLSearchParams(location.search).get('temat');
    for (const choice of choices) {
      if (choice.value === topic) choice.checked = true;
    }
  }
})();
