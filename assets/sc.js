/* SC Software apps: home page behaviour. Filter chips, the rotating hero preview, and videos that play in the page. */
(function () {
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Filter chips */
  var chips = document.querySelectorAll('.chip[data-filter]');
  chips.forEach(function (c) {
    c.addEventListener('click', function () {
      var f = c.dataset.filter;
      chips.forEach(function (x) { x.setAttribute('aria-pressed', x === c ? 'true' : 'false'); });
      document.querySelectorAll('.app-card').forEach(function (card) { card.hidden = f !== 'all' && card.dataset.group !== f; });
    });
  });

  /* Hero preview: cycle through app screenshots */
  var shots = document.querySelectorAll('.stage-shot > img');
  var cap = document.querySelector('.stage-cap');
  if (shots.length > 1 && !reduce) {
    var i = 0;
    setInterval(function () {
      if (document.hidden) return;
      shots[i].classList.remove('on');
      i = (i + 1) % shots.length;
      var s = shots[i];
      if (s.loading === 'lazy') s.loading = 'eager';
      s.classList.add('on');
      if (cap) { cap.querySelector('img').src = s.dataset.icon; cap.querySelector('span').textContent = s.dataset.name; }
    }, 3600);
  }

  /* Videos: play in the page (privacy-enhanced YouTube), with a link out to YouTube beside each */
  document.querySelectorAll('.video-frame[data-vid]').forEach(function (b) {
    b.addEventListener('click', function () {
      if (b.classList.contains('playing')) return;
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + b.dataset.vid + '?autoplay=1&rel=0&playsinline=1';
      f.title = b.getAttribute('aria-label') || 'Video';
      f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
      f.allowFullscreen = true;
      b.classList.add('playing');
      b.appendChild(f);
    });
  });

  /* Close the phone menu after choosing a link */
  document.querySelectorAll('.menu-panel a').forEach(function (a) {
    a.addEventListener('click', function () { var d = a.closest('details'); if (d) d.open = false; });
  });
})();

/* Product pages: screenshot gallery, demo video, video tabs, copy buttons and the phone "Get it" bar. */
(function () {
  var shot = document.getElementById('p-shot'), demo = document.getElementById('p-demo');
  document.querySelectorAll('.p-thumb').forEach(function (t) {
    t.addEventListener('click', function () {
      document.querySelectorAll('.p-thumb').forEach(function (x) { x.classList.toggle('on', x === t); });
      if (t.dataset.video) {
        if (!demo.src) demo.src = t.dataset.video;
        demo.hidden = false; shot.hidden = true; demo.play().catch(function () {});
      } else {
        if (demo) { demo.pause(); demo.hidden = true; }
        shot.hidden = false; shot.src = t.dataset.src; shot.alt = t.dataset.alt || '';
      }
    });
  });
  var player = document.getElementById('p-player');
  document.querySelectorAll('.p-vtabs .chip').forEach(function (c, i, all) {
    c.addEventListener('click', function () {
      all.forEach(function (x) { x.setAttribute('aria-pressed', x === c ? 'true' : 'false'); });
      player.src = c.dataset.src; player.play().catch(function () {});
    });
  });
  document.querySelectorAll('.p-copy').forEach(function (b) {
    b.addEventListener('click', function () {
      if (!navigator.clipboard) return;
      navigator.clipboard.writeText(b.dataset.copy).then(function () { b.textContent = 'Copied'; setTimeout(function () { b.textContent = 'Copy'; }, 1600); });
    });
  });
  var bar = document.querySelector('.p-sticky'), ctas = document.getElementById('download');
  if (bar && ctas && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (e) {
      var show = !e[0].isIntersecting && e[0].boundingClientRect.top < 0;
      bar.classList.toggle('show', show); bar.setAttribute('aria-hidden', show ? 'false' : 'true');
      var a = bar.querySelector('a'); if (a) a.tabIndex = show ? 0 : -1;
    }).observe(ctas);
  }
})();

/* Privacy and long pages: build the "on this page" list from the headings and highlight the current section. */
(function () {
  var toc = document.querySelector('.doc-toc'); if (!toc) return;
  var hs = [].slice.call(document.querySelectorAll('.doc h2'));
  hs.forEach(function (h, i) {
    if (!h.id) h.id = 's-' + (i + 1);
    var a = document.createElement('a'); a.href = '#' + h.id; a.textContent = h.textContent.replace(/^\d+\.\s*/, ''); toc.appendChild(a);
  });
  if (!('IntersectionObserver' in window)) return;
  var links = [].slice.call(toc.querySelectorAll('a'));
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      links.forEach(function (l) {
        var on = l.getAttribute('href') === '#' + e.target.id;
        l.classList.toggle('on', on);
        if (on && toc.scrollWidth > toc.clientWidth) toc.scrollTo({ left: l.offsetLeft - 8, behavior: 'smooth' });
      });
    });
  }, { rootMargin: '-20% 0px -70% 0px' });
  hs.forEach(function (h) { io.observe(h); });
})();
