// ===== INIT AOS =====
if (window.AOS) {
  AOS.init({ duration: 800, easing: 'ease-out-cubic', once: true, offset: 80 });
}

// ===== CURSEUR PERSONNALISÉ (desktop, pointeur fin) =====
(function () {
  const dot = document.getElementById('cursor-dot');
  const ring = document.getElementById('cursor-ring');
  const finePointer = window.matchMedia('(pointer: fine)').matches;
  if (!dot || !ring || !finePointer) return;

  document.addEventListener('mousemove', (e) => {
    dot.style.left = e.clientX - 6 + 'px';
    dot.style.top = e.clientY - 6 + 'px';
    if (window.gsap) {
      gsap.to(ring, { left: e.clientX - 20, top: e.clientY - 20, duration: 0.15, ease: 'power2.out' });
    } else {
      ring.style.left = e.clientX - 20 + 'px';
      ring.style.top = e.clientY - 20 + 'px';
    }
  });

  document.querySelectorAll('a, button').forEach((el) => {
    el.addEventListener('mouseenter', () => {
      ring.style.transform = 'scale(1.8)';
      ring.style.borderColor = '#8A6FD4';
    });
    el.addEventListener('mouseleave', () => {
      ring.style.transform = 'scale(1)';
      ring.style.borderColor = 'rgba(100, 63, 167, 0.5)';
    });
  });
})();

// ===== COMPTEURS ANIMÉS =====
(function () {
  const counters = document.querySelectorAll('.counter');
  if (!counters.length) return;

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      const el = entry.target;
      const target = parseInt(el.dataset.target, 10) || 0;
      const duration = 2000;
      const step = target / (duration / 16);
      let current = 0;

      const timer = setInterval(() => {
        current += step;
        if (current >= target) {
          el.textContent = '+' + target;
          clearInterval(timer);
        } else {
          el.textContent = '+' + Math.floor(current);
        }
      }, 16);

      observer.unobserve(el);
    });
  }, { threshold: 0.5 });

  counters.forEach((c) => observer.observe(c));
})();

// ===== GSAP — hero + parallax blobs =====
if (window.gsap) {
  gsap.registerPlugin(ScrollTrigger);

  const heroTitle = document.querySelector('.hero-title');
  if (heroTitle) {
    gsap.from(heroTitle, { y: 60, opacity: 0, duration: 1, ease: 'power3.out', delay: 0.3 });
  }
  if (document.querySelector('.blob-1')) {
    gsap.to('.blob-1', { scrollTrigger: { scrub: 1 }, y: -100 });
  }
  if (document.querySelector('.blob-2')) {
    gsap.to('.blob-2', { scrollTrigger: { scrub: 1.5 }, y: 80 });
  }
}
