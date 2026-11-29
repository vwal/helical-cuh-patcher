(() => {
  const key = 'helical-cuh-theme';
  let mode = matchMedia('(prefers-color-scheme: dark)').matches ? 'night' : 'day';
  try { mode = localStorage.getItem(key) || mode; } catch {}
  function render() {
    document.documentElement.dataset.theme = mode;
    const button = document.getElementById('theme');
    if (button) {
      button.textContent = mode === 'night' ? '☾ Night' : '☼ Day';
      button.setAttribute('aria-pressed', String(mode === 'night'));
    }
  }
  render();
  document.addEventListener('DOMContentLoaded', () => {
    render();
    document.getElementById('theme').addEventListener('click', () => {
      mode = mode === 'night' ? 'day' : 'night';
      try { localStorage.setItem(key, mode); } catch {}
      render();
    });
  });
})();
