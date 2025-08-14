(function () {
  const timerEl = document.getElementById('timer');
  const bar = document.getElementById('bar');
  const form = document.getElementById('exam-form');

  if (!timerEl || typeof window.TEST_REMAINING === 'undefined') return;

  let remaining = Number(window.TEST_REMAINING || 0);
  const total = Number(window.TEST_DURATION || 600);

  function fmt(sec) {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return String(m).padStart(2,'0') + ':' + String(s).padStart(2,'0');
  }

  function tick() {
    timerEl.textContent = fmt(remaining);

    const ratio = Math.max(0, Math.min(1, (total - remaining) / total));
    if (bar) {
      bar.style.width = (ratio * 100).toFixed(2) + '%';
      bar.style.background = ratio < 0.7 ? '#111' : (ratio < 0.9 ? '#c77d00' : '#c00');
    }

    if (remaining <= 0) {
      if (form) form.submit(); // auto-submit
      return;
    }
    remaining -= 1;
    setTimeout(tick, 1000);
  }

  tick();
})();
