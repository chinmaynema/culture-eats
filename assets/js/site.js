(function () {
  // sticky header border
  var header = document.querySelector('.site-header');
  var onScroll = function () { header.classList.toggle('scrolled', window.scrollY > 8); };
  onScroll(); window.addEventListener('scroll', onScroll, { passive: true });

  // mobile menu
  var toggle = document.querySelector('.menu-toggle');
  var links = document.querySelector('.nav-links');
  toggle.addEventListener('click', function () {
    var open = links.classList.toggle('open');
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
  });

  // reveal on scroll
  var els = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -40px 0px', threshold: 0.08 });
    els.forEach(function (el) { io.observe(el); });
  } else { els.forEach(function (el) { el.classList.add('in'); }); }

  // copy link
  var toast = document.getElementById('toast');
  document.querySelectorAll('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var url = b.getAttribute('data-copy');
      var done = function () { toast.classList.add('show'); setTimeout(function () { toast.classList.remove('show'); }, 1800); };
      if (navigator.clipboard) { navigator.clipboard.writeText(url).then(done, done); } else { done(); }
    });
  });

  // services side-nav highlight
  var svcLinks = document.querySelectorAll('.svc-nav a');
  if (svcLinks.length && 'IntersectionObserver' in window) {
    var map = {}; svcLinks.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var so = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { svcLinks.forEach(function (a) { a.classList.remove('active'); }); map[e.target.id] && map[e.target.id].classList.add('active'); }
      });
    }, { rootMargin: '-40% 0px -55% 0px' });
    document.querySelectorAll('.svc').forEach(function (s) { so.observe(s); });
  }

  // blog search
  var search = document.getElementById('post-search');
  if (search) {
    var cards = document.querySelectorAll('#post-grid .card');
    var feature = document.querySelector('.feature');
    var empty = document.getElementById('no-results');
    search.addEventListener('input', function () {
      var q = search.value.trim().toLowerCase(), shown = 0;
      cards.forEach(function (c) {
        var hit = !q || c.dataset.title.indexOf(q) > -1 || c.dataset.text.indexOf(q) > -1;
        c.style.display = hit ? '' : 'none'; if (hit) shown++;
      });
      if (feature) feature.style.display = q ? 'none' : '';
      empty.style.display = shown ? 'none' : 'block';
    });
  }

  // contact form: send in the background and show the result
  var form = document.getElementById('contact-form');
  if (form && window.fetch && window.FormData) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var btn = form.querySelector('button[type=submit]');
      var ok = document.getElementById('sent'), err = document.getElementById('form-error');
      ok.classList.remove('show'); err.classList.remove('show');
      btn.disabled = true; btn.style.opacity = '.6';
      fetch(form.action, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } })
        .then(function (r) { return r.json(); })
        .then(function (d) {
          if (d && d.success) { ok.classList.add('show'); form.reset(); if (window.gtag) gtag('event', 'generate_lead', { form_name: 'contact' }); } else { err.classList.add('show'); }
        })
        .catch(function () { err.classList.add('show'); })
        .then(function () { btn.disabled = false; btn.style.opacity = ''; ok.scrollIntoView({ block: 'center', behavior: 'smooth' }); });
    });
  }

  // contact success message
  if (location.search.indexOf('sent=1') > -1) {
    var s = document.getElementById('sent'); if (s) s.classList.add('show');
  }
})();
