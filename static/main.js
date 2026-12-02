document.addEventListener('DOMContentLoaded', () => {

    // --- NAVBAR SCROLL EFFECT ---
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        window.addEventListener('scroll', () => {
            if (window.scrollY > 50) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }
        });
    }

    // --- SMOOTH FADE IN (Less Aggressive) ---
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
            }
        });
    }, { threshold: 0.05 }); // Triggers faster

    const animatedElements = document.querySelectorAll('.card, .announcement-card, .form-box, table');
    animatedElements.forEach((el, i) => {
        el.classList.add('fade-in');
        // REMOVED the long delay. It now fades in almost instantly.
        observer.observe(el);
    });
});