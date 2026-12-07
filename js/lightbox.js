// 點相簿照片時，在同一頁放大瀏覽（左右切換、Esc 關閉、手機可滑動）
(function () {
  var links = [].slice.call(document.querySelectorAll('.gallery a'));
  if (!links.length) return;
  var lb = document.createElement('div');
  lb.className = 'lb';
  lb.innerHTML = '<img alt=""><button class="lb-close" aria-label="關閉">✕</button><button class="lb-prev" aria-label="上一張">‹</button><button class="lb-next" aria-label="下一張">›</button><div class="lb-count"></div>';
  document.body.appendChild(lb);
  var img = lb.querySelector('img'), count = lb.querySelector('.lb-count'), i = 0;
  function show(n) { i = (n + links.length) % links.length; img.src = links[i].getAttribute('href'); count.textContent = (i + 1) + ' / ' + links.length; }
  function close() { lb.classList.remove('open'); document.body.style.overflow = ''; }
  links.forEach(function (a, n) { a.addEventListener('click', function (e) { e.preventDefault(); show(n); lb.classList.add('open'); document.body.style.overflow = 'hidden'; }); });
  lb.querySelector('.lb-close').onclick = close;
  lb.querySelector('.lb-prev').onclick = function (e) { e.stopPropagation(); show(i - 1); };
  lb.querySelector('.lb-next').onclick = function (e) { e.stopPropagation(); show(i + 1); };
  lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
  document.addEventListener('keydown', function (e) {
    if (!lb.classList.contains('open')) return;
    if (e.key === 'Escape') close(); else if (e.key === 'ArrowLeft') show(i - 1); else if (e.key === 'ArrowRight') show(i + 1);
  });
  var x0 = null;
  lb.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
  lb.addEventListener('touchend', function (e) { if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 40) show(i + (dx < 0 ? 1 : -1)); x0 = null; });
})();
