// 目次：広い画面では開いて横に固定し、狭い画面では閉じて上に固定する。今読んでいる節に印を付ける
(() => {
  const box = document.querySelector('.toc details'), now = box.querySelector('.now'), links = [...box.querySelectorAll('a')];
  const wide = matchMedia('(min-width:1000px)');
  const fit = () => { box.open = wide.matches; };
  fit(); wide.addEventListener('change', fit);
  const shut = () => { if (!wide.matches) box.open = false; };
  for (const a of links) a.addEventListener('click', shut);
  document.addEventListener('click', ev => { if (!box.contains(ev.target)) shut(); });
  document.addEventListener('keydown', ev => { if (ev.key === 'Escape' && !wide.matches && box.open) { box.open = false; box.querySelector('summary').focus(); } });
  document.addEventListener('DOMContentLoaded', () => {
    const secs = links.map(a => document.getElementById(a.hash.slice(1)));
    let cur = null, wait = false, pick = -1;   // pick：目次で選んだ節。ページの終わり近くで上まで送れなくても、選んだ節に印を付ける
    links.forEach((a, k) => a.addEventListener('click', () => { pick = k; mark(); }));
    for (const t of ['wheel', 'touchmove', 'keydown', 'pointerdown']) addEventListener(t, () => { pick = -1; }, { passive: true });
    const mark = () => {
      wait = false;
      const end = scrollY > 0 && innerHeight + scrollY >= document.documentElement.scrollHeight - 2;
      const i = pick >= 0 ? pick : end ? secs.length - 1 : secs.findLastIndex(s => s.getBoundingClientRect().top <= 140);
      if (i === cur) return;
      cur = i;
      links.forEach((a, k) => k === i ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
      now.textContent = i < 0 ? '' : links[i].textContent;
      if (wide.matches && i >= 0) { const l = links[i], t = box.parentElement; if (l.offsetTop < t.scrollTop || l.offsetTop + l.offsetHeight > t.scrollTop + t.clientHeight) t.scrollTop = l.offsetTop - t.clientHeight / 2; }
    };
    addEventListener('scroll', () => { if (!wait) { wait = true; requestAnimationFrame(mark); } }, { passive: true });
    addEventListener('resize', mark); mark();
  });
})();
