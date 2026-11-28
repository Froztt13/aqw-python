(function () {
    var SLOT_IDS = ['slot1', 'slot2', 'slot3', 'slot4'];
    var roles = ['1', '2', '3', '4'];
    var slotInfo = {};           // { "1": { cls, scroll, kill_order }, ... }
    var logStreams = {
        slot1: [],
        slot2: [],
        slot3: [],
        slot4: [],
        System: []
    };
    var activeTab = 'slot1';

    var MECHANICS_BY_CLASS = {
        'lightcaster': {
            crystal_taunt: 'Right Crystal (m:3) odd',
            boss_taunt: 'Point rotation #3',
            heal: 'Skill 3 (<50% HP)'
        },
        'archpaladin': {
            crystal_taunt: 'Left Crystal (m:2) even',
            boss_taunt: 'Point rotation #1 (opens)',
            heal: 'Skill 2 (<50% HP)'
        },
        'lord of order': {
            crystal_taunt: 'Right Crystal (m:3) even',
            boss_taunt: 'Point rotation #4',
            heal: 'Skill 2 (<50% HP)'
        },
        'stonecrusher': {
            crystal_taunt: 'Left Crystal (m:2) odd',
            boss_taunt: 'Point rotation #2',
            heal: 'None'
        }
    };

    var EYE_OPEN_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:16px;height:16px;pointer-events:none"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>';
    var EYE_CLOSED_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:16px;height:16px;pointer-events:none"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"></path><line x1="1" y1="1" x2="23" y2="23"></line></svg>';
    var READY_CHECK_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" style="width:8px;height:8px;display:block;margin:0 auto"><polyline points="20 6 9 17 4 12"></polyline></svg>';

    function api() {
        try { return window.pywebview && window.pywebview.api; } catch (e) { return null; }
    }

    function whenApiReady(fn, tries) {
        tries = tries || 0;
        if (api()) { fn(api()); return; }
        if (tries > 40) { return; }
        setTimeout(function () { whenApiReady(fn, tries + 1); }, 250);
    }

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

    function part(label, val) {
        return '<span class="k">' + label + ':</span> ' + esc(val || '-');
    }

    function formatHP(value) {
        if (value >= 1000000) return (value / 1000000).toFixed(2) + 'M';
        if (value >= 1000) return (value / 1000).toFixed(1) + 'K';
        return value || 0;
    }

    function setRunningUI(running) {
        var btnStart = document.getElementById('btn-start');
        var btnStop = document.getElementById('btn-stop');
        if (!btnStart || !btnStop) return;
        if (running) {
            btnStart.classList.add('hidden');
            btnStop.classList.remove('hidden');
        } else {
            btnStop.classList.add('hidden');
            btnStart.classList.remove('hidden');
        }
        var serverEl = document.getElementById('server');
        var roomEl = document.getElementById('room');
        if (serverEl) serverEl.disabled = running;
        if (roomEl) roomEl.disabled = running;
    }

    function slotInfoHtml(slot) {
        var lo = slotInfo[slot];
        if (!lo) return '<span class="k">No loadout configured for this slot.</span>';
        var clsKey = String(lo.cls || '').toLowerCase();
        var mech = MECHANICS_BY_CLASS[clsKey] || {};
        var orderStr = (lo.kill_order && lo.kill_order.length)
            ? lo.kill_order.join(' → ') + ' → Gramiel The Graceful'
            : 'Gramiel The Graceful';
        return '<div><span class="cls">Slot ' + esc(slot) + ' &mdash; ' + esc(lo.cls) + '</span></div>' +
            '<div><span class="k">Scroll:</span> ' + esc(lo.scroll || 'Scroll of Enrage') + '</div>' +
            '<div style="margin-top:4px">' + part('Kill Order', orderStr) + '</div>' +
            '<div>' + part('Crystal Taunt', mech.crystal_taunt) + ' &middot; ' + part('Boss Taunt', mech.boss_taunt) + '</div>' +
            '<div>' + part('Party Heal', mech.heal) + '</div>' +
            '<span class="hint">Auto-equip: Class &amp; Scroll of Enrage only. Weapon, Helm &amp; Cape use what the character is currently wearing.</span>';
    }

    function updateSlotInfo(card) {
        var sel = card.querySelector('.slot-role');
        card.querySelector('[data-roleinfo]').innerHTML = slotInfoHtml(sel.value);
    }

    function updateConsoleTabs() {
        var tabsList = document.getElementById('console-tabs-list');
        if (!tabsList) return;
        var html = '';
        SLOT_IDS.forEach(function (sId, idx) {
            var card = document.querySelector('.slot-card[data-slot="' + sId + '"]');
            var userVal = card ? card.querySelector('.slot-user').value.trim() : '';
            var label = userVal ? ('Slot ' + (idx + 1) + ' (' + userVal + ')') : ('Slot ' + (idx + 1));
            var activeCls = (activeTab === sId) ? ' active' : '';
            html += '<button class="console-tab' + activeCls + '" data-source="' + sId + '">' + esc(label) + '</button>';
        });
        html += '<button class="console-tab' + (activeTab === 'System' ? ' active' : '') + '" data-source="System">System</button>';
        tabsList.innerHTML = html;

        Array.prototype.forEach.call(tabsList.querySelectorAll('.console-tab'), function (btn) {
            btn.onclick = function () {
                activeTab = btn.getAttribute('data-source') || 'slot1';
                Array.prototype.forEach.call(tabsList.querySelectorAll('.console-tab'), function (b) {
                    b.classList.remove('active');
                });
                btn.classList.add('active');
                renderActiveLogs();
            };
        });
    }

    function renderActiveLogs() {
        var log = document.getElementById('log');
        if (!log) return;
        log.innerHTML = '';
        var lines = logStreams[activeTab] || [];
        lines.forEach(function (entryHtml) {
            var line = document.createElement('div');
            line.className = 'log-line';
            line.innerHTML = entryHtml;
            log.appendChild(line);
        });
        var c = document.getElementById('chk-auto-scroll');
        if (!c || c.checked) {
            log.scrollTop = log.scrollHeight;
        }
    }

    function resolveStreamForUser(user) {
        if (!user || user === 'System') return 'System';
        var uLower = String(user).trim().toLowerCase();
        for (var i = 0; i < SLOT_IDS.length; i++) {
            var sId = SLOT_IDS[i];
            var card = document.querySelector('.slot-card[data-slot="' + sId + '"]');
            if (!card) continue;
            var slotUser = card.querySelector('.slot-user').value.trim().toLowerCase();
            if (slotUser && slotUser === uLower) {
                return sId;
            }
        }
        return 'System';
    }

    function autoSave() {
        var a = api();
        if (a && a.save_config) {
            a.save_config(collect());
        }
    }

    function defaultCooldownsHtml(sId) {
        var html = '';
        for (var k = 0; k <= 5; k++) {
            var label = k === 0 ? 'AA' : String(k);
            var extra = k === 5 ? ' skill-5-badge' : (k === 0 ? ' skill-0-badge' : '');
            html += '<div class="skill-cd-badge' + extra + ' ready" id="cd-' + sId + '-' + k + '">' +
                '<span class="skill-idx">' + label + '</span>' +
                '<span class="skill-cd-val">' + READY_CHECK_SVG + '</span>' +
                '</div>';
        }
        return html;
    }

    function buildSlot(i, sId) {
        var isSun = (i % 2 === 0);
        var card = document.createElement('div');
        card.className = 'slot-card ' + (isSun ? 'sun-theme' : 'moon-theme');
        card.dataset.slot = sId;
        var opts = roles.map(function (r) {
            var lo = slotInfo[r];
            var label = lo && lo.cls ? ('Slot ' + r + ' (' + lo.cls + ')') : ('Slot ' + r);
            return '<option value="' + esc(r) + '">' + esc(label) + '</option>';
        }).join('');
        card.innerHTML =
            '<div class="slot-header" style="display:flex;justify-content:space-between;align-items:center">' +
            '  <div class="slot-title-group" style="display:flex;align-items:center;gap:10px">' +
            '    <div class="slot-icon-box" style="display:flex;align-items:center;justify-content:center;width:28px;height:28px;border-radius:8px;background:rgba(168,85,247,.15);border:1px solid rgba(168,85,247,.3)">' +
            '      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:14px;height:14px;color:#c084fc"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon></svg>' +
            '    </div>' +
            '    <div style="display:flex;flex-direction:column">' +
            '      <span class="badge-role ' + (isSun ? 'sun' : 'moon') + '" style="font-size:.88rem;font-weight:700;line-height:1.2">Pane ' + (i + 1) + '</span>' +
            '      <span style="font-size:.68rem;color:var(--text-secondary,#94a3b8);font-weight:500">' + (i === 0 ? 'Leader' : 'Follower') + '</span>' +
            '    </div>' +
            '  </div>' +
            '  <div class="status-badge" data-badge>Offline</div>' +
            '</div>' +
            '<div class="slot-body">' +
            '  <div class="slot-inputs-container" id="' + sId + '-inputs-container" style="display:flex;flex-direction:column;gap:10px">' +
            '    <div class="form-group"><label>Loadout slot</label><select class="slot-role">' + opts + '</select></div>' +
            '    <div class="form-group"><label>Username</label><input type="text" class="slot-user" placeholder="Username" autocomplete="off"></div>' +
            '    <div class="form-group"><label>Password</label>' +
            '      <div class="password-wrapper">' +
            '        <input type="password" class="slot-pass" placeholder="Password" autocomplete="off">' +
            '        <button type="button" class="btn-toggle-password" tabindex="-1" title="Toggle password visibility">' + EYE_OPEN_SVG + '</button>' +
            '      </div>' +
            '    </div>' +
            '    <div class="role-info" data-roleinfo></div>' +
            '  </div>' +
            '  <div class="slot-running-display hidden" id="' + sId + '-running-display">' +
            '    <div class="info-row"><span class="info-label">Active Account</span><span class="info-value" id="' + sId + '-info-username">-</span></div>' +
            '    <div class="info-row"><span class="info-label">Class</span><span class="info-value" id="' + sId + '-info-class">-</span></div>' +
            '    <div class="info-row"><span class="info-label">Scroll of Enrage</span><span class="info-value" id="' + sId + '-info-soe" style="font-weight:bold">0 SoE</span></div>' +
            '  </div>' +
            '  <div class="telemetry-panel hidden" id="telemetry-' + sId + '">' +
            '    <div class="telemetry-row"><span class="tel-label">Map</span><span class="tel-val" id="tel-' + sId + '-map">-</span></div>' +
            '    <div class="telemetry-row"><span class="tel-label">Cell</span><span class="tel-val" id="tel-' + sId + '-cell">-</span></div>' +
            '    <div class="vitals-group">' +
            '      <div class="vital-bar-container">' +
            '        <div class="vital-label">HP: <span id="val-' + sId + '-hp">0/0</span></div>' +
            '        <div class="vital-bar hp"><div class="fill" id="bar-' + sId + '-hp" style="width:0%"></div></div>' +
            '      </div>' +
            '      <div class="vital-bar-container">' +
            '        <div class="vital-label">MP: <span id="val-' + sId + '-mp">0/0</span></div>' +
            '        <div class="vital-bar mp"><div class="fill" id="bar-' + sId + '-mp" style="width:0%"></div></div>' +
            '      </div>' +
            '    </div>' +
            '    <div class="telemetry-row flex-col" style="margin-top:8px">' +
            '      <div id="cooldowns-' + sId + '" class="cooldowns-container cooldowns-grid">' + defaultCooldownsHtml(sId) + '</div>' +
            '    </div>' +
            '  </div>' +
            '</div>';

        var toggleBtn = card.querySelector('.btn-toggle-password');
        if (toggleBtn) {
            toggleBtn.onclick = function (e) {
                e.preventDefault();
                var passInput = card.querySelector('.slot-pass');
                var isPass = passInput.type === 'password';
                passInput.type = isPass ? 'text' : 'password';
                toggleBtn.innerHTML = isPass ? EYE_CLOSED_SVG : EYE_OPEN_SVG;
            };
        }

        card.querySelector('.slot-role').value = String(i + 1);
        card.querySelector('.slot-role').onchange = function () {
            updateSlotInfo(card);
            autoSave();
        };
        card.querySelector('.slot-user').oninput = function () {
            updateConsoleTabs();
        };
        card.querySelector('.slot-user').onchange = autoSave;
        card.querySelector('.slot-pass').onchange = autoSave;
        updateSlotInfo(card);
        return card;
    }

    function applyConfig(config) {
        document.getElementById('server').value = config.server || 'Alteon';
        document.getElementById('room').value = config.room_number || 9099;
        var slots = config.slots || {};
        SLOT_IDS.forEach(function (sId, idx) {
            var card = document.querySelector('.slot-card[data-slot="' + sId + '"]');
            var s = slots[sId] || {};
            if (s.username) card.querySelector('.slot-user').value = s.username;
            if (s.password) card.querySelector('.slot-pass').value = s.password;
            card.querySelector('.slot-role').value = s.role || String(idx + 1);
            updateSlotInfo(card);
        });
        updateConsoleTabs();
    }

    function collect() {
        var config = {
            server: document.getElementById('server').value || 'Alteon',
            room_number: parseInt(document.getElementById('room').value || '9099', 10),
            missing_policy: 'stop',
            slots: {}
        };
        SLOT_IDS.forEach(function (sId) {
            var card = document.querySelector('.slot-card[data-slot="' + sId + '"]');
            config.slots[sId] = {
                username: card.querySelector('.slot-user').value.trim(),
                password: card.querySelector('.slot-pass').value,
                role: card.querySelector('.slot-role').value
            };
        });
        return config;
    }

    function renderMonsters(monsters) {
        var panel = document.getElementById('monsters-panel');
        var list = document.getElementById('monsters-list');
        if (!panel || !list) return;
        if (monsters && monsters.length > 0) {
            panel.classList.remove('hidden');
            list.innerHTML = monsters.map(function (mon) {
                var hp = Number(mon.hp || 0);
                var maxHp = Number(mon.max_hp || 0);
                var hpPct = maxHp > 0 ? ((hp / maxHp) * 100).toFixed(1) : 0;
                var formattedHp = hp.toLocaleString();
                var formattedMaxHp = maxHp.toLocaleString();
                return '<div class="monster-hp-card">' +
                    '<div class="monster-info-row">' +
                    '<span class="monster-name">' + esc(mon.name) + '</span>' +
                    '<span class="monster-hp-text">' + formattedHp + ' / ' + formattedMaxHp + ' (' + hpPct + '%)</span>' +
                    '</div>' +
                    '<div class="monster-hp-bar-bg"><div class="monster-hp-bar-fill" style="width:' + hpPct + '%"></div></div>' +
                    '</div>';
            }).join('');
        } else {
            panel.classList.add('hidden');
            list.innerHTML = '';
        }
    }

    function renderStatus(status) {
        var slots = (status && status.slots) || {};
        var anyRunning = !!(status && status.running);
        renderMonsters((status && status.monsters) || []);

        SLOT_IDS.forEach(function (sId, idx) {
            var card = document.querySelector('.slot-card[data-slot="' + sId + '"]');
            if (!card) return;
            var badge = card.querySelector('[data-badge]');
            var inputsContainer = document.getElementById(sId + '-inputs-container');
            var runningDisplay = document.getElementById(sId + '-running-display');
            var telemetryPanel = document.getElementById('telemetry-' + sId);
            var s = slots[sId];

            if (!s || !s.running) {
                badge.textContent = 'Offline';
                badge.className = 'status-badge';
                if (inputsContainer) inputsContainer.classList.remove('hidden');
                if (runningDisplay) runningDisplay.classList.add('hidden');
                if (telemetryPanel) telemetryPanel.classList.add('hidden');
                return;
            }

            anyRunning = true;
            if (s.is_dead) {
                badge.textContent = 'DEAD';
                badge.className = 'status-badge dead';
            } else {
                badge.textContent = s.is_connected ? 'Online' : 'Connecting...';
                badge.className = 'status-badge online';
            }

            if (inputsContainer) inputsContainer.classList.add('hidden');
            if (runningDisplay) {
                runningDisplay.classList.remove('hidden');
                var roleVal = card.querySelector('.slot-role').value || String(idx + 1);
                var lo = slotInfo[roleVal] || {};
                var infoUser = document.getElementById(sId + '-info-username');
                var infoClass = document.getElementById(sId + '-info-class');
                var infoSoe = document.getElementById(sId + '-info-soe');
                if (infoUser) infoUser.textContent = s.username || card.querySelector('.slot-user').value.trim() || '-';
                if (infoClass) infoClass.textContent = lo.cls ? ('Slot ' + roleVal + ' (' + lo.cls + ')') : ('Slot ' + roleVal);
                if (infoSoe) {
                    var qty = s.scroll_enrage_qty || 0;
                    infoSoe.textContent = qty + ' SoE';
                    infoSoe.style.color = qty >= 10 ? '#22c55e' : (qty > 0 ? '#f59e0b' : '#ef4444');
                }
            }

            if (telemetryPanel) {
                telemetryPanel.classList.remove('hidden');
                var mapEl = document.getElementById('tel-' + sId + '-map');
                var cellEl = document.getElementById('tel-' + sId + '-cell');
                var hpValEl = document.getElementById('val-' + sId + '-hp');
                var hpBarEl = document.getElementById('bar-' + sId + '-hp');
                var mpValEl = document.getElementById('val-' + sId + '-mp');
                var mpBarEl = document.getElementById('bar-' + sId + '-mp');
                var cooldownsEl = document.getElementById('cooldowns-' + sId);

                if (mapEl) mapEl.textContent = s.map || '-';
                if (cellEl) cellEl.textContent = (s.cell || '-') + ' (' + (s.pad || '-') + ')';

                var hp = s.hp || 0;
                var maxHp = s.max_hp || 0;
                var hpPct = maxHp > 0 ? Math.min(100, Math.max(0, (hp / maxHp) * 100)) : 0;
                if (hpValEl) hpValEl.textContent = hp + '/' + maxHp;
                if (hpBarEl) hpBarEl.style.width = hpPct + '%';

                var mp = s.mp || 0;
                var maxMp = s.max_mp || 0;
                var mpPct = maxMp > 0 ? Math.min(100, Math.max(0, (mp / maxMp) * 100)) : 0;
                if (mpValEl) mpValEl.textContent = mp + '/' + maxMp;
                if (mpBarEl) mpBarEl.style.width = mpPct + '%';

                if (cooldownsEl) {
                    var cds = s.cooldowns || { 0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0 };
                    var cdHtml = '';
                    for (var k = 0; k <= 5; k++) {
                        var cd = cds[k] || cds[String(k)] || 0;
                        var extraCls = k === 5 ? ' skill-5-badge' : (k === 0 ? ' skill-0-badge' : '');
                        var lbl = k === 0 ? 'AA' : String(k);
                        if (cd > 0) {
                            cdHtml += '<div class="skill-cd-badge on-cooldown' + extraCls + '" title="Skill ' + lbl + ' on cooldown">' +
                                '<span class="skill-idx">' + lbl + '</span>' +
                                '<span class="skill-cd-val">' + Number(cd).toFixed(1) + 's</span>' +
                                '</div>';
                        } else {
                            cdHtml += '<div class="skill-cd-badge ready' + extraCls + '" title="Skill ' + lbl + ' ready">' +
                                '<span class="skill-idx">' + lbl + '</span>' +
                                '<span class="skill-cd-val">' + READY_CHECK_SVG + '</span>' +
                                '</div>';
                        }
                    }
                    cooldownsEl.innerHTML = cdHtml;
                }
            }
        });

        setRunningUI(anyRunning);
    }

    window.addUltraLog = function (kind, key, user, html) {
        var target = resolveStreamForUser(user);
        if (!logStreams[target]) logStreams[target] = [];
        var entryHtml = '<span class="who">' + esc(user || 'System') + '</span> ' + html;
        logStreams[target].push(entryHtml);
        if (logStreams[target].length > 500) {
            logStreams[target].shift();
        }
        if (activeTab === target) {
            var log = document.getElementById('log');
            if (!log) return;
            var line = document.createElement('div');
            line.className = 'log-line';
            line.innerHTML = entryHtml;
            log.appendChild(line);
            while (log.childNodes.length > 500) { log.removeChild(log.firstChild); }
            var c = document.getElementById('chk-auto-scroll');
            if (!c || c.checked) { log.scrollTop = log.scrollHeight; }
        }
    };
    window.addSlaveLog = function (user, html) { window.addUltraLog('', '', user, html); };

    whenApiReady(function (a) {
        setRunningUI(false);
        var container = document.getElementById('slots');
        var ready = a.get_slots ? a.get_slots() : Promise.resolve({});
        ready.then(function (info) {
            slotInfo = info || {};
            SLOT_IDS.forEach(function (sId, i) { container.appendChild(buildSlot(i, sId)); });
            updateConsoleTabs();
            return a.load_config();
        }).then(function (config) {
            applyConfig(config || {});
            return a.get_status();
        }).then(function (status) {
            renderStatus(status);
        });

        document.getElementById('server').addEventListener('change', autoSave);
        document.getElementById('room').addEventListener('change', autoSave);

        document.getElementById('btn-start').onclick = function () {
            msg('');
            a.start_party(collect()).then(function (res) {
                if (!res || !res.success) { msg((res && res.error) || 'Failed to start', false); return; }
                setRunningUI(true);
                msg('Party starting...', true);
            });
        };
        document.getElementById('btn-stop').onclick = function () {
            a.stop_party().then(function () {
                setRunningUI(false);
                renderStatus({ running: false, slots: {}, monsters: [] });
                msg('Stopped.', true);
            });
        };
        var clearBtn = document.getElementById('btn-clear-logs');
        if (clearBtn) {
            clearBtn.onclick = function () {
                logStreams[activeTab] = [];
                var log = document.getElementById('log');
                if (log) log.innerHTML = '';
            };
        }

        setInterval(function () { a.get_status().then(renderStatus); }, 1000);
    });
})();
