document.addEventListener('DOMContentLoaded', () => {
    const navLinks = document.querySelector('.nav-links');
    const hamburger = document.querySelector('.hamburger');

    // Mobile nav toggle
    if (navLinks && hamburger) {
        const toggle = () => navLinks.classList.toggle('open');
        hamburger.addEventListener('click', toggle);
        hamburger.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') toggle();
        });

        navLinks.querySelectorAll('a').forEach((a) => {
            a.addEventListener('click', () => navLinks.classList.remove('open'));
        });
    }

    // Update visitor counter
    const visitorCountEl = document.getElementById('visitor-count');
    if (visitorCountEl) {
        (async () => {
            try {
                const res = await fetch('/api/visit', { method: 'POST' });
                const data = await res.json();
                if (data && data.success && typeof data.count === 'number') {
                    visitorCountEl.textContent = data.count;
                }
            } catch (e) {
                // Non-blocking; keep default "0"
            }
        })();
    }

    // Contact form submit -> backend -> SQLite
    const form = document.getElementById('contact-form');
    const statusEl = document.getElementById('form-status');

    if (form && statusEl) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            statusEl.classList.remove('success', 'error');
            statusEl.textContent = 'Sending...';

            const name = document.getElementById('name').value.trim();
            const email = document.getElementById('email').value.trim();
            const message = document.getElementById('message').value.trim();

            try {
                const res = await fetch('/api/contact', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ name, email, message })
                });

                const data = await res.json();

                if (res.ok && data && data.success) {
                    statusEl.textContent = data.message || 'Contact form submitted successfully!';
                    statusEl.classList.add('success');
                    form.reset();
                } else {
                    statusEl.textContent = data?.error || 'Failed to send message. Please try again.';
                    statusEl.classList.add('error');
                }
            } catch (err) {
                statusEl.textContent = 'Network error. Please try again.';
                statusEl.classList.add('error');
            }
        });
    }
});

