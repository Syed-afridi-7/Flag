/**
 * app/static/js/celebration.js — Flag submission celebration effects.
 * Confetti on correct flag, shake on wrong flag.
 */
(function () {
    'use strict';

    // --- Confetti Particle System ---
    function launchConfetti() {
        const canvas = document.createElement('canvas');
        canvas.id = 'confetti-canvas';
        canvas.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;z-index:9999;pointer-events:none;';
        document.body.appendChild(canvas);
        const ctx = canvas.getContext('2d');
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;

        const colors = ['#00ff41', '#00f5ff', '#ff00ff', '#ffff00', '#ff4444', '#ffd700'];
        const particles = [];
        const particleCount = 150;

        for (let i = 0; i < particleCount; i++) {
            particles.push({
                x: Math.random() * canvas.width,
                y: Math.random() * canvas.height - canvas.height,
                w: Math.random() * 10 + 5,
                h: Math.random() * 6 + 3,
                color: colors[Math.floor(Math.random() * colors.length)],
                vy: Math.random() * 3 + 2,
                vx: Math.random() * 4 - 2,
                rotation: Math.random() * 360,
                rotSpeed: Math.random() * 10 - 5,
                opacity: 1,
            });
        }

        let frame = 0;
        function animate() {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            let alive = false;

            particles.forEach(p => {
                if (p.opacity <= 0) return;
                alive = true;
                p.x += p.vx;
                p.y += p.vy;
                p.vy += 0.05;
                p.rotation += p.rotSpeed;

                if (frame > 60) p.opacity -= 0.01;

                ctx.save();
                ctx.translate(p.x, p.y);
                ctx.rotate((p.rotation * Math.PI) / 180);
                ctx.globalAlpha = Math.max(0, p.opacity);
                ctx.fillStyle = p.color;
                ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h);
                ctx.restore();
            });

            frame++;
            if (alive && frame < 200) {
                requestAnimationFrame(animate);
            } else {
                canvas.remove();
            }
        }
        requestAnimationFrame(animate);
    }

    // --- PWNED Overlay ---
    function showPwnedOverlay(points) {
        const overlay = document.createElement('div');
        overlay.id = 'pwned-overlay';
        overlay.innerHTML = `
            <div style="position:fixed;inset:0;background:rgba(0,0,0,0.85);z-index:9998;
                display:flex;flex-direction:column;align-items:center;justify-content:center;
                animation:fadeIn 0.3s ease-out;cursor:pointer;" onclick="this.remove()">
                <div style="font-size:5rem;margin-bottom:1rem;animation:pulse-neon 1s ease-in-out infinite;">🏆</div>
                <div style="font-size:3rem;font-weight:900;color:#00ff41;text-shadow:0 0 30px #00ff41,0 0 60px #00ff41;
                    letter-spacing:0.2em;font-family:'JetBrains Mono',monospace;margin-bottom:0.5rem;">
                    PWNED!
                </div>
                <div style="font-size:1.5rem;color:#ffff00;font-family:'JetBrains Mono',monospace;">
                    +${points} points
                </div>
                <div style="margin-top:2rem;font-size:0.8rem;color:#555;font-family:'JetBrains Mono',monospace;">
                    click anywhere to continue
                </div>
            </div>
        `;
        document.body.appendChild(overlay);

        // Auto-remove after 5s
        setTimeout(() => overlay.remove(), 5000);
    }

    // --- Shake Effect ---
    function shakeElement(el) {
        el.classList.add('shake-wrong');
        el.addEventListener('animationend', () => {
            el.classList.remove('shake-wrong');
        }, { once: true });
    }

    // --- Expose globally ---
    window.HackArena = window.HackArena || {};
    window.HackArena.celebrate = function (points) {
        launchConfetti();
        showPwnedOverlay(points || 0);
    };
    window.HackArena.shakeWrong = function (selector) {
        const el = document.querySelector(selector);
        if (el) shakeElement(el);
    };
})();
