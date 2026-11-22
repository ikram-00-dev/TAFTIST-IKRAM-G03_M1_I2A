// ========================================
// UNIVERSITY PORTAL - MAIN JS
// ========================================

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

    // --- SCROLL ANIMATIONS (Fade In) ---
    // We use IntersectionObserver to trigger animations when scrolling
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
            }
        });
    }, { threshold: 0.1, rootMargin: '0px 0px -40px 0px' });

    // Apply fade-in to all cards, announcements, and form boxes
    const animatedElements = document.querySelectorAll('.card, .announcement-card, .form-box, table');
    animatedElements.forEach((el, i) => {
        el.classList.add('fade-in');
        el.style.transitionDelay = `${(i % 4) * 0.08}s`; // Stagger effect
        observer.observe(el);
    });

    // --- NOTIFICATION SYSTEM (For Delete confirmation) ---
    // This replaces the old alert() for a more professional look
    window.showNotification = function(message, type = 'success') {
        const n = document.createElement('div');
        n.textContent = message;
        n.style.cssText = `
            position: fixed; top: 100px; right: 20px; padding: 1.2rem 1.8rem;
            background: ${type === 'success' ? '#00b4d8' : '#ef4444'};
            color: white; font-family: 'Space Mono', monospace; font-weight: 600;
            border: 2px solid #012a5e; box-shadow: 5px 5px 0 #012a5e;
            z-index: 10000; animation: slideIn 0.3s ease; border-radius: 4px;
        `;
        document.body.appendChild(n);
        setTimeout(() => {
            n.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => n.remove(), 300);
        }, 4000);
    };

    // Inject CSS for notifications dynamically
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideIn { from { transform: translateX(100%); opacity: 0; } to { transform: translateX(0); opacity: 1; } }
        @keyframes slideOut { from { transform: translateX(0); opacity: 1; } to { transform: translateX(100%); opacity: 0; } }
    `;
    document.head.appendChild(style);

    // --- REDUCE MOTION SUPPORT ---
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        document.querySelectorAll('.fade-in').forEach(el => el.style.transition = 'none');
    }
});