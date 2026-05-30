/**
 * app/static/js/filters.js — Client-side challenge filtering and search.
 */
(function () {
    'use strict';

    const searchInput = document.getElementById('challenge-search');
    const categoryBtns = document.querySelectorAll('[data-filter-cat]');
    const difficultyBtns = document.querySelectorAll('[data-filter-diff]');
    const sortSelect = document.getElementById('challenge-sort');
    const statusBtns = document.querySelectorAll('[data-filter-status]');
    const challengeCards = document.querySelectorAll('[data-challenge]');
    const categoryGroups = document.querySelectorAll('[data-category-group]');
    const countDisplay = document.getElementById('filter-count');

    let activeCategory = 'all';
    let activeDifficulty = 'all';
    let activeStatus = 'all';

    function filterChallenges() {
        const query = (searchInput?.value || '').toLowerCase().trim();
        let visibleCount = 0;

        challengeCards.forEach(card => {
            const title = (card.dataset.title || '').toLowerCase();
            const category = card.dataset.category || '';
            const difficulty = card.dataset.difficulty || '';
            const solved = card.dataset.solved === 'true';

            let show = true;
            if (query && !title.includes(query)) show = false;
            if (activeCategory !== 'all' && category !== activeCategory) show = false;
            if (activeDifficulty !== 'all' && difficulty !== activeDifficulty) show = false;
            if (activeStatus === 'solved' && !solved) show = false;
            if (activeStatus === 'unsolved' && solved) show = false;

            card.style.display = show ? '' : 'none';
            if (show) visibleCount++;
        });

        // Show/hide category group headers
        categoryGroups.forEach(group => {
            const cat = group.dataset.categoryGroup;
            const cards = group.querySelectorAll('[data-challenge]');
            const anyVisible = Array.from(cards).some(c => c.style.display !== 'none');
            group.style.display = anyVisible ? '' : 'none';
        });

        if (countDisplay) {
            countDisplay.textContent = visibleCount;
        }
    }

    function setActive(btns, value, dataAttr) {
        btns.forEach(btn => {
            const isActive = btn.getAttribute(dataAttr) === value;
            btn.classList.toggle('filter-active', isActive);
        });
    }

    // Search
    searchInput?.addEventListener('input', filterChallenges);

    // Category filter
    categoryBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            activeCategory = btn.dataset.filterCat;
            setActive(categoryBtns, activeCategory, 'data-filter-cat');
            filterChallenges();
        });
    });

    // Difficulty filter
    difficultyBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            activeDifficulty = btn.dataset.filterDiff;
            setActive(difficultyBtns, activeDifficulty, 'data-filter-diff');
            filterChallenges();
        });
    });

    // Status filter
    statusBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            activeStatus = btn.dataset.filterStatus;
            setActive(statusBtns, activeStatus, 'data-filter-status');
            filterChallenges();
        });
    });

    // Sort
    sortSelect?.addEventListener('change', () => {
        const val = sortSelect.value;
        const container = document.getElementById('challenges-container');
        if (!container) return;

        const groups = Array.from(container.children);
        groups.forEach(group => {
            const cards = Array.from(group.querySelectorAll('[data-challenge]'));
            cards.sort((a, b) => {
                if (val === 'points-desc') return (parseInt(b.dataset.points) || 0) - (parseInt(a.dataset.points) || 0);
                if (val === 'points-asc') return (parseInt(a.dataset.points) || 0) - (parseInt(b.dataset.points) || 0);
                if (val === 'solves') return (parseInt(b.dataset.solves) || 0) - (parseInt(a.dataset.solves) || 0);
                if (val === 'newest') return (b.dataset.id || '0') - (a.dataset.id || '0');
                return 0;
            });
            const grid = group.querySelector('.challenge-grid');
            if (grid) cards.forEach(c => grid.appendChild(c));
        });
    });
})();
