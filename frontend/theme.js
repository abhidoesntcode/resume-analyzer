const lightStyles = `
html.light .bg-mesh {
    background-color: #f8fafc;
    background-image: radial-gradient(at 0% 0%, hsla(253, 16%, 95%, 1) 0, transparent 50%), radial-gradient(at 50% 0%, hsla(225, 39%, 90%, 0.5) 0, transparent 50%), radial-gradient(at 100% 0%, hsla(339, 49%, 90%, 0.2) 0, transparent 50%) !important;
}
html.light body { color: #1e293b; }
html.light .text-white { color: #0f172a !important; }
html.light .text-slate-200, html.light .text-slate-300 { color: #334155 !important; }
html.light .text-slate-400 { color: #475569 !important; }

html.light .bg-white\\/5 { background-color: rgba(255, 255, 255, 0.6) !important; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05); }
html.light .bg-white\\/10 { background-color: rgba(255, 255, 255, 0.8) !important; }
html.light .border-white\\/10 { border-color: rgba(0, 0, 0, 0.1) !important; }
html.light .border-white\\/20 { border-color: rgba(0, 0, 0, 0.15) !important; }
html.light .border-white\\/5 { border-color: rgba(0, 0, 0, 0.05) !important; }
html.light .bg-black\\/20 { background-color: rgba(241, 245, 249, 0.8) !important; color: #0f172a !important; }
html.light .bg-black\\/40 { background-color: rgba(226, 232, 240, 0.9) !important; }
html.light textarea, html.light input { color: #0f172a !important; }

html.light .glass-icon {
    background: rgba(255, 255, 255, 0.6) !important;
    border: 1px solid rgba(0, 0, 0, 0.1) !important;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.05) !important;
}

/* Colors adjustment for light mode readability (darker shades) */
html.light .text-blue-400 { color: #2563eb !important; }
html.light .text-green-400 { color: #16a34a !important; }
html.light .text-red-400 { color: #dc2626 !important; }
html.light .text-yellow-400 { color: #b45309 !important; }
html.light .text-indigo-400, html.light .text-indigo-500 { color: #4f46e5 !important; }
html.light .text-purple-400 { color: #9333ea !important; }
html.light .text-emerald-400 { color: #059669 !important; }
html.light .text-amber-300 { color: #d97706 !important; }
html.light .text-cyan-500 { color: #0891b2 !important; }
html.light .text-orange-300 { color: #ea580c !important; }
html.light .text-teal-400 { color: #0d9488 !important; }
html.light .text-pink-400 { color: #db2777 !important; }
html.light .text-rose-300 { color: #e11d48 !important; }

/* Background helpers */
html.light .bg-red-500\\/10 { background-color: rgba(239, 68, 68, 0.1) !important; border-color: rgba(239, 68, 68, 0.2) !important; }
html.light .bg-green-500\\/10 { background-color: rgba(34, 197, 94, 0.1) !important; border-color: rgba(34, 197, 94, 0.2) !important; }
html.light .bg-blue-500\\/20 { background-color: rgba(59, 130, 246, 0.15) !important; }
html.light .bg-yellow-500\\/20 { background-color: rgba(234, 179, 8, 0.15) !important; }
html.light .bg-green-500\\/20 { background-color: rgba(34, 197, 94, 0.15) !important; }

/* Upload area adjustment */
html.light label.glass-input-wrapper { background-color: transparent !important; }
html.light label.glass-input-wrapper:hover { background-color: rgba(255, 255, 255, 0.3) !important; }

/* Gradients on dashboard */
html.light .from-indigo-900\\/40 { --tw-gradient-from: rgba(224, 231, 255, 0.8) !important; --tw-gradient-to: rgba(224,231,255,0) !important; --tw-gradient-stops: var(--tw-gradient-from), var(--tw-gradient-to) !important; }
html.light .to-purple-900\\/40 { --tw-gradient-to: rgba(243, 232, 255, 0.8) !important; }
html.light .border-indigo-500\\/20 { border-color: rgba(99, 102, 241, 0.3) !important; }

/* SVG progress and loaders */
html.light .text-white\\/10 { color: rgba(0, 0, 0, 0.1) !important; }
html.light .laser { background: #3b82f6 !important; box-shadow: 0 0 15px 5px rgba(59, 130, 246, 0.4) !important; }
html.light .border-slate-600 { border-color: #cbd5e1 !important; }
html.light .bg-slate-500 { background-color: #94a3b8 !important; }
html.light circle.progress-ring__circle { stroke: #2563eb !important; }

`;

// Append styles to DOM
const styleSheet = document.createElement("style");
styleSheet.innerText = lightStyles;
document.head.appendChild(styleSheet);

document.addEventListener('DOMContentLoaded', () => {
    // Determine initially set theme inside localstorage vs fallback
    const savedTheme = localStorage.getItem('theme') || 'dark';

    // Toggle helper function
    const updateIcon = (isLight) => {
        document.querySelectorAll('.theme-toggle-btn').forEach(btn => {
            const darkIcon = btn.querySelector('.theme-toggle-dark-icon');
            const lightIcon = btn.querySelector('.theme-toggle-light-icon');
            if (darkIcon && lightIcon) {
                if (isLight) {
                    darkIcon.classList.remove('hidden');
                    lightIcon.classList.add('hidden');
                } else {
                    lightIcon.classList.remove('hidden');
                    darkIcon.classList.add('hidden');
                }
            }
        });
    };

    updateIcon(savedTheme === 'light');

    document.querySelectorAll('.theme-toggle-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.documentElement.classList.toggle('light');
            const isLight = document.documentElement.classList.contains('light');
            localStorage.setItem('theme', isLight ? 'light' : 'dark');
            updateIcon(isLight);
        });
    });

    // --- Mouse Glow Trail Effect ---
    const glowEl = document.createElement('div');
    glowEl.className = 'pointer-events-none fixed w-[500px] h-[500px] rounded-full z-0 transition-opacity duration-500 opacity-50';
    glowEl.style.background = 'radial-gradient(circle, rgba(99, 102, 241, 0.1) 0%, rgba(99, 102, 241, 0) 60%)';
    glowEl.style.transform = 'translate(-50%, -50%)';
    glowEl.style.left = '50%';
    glowEl.style.top = '50%';
    glowEl.style.mixBlendMode = 'screen';
    
    // Add to body, behind all content
    document.body.insertBefore(glowEl, document.body.firstChild);

    window.addEventListener('mousemove', (e) => {
        // Use requestAnimationFrame for smoother following
        window.requestAnimationFrame(() => {
            glowEl.style.left = e.clientX + 'px';
            glowEl.style.top = e.clientY + 'px';
        });
    });

    // In light mode, change blend mode and color for visibility
    const observer = new MutationObserver(() => {
        if(document.documentElement.classList.contains('light')) {
            glowEl.style.background = 'radial-gradient(circle, rgba(37, 99, 235, 0.08) 0%, rgba(37, 99, 235, 0) 60%)';
            glowEl.style.mixBlendMode = 'multiply';
        } else {
            glowEl.style.background = 'radial-gradient(circle, rgba(99, 102, 241, 0.1) 0%, rgba(99, 102, 241, 0) 60%)';
            glowEl.style.mixBlendMode = 'screen';
        }
    });
    
    // Initialize correct color immediately
    if(document.documentElement.classList.contains('light')) {
        glowEl.style.background = 'radial-gradient(circle, rgba(37, 99, 235, 0.08) 0%, rgba(37, 99, 235, 0) 60%)';
        glowEl.style.mixBlendMode = 'multiply';
    }

    observer.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });

});
