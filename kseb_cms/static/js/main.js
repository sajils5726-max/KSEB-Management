document.addEventListener('DOMContentLoaded', function () {
  // Sticky navbar shadow on scroll
  var nav = document.getElementById('ksebNav');
  if (nav) {
    var onScroll = function () { nav.classList.toggle('scrolled', window.scrollY > 24); };
    onScroll();
    window.addEventListener('scroll', onScroll);
  }

  // FAQ accordion toggle
  document.querySelectorAll('.faq-item .faq-q').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var item = btn.closest('.faq-item');
      var wasOpen = item.classList.contains('open');
      item.closest('.faq-list').querySelectorAll('.faq-item.open').forEach(function (el) { el.classList.remove('open'); });
      if (!wasOpen) item.classList.add('open');
    });
  });

  // FAQ category filter
  document.querySelectorAll('.faq-filter-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      document.querySelectorAll('.faq-filter-btn').forEach(function (b) { b.classList.remove('active'); });
      btn.classList.add('active');
      var cat = btn.getAttribute('data-cat');
      document.querySelectorAll('.faq-item').forEach(function (item) {
        item.style.display = (cat === 'All' || item.getAttribute('data-cat') === cat) ? '' : 'none';
      });
    });
  });

  // Auto-dismiss alerts after 5s
  document.querySelectorAll('.alert.auto-dismiss').forEach(function (el) {
    setTimeout(function () {
      el.classList.remove('show');
      el.classList.add('fade');
      setTimeout(() => el.remove(), 400);
    }, 5000);
  });

  // Confirm dialogs
  document.querySelectorAll('[data-confirm]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (!confirm(el.getAttribute('data-confirm'))) {
        e.preventDefault();
      }
    });
  });

  // Emergency checkbox visual toggle
  var emergencyCheckbox = document.getElementById('id_is_emergency');
  if (emergencyCheckbox) {
    var wrapper = emergencyCheckbox.closest('.form-check');
    var toggle = function () {
      wrapper.classList.toggle('border-danger', emergencyCheckbox.checked);
    };
    emergencyCheckbox.addEventListener('change', toggle);
    toggle();
  }
});
