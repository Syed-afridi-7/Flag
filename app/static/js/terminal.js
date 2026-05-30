/**
 * app/static/js/terminal.js — Embedded terminal simulation widget.
 * Provides a cosmetic terminal experience within challenge pages.
 */
(function () {
    'use strict';

    // Add copy buttons to all code blocks
    function initCodeBlocks() {
        document.querySelectorAll('.challenge-md pre code, .challenge-md pre').forEach(block => {
            const pre = block.tagName === 'PRE' ? block : block.parentElement;
            if (pre.querySelector('.copy-btn')) return;

            const wrapper = document.createElement('div');
            wrapper.className = 'code-block-wrapper';
            wrapper.style.cssText = 'position:relative;';
            pre.parentNode.insertBefore(wrapper, pre);
            wrapper.appendChild(pre);

            const btn = document.createElement('button');
            btn.className = 'copy-btn';
            btn.textContent = 'COPY';
            btn.style.cssText = `
                position:absolute;top:8px;right:8px;
                background:#1a2a1a;color:#00ff41;border:1px solid #00ff4133;
                padding:2px 8px;font-size:0.65rem;border-radius:3px;
                cursor:pointer;font-family:inherit;letter-spacing:0.1em;
                transition:all 0.2s;z-index:5;
            `;
            btn.addEventListener('mouseenter', () => {
                btn.style.background = '#00ff41';
                btn.style.color = '#000';
            });
            btn.addEventListener('mouseleave', () => {
                btn.style.background = '#1a2a1a';
                btn.style.color = '#00ff41';
            });
            btn.addEventListener('click', () => {
                const text = (block.tagName === 'CODE' ? block : block.querySelector('code') || block).textContent;
                navigator.clipboard.writeText(text).then(() => {
                    btn.textContent = 'COPIED!';
                    btn.style.background = '#00ff41';
                    btn.style.color = '#000';
                    setTimeout(() => {
                        btn.textContent = 'COPY';
                        btn.style.background = '#1a2a1a';
                        btn.style.color = '#00ff41';
                    }, 2000);
                });
            });
            wrapper.appendChild(btn);
        });
    }

    // Initialize terminal widget
    function initTerminalWidget() {
        document.querySelectorAll('[data-terminal]').forEach(container => {
            const commands = JSON.parse(container.dataset.terminal || '[]');
            const output = container.querySelector('.terminal-output');
            if (!output || !commands.length) return;

            let cmdIndex = 0;
            function typeNextCommand() {
                if (cmdIndex >= commands.length) return;
                const cmd = commands[cmdIndex];
                const line = document.createElement('div');
                line.className = 'terminal-line';

                const prompt = document.createElement('span');
                prompt.style.color = '#00ff41';
                prompt.textContent = '$ ';
                line.appendChild(prompt);

                const cmdSpan = document.createElement('span');
                cmdSpan.style.color = '#00f5ff';
                line.appendChild(cmdSpan);
                output.appendChild(line);

                let charIndex = 0;
                const typeInterval = setInterval(() => {
                    if (charIndex < cmd.input.length) {
                        cmdSpan.textContent += cmd.input[charIndex];
                        charIndex++;
                    } else {
                        clearInterval(typeInterval);
                        if (cmd.output) {
                            const outLine = document.createElement('div');
                            outLine.style.color = '#aaa';
                            outLine.style.whiteSpace = 'pre-wrap';
                            outLine.textContent = cmd.output;
                            output.appendChild(outLine);
                        }
                        cmdIndex++;
                        setTimeout(typeNextCommand, 500);
                    }
                }, 50);
            }

            setTimeout(typeNextCommand, 1000);
        });
    }

    // Init on DOMContentLoaded
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', () => {
            initCodeBlocks();
            initTerminalWidget();
        });
    } else {
        initCodeBlocks();
        initTerminalWidget();
    }
})();
