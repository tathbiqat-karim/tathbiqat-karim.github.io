(function () {
  var btn = document.getElementById('navbtn');
  var nav = document.getElementById('nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('is-open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }
  if (/[?&]ads=1/.test(location.search)) {
    document.documentElement.classList.add('ads-preview');
  }
})();
