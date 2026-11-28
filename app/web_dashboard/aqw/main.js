(function () {
    var BOT_PRESET = [
        "Gem of Nulgath", "Diamond of Nulgath", "Voucher of Nulgath (non-mem)",
        "Tainted Gem", "Dark Crystal Shard"
    ];

    //: One entry per tab.  The editor is a single persistent form that reads
    //: from / writes to accounts[active], so switching tabs never rebuilds it.
    var accounts = [];
    var active = 0;
    var runningNames = {};   // username -> true while its bot is running

    function api() { return window.pywebview && window.pywebview.api; }

    function esc(s) {
        return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
            return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c];
        });
    }

    function msg(text, ok) {
        var el = document.getElementById('msg');
        if (!el) return;
        el.textContent = text || '';
        el.className = 'cfg-msg' + (text ? (ok ? ' ok' : ' err') : '');
    }

    function el(id) { return document.getElementById(id); }

    function accountTemplate() {
        return {
            username: "", password: "", server: "Artix", room_number: "1",
            bot_path: "", farm_class: "", solo_class: "",
            whitelist: BOT_PRESET.slice(),
            auto_relogin: true, show_chat: true, mute_spam: true, anti_mod: true,
            bot_external: false, bot_parent_dir: ""
        };
    }

    function current() { return accounts[active]; }

    // ---- tabs -------------------------------------------------------
    function tabLabel(i) {
        var a = accounts[i] || {};
        var user = (a.username || '').trim();
        // Running -> the account name; otherwise a default name.
        if (user && runningNames[user]) return user;
        return 'Account ' + (i + 1);
    }

    function renderTabs() {
        var bar = el('account-tabs');
        bar.innerHTML = '';
        accounts.forEach(function (a, i) {
            var wrap = document.createElement('div');
            wrap.className = 'aqw-tab' + (i === active ? ' active' : '');

            var lbl = document.createElement('button');
            lbl.className = 'aqw-tab-label';
            lbl.innerHTML = ((tabLabel(i) !== ('Account ' + (i + 1))) ? '&#9679; ' : '') + esc(tabLabel(i));
            lbl.title = tabLabel(i);
            lbl.onclick = function () { active = i; renderTabs(); loadEditor(); };

            var x = document.createElement('button');
            x.className = 'aqw-tab-x';
            x.textContent = '\u00d7';
            x.disabled = !!runningNames[(a.username || '').trim()];
            x.title = x.disabled ? 'Stop the bot before removing' : 'Remove account';
            x.onclick = function (e) { e.stopPropagation(); if (x.disabled) return; removeAccount(i); };

            wrap.appendChild(lbl);
            wrap.appendChild(x);
            bar.appendChild(wrap);
        });
    }

    // ---- editor <-> accounts ---------------------------------------
    function loadEditor() {
        var a = current() || accountTemplate();
        el('f-user').value = a.username || '';
        el('f-pass').value = a.password || '';
        el('f-server').value = a.server || 'Artix';
        el('f-room').value = a.room_number || '1';
        el('f-script').value = a.bot_path || '';
        el('f-script').dataset.external = a.bot_external ? '1' : '';
        el('f-script').dataset.parent = a.bot_parent_dir || '';
        el('f-farm').value = a.farm_class || '';
        el('f-solo').value = a.solo_class || '';
        el('f-whitelist').value = Array.isArray(a.whitelist) ? a.whitelist.join(', ') : (a.whitelist || '');
        el('editor-title').textContent = tabLabel(active);
        renderEditorStatus();
        renderLog();
        el('chk-items').checked = !!a._showItems;
        updateItemsCard();
        refreshScriptCommands();
    }

    function syncFromEditor() {
        var a = current();
        if (!a) return;
        a.username = el('f-user').value;
        a.password = el('f-pass').value;
        a.server = el('f-server').value || 'Artix';
        a.room_number = el('f-room').value || '1';
        a.bot_path = el('f-script').value;
        a.bot_external = el('f-script').dataset.external === '1';
        a.bot_parent_dir = el('f-script').dataset.parent || '';
        a.farm_class = el('f-farm').value;
        a.solo_class = el('f-solo').value;
        a.whitelist = el('f-whitelist').value.split(',').map(function (s) { return s.trim(); }).filter(Boolean);
    }

    // ---- items explorer (inventory / bank / temp) -------------------
    var itemsTab = 'inventory';
    var itemsData = { inventory: [], bank: [], temp: [] };
    var itemsSig = '';

    function itemsKey() {
        var a = current();
        return a && (a.username || '').trim();
    }

    function updateItemsCard() {
        var a = current() || {};
        var card = el('items-card');
        if (!card) return;
        var show = !!a._showItems;
        card.style.display = show ? '' : 'none';
        if (show) {
            el('items-owner').textContent = itemsKey() || '(no username)';
            pollItems();
        }
    }

    function pollItems() {
        var card = el('items-card');
        if (!card || card.style.display === 'none') return;
        var key = itemsKey();
        if (!key) { itemsData = { inventory: [], bank: [], temp: [] }; renderItems(); return; }
        api().get_items(key).then(function (data) {
            itemsData = data || { inventory: [], bank: [], temp: [] };
            renderItems();
        }).catch(function () {});
    }

    function renderItems() {
        var box = el('items-groups');
        if (!box) return;
        var items = (itemsData && itemsData[itemsTab]) || [];

        // Nothing changed -> don't rebuild (no flicker, no scroll jump).
        var sig = itemsTab + '\u0000' + JSON.stringify(itemsData);
        if (sig === itemsSig && box.childNodes.length) { return; }

        // Keep the reader's place: remember each group body's scroll and the page.
        var page = document.querySelector('.app-body') || document.scrollingElement;
        var pageTop = page ? page.scrollTop : 0;
        var keep = {};
        box.querySelectorAll('.item-group').forEach(function (g) {
            var t = g.querySelector('.item-group-title');
            var b = g.querySelector('.item-group-body');
            if (t && b) { keep[t.dataset.slot || ''] = b.scrollTop; }
        });

        itemsSig = sig;
        if (!items.length) {
            box.innerHTML = '<p class="cfg-empty">No items.</p>';
        } else {
            var groups = {};
            items.forEach(function (it) {
                var slot = it.slot || 'Misc';
                if (!groups[slot]) { groups[slot] = []; }
                groups[slot].push(it);
            });
            box.innerHTML = Object.keys(groups).sort().map(function (slot) {
                var rows = groups[slot].map(function (it) {
                    var meta = [];
                    if (it.level) { meta.push('Lv' + it.level); }
                    if (it.dps) { meta.push('DPS ' + it.dps); }
                    if (it.rarity) { meta.push('R' + it.rarity); }
                    if (it.enh) { meta.push('Enh: ' + it.enh); }
                    if (it.equipped) { meta.push('equipped'); }
                    return '<div class="item-row">' +
                        '<span class="qty">' + (it.qty || 1) + 'x</span>' +
                        '<span class="nm">' + esc(it.name) + '</span>' +
                        (meta.length ? '<span class="meta">' + esc(meta.join(' \u00b7 ')) + '</span>' : '') +
                        '</div>';
                }).join('');
                return '<div class="item-group"><div class="item-group-title" data-slot="' + esc(slot) + '">' + esc(slot) +
                    ' <span class="k">(' + groups[slot].length + ')</span></div>' +
                    '<div class="item-group-body">' + rows + '</div></div>';
            }).join('');
            box.querySelectorAll('.item-group').forEach(function (g) {
                var t = g.querySelector('.item-group-title');
                var b = g.querySelector('.item-group-body');
                if (t && b && keep[t.dataset.slot || ''] != null) {
                    b.scrollTop = keep[t.dataset.slot || ''];
                }
            });
        }
        if (page) { page.scrollTop = pageTop; }
    }

    // ---- accounts ---------------------------------------------------
    function addAccount(acc) {
        accounts.push(acc || accountTemplate());
        active = accounts.length - 1;
        renderTabs();
        loadEditor();
    }

    function removeAccount(i) {
        accounts.splice(i, 1);
        if (!accounts.length) { accounts.push(accountTemplate()); }
        if (active >= accounts.length) { active = accounts.length - 1; }
        renderTabs();
        loadEditor();
    }

    function accountPayload(acc) {
        return {
            username: (acc.username || '').trim(),
            password: acc.password || '',
            server: acc.server || 'Artix',
            room_number: acc.room_number || '1',
            bot_path: (acc.bot_path || '').trim(),
            farm_class: (acc.farm_class || '').trim(),
            solo_class: (acc.solo_class || '').trim(),
            whitelist: acc.whitelist || [],
            auto_relogin: true, show_chat: true, mute_spam: true, anti_mod: true,
            bot_external: !!acc.bot_external,
            bot_parent_dir: acc.bot_parent_dir || ''
        };
    }

    // ---- status -----------------------------------------------------
    function setEditorDisabled(disabled) {
        ['f-user', 'f-pass', 'f-server', 'f-room',
         'f-script', 'f-farm', 'f-solo', 'f-whitelist', 'btn-browse'].forEach(function (id) {
            var node = el(id);
            if (node) { node.disabled = disabled; }
        });
    }

    function renderAccountToggle(running) {
        var btn = el('btn-account-toggle');
        if (!btn) return;
        if (running) { btn.textContent = 'STOP'; btn.className = 'btn btn-danger btn-small'; }
        else { btn.textContent = 'START'; btn.className = 'btn btn-success btn-small'; }
    }

    function renderEditorStatus() {
        var a = current() || {};
        var user = (a.username || '').trim();
        var badge = el('editor-badge');
        var sub = el('editor-sub');
        var st = el('editor-status');
        var s = runningNames[user] ? runningStatus[user] : null;
        renderAccountToggle(!!s);
        setEditorDisabled(!!s);
        if (!s) {
            badge.textContent = 'Offline';
            badge.className = 'status-badge';
            badge.style.color = '';
            sub.textContent = 'not running';
            st.innerHTML = '<span class="pill">idle</span>';
            return;
        }
        badge.textContent = 'Online';
        badge.className = 'status-badge online';
        badge.style.color = '';
        sub.textContent = 'running';
        var hp = s.max_hp ? Math.round(s.hp / s.max_hp * 100) : 0;
        st.innerHTML =
            '<span class="pill">' + esc(s.map || '-') + ' / ' + esc(s.cell || '-') + '</span>' +
            '<span class="pill">HP ' + hp + '%</span>' +
            '<span class="pill">MP ' + (s.mp || 0) + '</span>' +
            (s.is_dead ? '<span class="pill" style="color:#f87171">dead</span>' : '');
    }

    var runningStatus = {};   // username -> status object
    var currentCommandsKey = '';
    var currentCommandsList = [];
    var lastHighlightedIdx = -1;

    function padCmdIdx(idx, total) {
        var width = total >= 100 ? 3 : 2;
        var s = String(idx);
        while (s.length < width) { s = '0' + s; }
        return '[' + s + ']';
    }

    function syncCmdsPanelHeight() {
        var panel = el('cmds-panel');
        var accCard = el('account-card');
        if (!panel || !accCard || panel.style.display === 'none') return;
        if (window.innerWidth <= 960) {
            panel.style.height = '';
            return;
        }
        var h = accCard.offsetHeight;
        if (h > 0) { panel.style.height = h + 'px'; }
    }

    function renderCommandsList() {
        var panel = el('cmds-panel');
        var listEl = el('cmds-list');
        var countEl = el('cmds-count');
        if (!panel || !listEl) return;

        if (!currentCommandsList.length) {
            panel.style.display = 'none';
            panel.style.height = '';
            listEl.innerHTML = '';
            lastHighlightedIdx = -1;
            return;
        }
        panel.style.display = '';
        syncCmdsPanelHeight();
        if (countEl) { countEl.textContent = '(' + currentCommandsList.length + ')'; }
        var total = currentCommandsList.length;
        listEl.innerHTML = currentCommandsList.map(function (c) {
            var kind = c.kind || 'default';
            return '<div class="aqw-cmd-row cmd-' + esc(kind) + '" data-idx="' + c.index + '" title="' + esc(c.text) + '">' +
                '<span class="aqw-cmd-idx">' + padCmdIdx(c.index, total) + '</span>' +
                '<span class="aqw-cmd-txt">' + esc(c.text) + '</span>' +
                '</div>';
        }).join('');
        lastHighlightedIdx = -1;
        highlightRunningCommand();
    }

    function highlightRunningCommand() {
        var listEl = el('cmds-list');
        var pill = el('cmds-active-pill');
        if (!listEl || !currentCommandsList.length) {
            if (pill) { pill.style.display = 'none'; }
            return;
        }
        var a = current() || {};
        var user = (a.username || '').trim();
        var s = runningNames[user] ? runningStatus[user] : null;
        var activeIdx = (s && s.is_sequential && typeof s.cmd_index === 'number') ? s.cmd_index : -1;

        if (activeIdx < 0 || activeIdx >= currentCommandsList.length) {
            if (pill) { pill.style.display = 'none'; }
        } else if (pill) {
            pill.style.display = '';
            pill.textContent = padCmdIdx(activeIdx, currentCommandsList.length);
        }

        if (activeIdx === lastHighlightedIdx) return;
        var prev = listEl.querySelector('.aqw-cmd-row.active');
        if (prev) { prev.classList.remove('active'); }
        if (activeIdx >= 0) {
            var row = listEl.querySelector('.aqw-cmd-row[data-idx="' + activeIdx + '"]');
            if (row) {
                row.classList.add('active');
                try { row.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); } catch (e) { row.scrollIntoView(false); }
            }
        }
        lastHighlightedIdx = activeIdx;
    }

    function refreshScriptCommands() {
        var a = current() || {};
        var path = (a.bot_path || '').trim();
        var key = path + '|' + (a.bot_external ? '1' : '0') + '|' + (a.bot_parent_dir || '');
        if (!path || !api() || !api().get_script_commands) {
            currentCommandsKey = '';
            currentCommandsList = [];
            renderCommandsList();
            return;
        }
        if (key === currentCommandsKey && currentCommandsList.length) {
            highlightRunningCommand();
            return;
        }
        currentCommandsKey = key;
        api().get_script_commands(path, !!a.bot_external, a.bot_parent_dir || '').then(function (res) {
            if (currentCommandsKey !== key) return;
            currentCommandsList = (res && res.is_sequential && Array.isArray(res.commands)) ? res.commands : [];
            renderCommandsList();
        }).catch(function () {
            currentCommandsList = [];
            renderCommandsList();
        });
    }

    function setStatuses(statuses) {
        runningNames = {};
        runningStatus = {};
        (statuses || []).forEach(function (s) {
            if (s.running) { runningNames[s.key] = true; runningStatus[s.key] = s; }
        });
        renderTabs();
        el('editor-title').textContent = tabLabel(active);
        renderEditorStatus();
        highlightRunningCommand();
    }

    // ---- log (per tab) ---------------------------------------------
    var buffers = {};        // key -> [html line, ...]
    var MAX_LINES = 500;

    function autoScrollOn() {
        var c = el('chk-auto-scroll');
        return !c || c.checked;
    }

    function activeKey() {
        var a = current();
        var u = a && (a.username || '').trim();
        return u || '__system__';
    }

    function renderLog() {
        var log = el('log');
        if (!log) return;
        var lines = buffers[activeKey()] || [];
        log.innerHTML = lines.map(function (h) { return '<div>' + h + '</div>'; }).join('');
        if (autoScrollOn()) { log.scrollTop = log.scrollHeight; }
    }

    function appendLog(key, html) {
        // A line belongs to its account tab; anything else (System/unknown)
        // goes to whichever tab is on screen.
        var isAccount = accounts.some(function (a) { return (a.username || '').trim() === key; });
        var target = isAccount ? key : activeKey();
        var line = '<span class="who">' + esc(key || '') + '</span> ' + html;
        if (!buffers[target]) { buffers[target] = []; }
        buffers[target].push(line);
        while (buffers[target].length > MAX_LINES) { buffers[target].shift(); }
        if (target === activeKey()) {
            var log = el('log');
            if (log) {
                var d = document.createElement('div');
                d.innerHTML = line;
                log.appendChild(d);
                while (log.childNodes.length > MAX_LINES) { log.removeChild(log.firstChild); }
                if (autoScrollOn()) { log.scrollTop = log.scrollHeight; }
            }
        }
    }

    window.addSoloLog = function (key, html) { appendLog(key, html); };
    window.addSlaveLog = function (user, html) { appendLog(user, html); };

    // ---- wire -------------------------------------------------------
    window.whenApiReady(function (a) {
        ['f-user', 'f-pass', 'f-room', 'f-farm', 'f-solo', 'f-whitelist'].forEach(function (id) {
            el(id).addEventListener('input', function () { syncFromEditor(); renderTabs(); });
        });
        el('f-server').addEventListener('change', syncFromEditor);
        el('f-script').addEventListener('change', syncFromEditor);
        el('f-server').addEventListener('input', syncFromEditor);

        var togglePassBtn = el('btn-toggle-pass');
        if (togglePassBtn) {
            togglePassBtn.onclick = function () {
                var p = el('f-pass');
                if (!p) return;
                if (p.type === 'password') {
                    p.type = 'text';
                    togglePassBtn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:16px;height:16px"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"></path><line x1="1" y1="1" x2="23" y2="23"></line></svg>';
                } else {
                    p.type = 'password';
                    togglePassBtn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:16px;height:16px"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>';
                }
            };
        }

        el('btn-browse').onclick = function () {
            a.select_script().then(function (result) {
                if (!result) return;
                el('f-script').value = result.path || '';
                el('f-script').dataset.external = result.external ? '1' : '';
                el('f-script').dataset.parent = result.parent_dir || '';
                syncFromEditor();
                refreshScriptCommands();
            }).catch(function (err) {
                msg('Browse failed: ' + (err && err.message ? err.message : err), false);
            });
        };

        el('btn-add').onclick = function () { addAccount(); };

        el('btn-account-toggle').onclick = function () {
            syncFromEditor();
            var acc = current() || {};
            var user = (acc.username || '').trim();
            if (runningNames[user]) {
                msg('');
                a.stop_one(user).then(function (res) {
                    if (!res || !res.success) { msg((res && res.error) || 'Failed to stop', false); return; }
                    msg('Stopped ' + user + '.', true);
                    a.get_statuses().then(setStatuses);
                });
            } else {
                if (!user) { msg('Username is required.', false); return; }
                msg('');
                a.save_config({ accounts: accounts.map(function (x) { return accountPayload(x); }) });
                a.start_one(accountPayload(acc)).then(function (res) {
                    if (!res || !res.success) { msg((res && res.error) || 'Failed to start', false); return; }
                    msg('Started ' + user + '.', true);
                    a.get_statuses().then(setStatuses);
                });
            }
        };
        el('btn-start').onclick = function () {
            syncFromEditor();
            var payload = accounts.map(function (acc) { return accountPayload(acc); });
            msg('');
            a.start_bots({ accounts: payload }).then(function (res) {
                if (!res || !res.success) { msg((res && res.error) || 'Failed to start', false); return; }
                var extra = (res.errors && res.errors.length) ? (' (' + res.errors.join('; ') + ')') : '';
                msg('Started ' + (res.started || 0) + ' account(s).' + extra, true);
                a.get_statuses().then(setStatuses);
            });
        };
        el('btn-stop').onclick = function () {
            a.stop_bots().then(function () {
                runningNames = {}; runningStatus = {};
                renderTabs(); el('editor-title').textContent = tabLabel(active); renderEditorStatus();
                msg('Stopped.', true);
            });
        };
        var clearBtn = el('btn-clear-logs');
        if (clearBtn) { clearBtn.onclick = function () { buffers[activeKey()] = []; el('log').innerHTML = ''; }; }

        a.load_config().then(function (config) {
            var list = (config && config.accounts) || [];
            accounts = list.length ? list : [accountTemplate()];
            active = 0;
            renderTabs();
            loadEditor();
        });

        setInterval(function () { a.get_statuses().then(setStatuses); }, 1500);
        window.addEventListener('resize', syncCmdsPanelHeight);
        try {
            var accCard = el('account-card');
            if (accCard && window.ResizeObserver) {
                new ResizeObserver(syncCmdsPanelHeight).observe(accCard);
            }
        } catch (e) {}

        var itemsChk = el('chk-items');
        if (itemsChk) {
            itemsChk.onchange = function () {
                var a2 = current();
                if (a2) { a2._showItems = itemsChk.checked; }
                updateItemsCard();
            };
        }
        document.querySelectorAll('#items-tabs .items-tab').forEach(function (b) {
            b.onclick = function () {
                itemsTab = b.dataset.list || 'inventory';
                document.querySelectorAll('#items-tabs .items-tab').forEach(function (x) {
                    x.classList.toggle('active', x === b);
                });
                pollItems();
            };
        });
        setInterval(pollItems, 2000);
    });
})();
