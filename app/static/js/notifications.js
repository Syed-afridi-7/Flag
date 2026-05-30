/**
 * app/static/js/notifications.js — Notification bell dropdown with AJAX polling.
 */
(function () {
    'use strict';

    const bell = document.getElementById('notif-bell');
    const dropdown = document.getElementById('notif-dropdown');
    const badge = document.getElementById('notif-badge');
    const list = document.getElementById('notif-list');

    if (!bell || !dropdown) return;

    let isOpen = false;

    // Toggle dropdown
    bell.addEventListener('click', (e) => {
        e.stopPropagation();
        isOpen = !isOpen;
        dropdown.classList.toggle('hidden', !isOpen);
        if (isOpen) fetchNotifications();
    });

    // Close on outside click
    document.addEventListener('click', (e) => {
        if (!dropdown.contains(e.target) && e.target !== bell) {
            isOpen = false;
            dropdown.classList.add('hidden');
        }
    });

    function fetchNotifications() {
        fetch('/notifications/api/recent')
            .then(r => r.json())
            .then(data => {
                renderNotifications(data.notifications || []);
                updateBadge(data.unread_count || 0);
            })
            .catch(() => {});
    }

    function renderNotifications(notifications) {
        if (!list) return;
        if (notifications.length === 0) {
            list.innerHTML = '<div class="px-4 py-6 text-center text-gray-600 text-xs">No notifications yet</div>';
            return;
        }
        list.innerHTML = notifications.map(n => `
            <a href="${n.link || '#'}" class="block px-4 py-3 border-b border-green-900/20 hover:bg-green-900/10 transition-colors ${n.read ? 'opacity-60' : ''}"
               onclick="markRead(${n.id})">
                <div class="flex items-start gap-2">
                    <span class="text-base">${n.icon}</span>
                    <div class="flex-1 min-w-0">
                        <div class="text-xs font-bold ${n.read ? 'text-gray-500' : 'text-matrix'}">${n.title}</div>
                        <div class="text-xs text-gray-600 truncate">${n.message}</div>
                        <div class="text-xs text-gray-700 mt-1">${n.time_ago}</div>
                    </div>
                    ${!n.read ? '<span class="w-2 h-2 rounded-full bg-matrix mt-1 flex-shrink-0"></span>' : ''}
                </div>
            </a>
        `).join('');
    }

    function updateBadge(count) {
        if (!badge) return;
        if (count > 0) {
            badge.textContent = count > 99 ? '99+' : count;
            badge.classList.remove('hidden');
        } else {
            badge.classList.add('hidden');
        }
    }

    window.markRead = function (id) {
        fetch(`/notifications/api/${id}/read`, { method: 'POST' })
            .then(() => fetchNotifications())
            .catch(() => {});
    };

    // Poll every 60s
    setInterval(function () {
        fetch('/notifications/api/count')
            .then(r => r.json())
            .then(data => updateBadge(data.unread_count || 0))
            .catch(() => {});
    }, 60000);

    // Initial count fetch
    fetch('/notifications/api/count')
        .then(r => r.json())
        .then(data => updateBadge(data.unread_count || 0))
        .catch(() => {});
})();
