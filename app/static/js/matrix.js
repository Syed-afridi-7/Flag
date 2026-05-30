/**
 * app/static/js/matrix.js — Matrix digital rain canvas animation.
 * Renders falling green characters in the background at low opacity.
 * Pauses when tab is hidden for performance.
 */
(function () {
    const canvas = document.getElementById('matrix-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    let cols, drops;
    let animationId = null;
    let lastFrame = 0;
    const FPS = 30;
    const frameInterval = 1000 / FPS;
    const fontSize = 14;
    const chars = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZアイウエオカキクケコサシスセソ!@#$%^&*<>?'.split('');

    function resize() {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
        cols = Math.floor(canvas.width / fontSize);
        drops = Array(cols).fill(1);
    }

    function draw(timestamp) {
        animationId = requestAnimationFrame(draw);

        if (timestamp - lastFrame < frameInterval) return;
        lastFrame = timestamp;

        ctx.fillStyle = 'rgba(0, 0, 0, 0.05)';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.fillStyle = '#00ff41';
        ctx.font = `${fontSize}px 'JetBrains Mono', monospace`;

        for (let i = 0; i < drops.length; i++) {
            const char = chars[Math.floor(Math.random() * chars.length)];
            ctx.fillText(char, i * fontSize, drops[i] * fontSize);
            if (drops[i] * fontSize > canvas.height && Math.random() > 0.975) {
                drops[i] = 0;
            }
            drops[i]++;
        }
    }

    function start() {
        if (!animationId) {
            animationId = requestAnimationFrame(draw);
        }
    }

    function stop() {
        if (animationId) {
            cancelAnimationFrame(animationId);
            animationId = null;
        }
    }

    // Pause when tab is hidden
    document.addEventListener('visibilitychange', function () {
        if (document.hidden) {
            stop();
        } else {
            start();
        }
    });

    resize();
    window.addEventListener('resize', resize);
    start();
})();
