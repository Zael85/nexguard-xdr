const glow = document.getElementById('mouse-glow');
document.addEventListener('mousemove', (e) => {
    glow.style.left = `${e.clientX}px`;
    glow.style.top = `${e.clientY}px`;
});

const canvas = document.getElementById('ecg-canvas');
const ctx = canvas.getContext('2d');
let ecgData = [], phase = 0, currentCpu = 12;

function resizeCanvas() {
    if (!canvas) return;
    canvas.width = canvas.clientWidth;
    canvas.height = canvas.clientHeight;
}
window.addEventListener('resize', resizeCanvas);
resizeCanvas();

function drawECG() {
    if (!canvas.width) resizeCanvas();
    const w = canvas.width, h = canvas.height, mid = h / 2;
    ctx.clearRect(0, 0, w, h);

    ctx.strokeStyle = 'rgba(0, 255, 136, 0.05)';
    ctx.lineWidth = 1;
    for (let x = 0; x < w; x += 28) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke(); }
    for (let y = 0; y < h; y += 28) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }

    const bpmFactor = 0.85 + (currentCpu / 65);
    phase = (phase + bpmFactor) % 90;
    const amp = (h * 0.34) * (0.75 + (currentCpu / 150));

    let yVal = mid;
    if (phase >= 10 && phase < 18) {
        yVal = mid - Math.sin(((phase - 10) / 8) * Math.PI) * (amp * 0.22);
    } else if (phase >= 24 && phase < 27) {
        yVal = mid + ((phase - 24) / 3) * (amp * 0.25);
    } else if (phase >= 27 && phase < 31) {
        const t = (phase - 27) / 4;
        yVal = mid + (amp * 0.25) - Math.sin(t * Math.PI) * (amp * 1.25);
    } else if (phase >= 31 && phase < 35) {
        const t = (phase - 31) / 4;
        yVal = mid + Math.sin(t * Math.PI) * (amp * 0.45);
    } else if (phase >= 44 && phase < 56) {
        yVal = mid - Math.sin(((phase - 44) / 12) * Math.PI) * (amp * 0.32);
    } else {
        yVal = mid + Math.sin(phase * 0.4) * 1.2;
    }

    ecgData.push(yVal);
    const maxPts = Math.floor(w / 1.5);
    while (ecgData.length > maxPts) ecgData.shift();

    ctx.beginPath();
    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';
    ctx.strokeStyle = '#00ff88';
    ctx.lineWidth = 2.2;
    ctx.shadowBlur = 10;
    ctx.shadowColor = '#00ff88';

    for (let i = 0; i < ecgData.length; i++) {
        const px = i * 1.5;
        if (i === 0) ctx.moveTo(px, ecgData[i]);
        else ctx.lineTo(px, ecgData[i]);
    }
    ctx.stroke();

    if (ecgData.length > 0) {
        const lastX = (ecgData.length - 1) * 1.5;
        const lastY = ecgData[ecgData.length - 1];
        ctx.fillStyle = '#ffffff';
        ctx.beginPath();
        ctx.arc(lastX, lastY, 3, 0, Math.PI * 2);
        ctx.fill();
    }

    ctx.shadowBlur = 0;
    requestAnimationFrame(drawECG);
}
drawECG();

function switchTab(tabId, btn) {
    document.querySelectorAll('.tab-pane').forEach(el => el.classList.remove('active'));
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    document.getElementById(tabId).classList.add('active');
    if (btn) btn.classList.add('active');
    if (tabId !== 'tab-home') loadModules();
    if (tabId === 'tab-procs') loadProcesses();
}

async function updateTelemetry() {
    try {
        const res = await fetch('/api/telemetry');
        const d = await res.json();
        currentCpu = d.cpu;
        document.getElementById('v-temp').innerText = `${d.temp}°C`;
        document.getElementById('top-temp').innerText = `${d.temp}°C`;
        document.getElementById('v-cpu').innerText = `${Math.round(d.cpu)}%`;
        document.getElementById('v-ram').innerText = `${Math.round(d.ram)}%`;
        document.getElementById('v-net').innerText = `${d.net_kbps} KB/s`;
        document.getElementById('v-disk').innerText = `${Math.round(d.disk)}% • ${d.procs}`;
        document.getElementById('bpm-txt').innerText = `${Math.round(64 + d.cpu * 0.8)} BPM`;
        document.getElementById('b-temp').style.width = `${Math.min(d.temp, 100)}%`;
        document.getElementById('b-cpu').style.width = `${d.cpu}%`;
        document.getElementById('b-ram').style.width = `${d.ram}%`;
        document.getElementById('b-net').style.width = `${Math.min(d.net_kbps / 5, 100)}%`;
        document.getElementById('b-disk').style.width = `${d.disk}%`;
    } catch (e) {}
}
setInterval(updateTelemetry, 1500);
updateTelemetry();

async function loadModules() {
    const res = await fetch('/api/modules');
    const data = await res.json();
    document.getElementById('fim-tbody').innerHTML = data.fim.files.map(f => `<tr><td>${f.path}</td><td><code>${f.hash}</code></td><td class="green-txt">${f.status}</td></tr>`).join('');
    document.getElementById('net-tbody').innerHTML = data.net.connections.map(c => `<tr><td>${c.local}</td><td>${c.remote}</td><td>${c.status}</td><td>${c.pid}</td><td class="${c.risk==='ALTO'?'accent-txt':'green-txt'}">${c.risk}</td></tr>`).join('');
    document.getElementById('logs-tbody').innerHTML = data.logs.map(l => `<tr><td>${l.time}</td><td>${l.module}</td><td>${l.severity}</td><td>${l.message}</td><td>${l.action}</td></tr>`).join('');
    document.getElementById('w3-tbody').innerHTML = data.wallets.map(w => `<tr><td>${w.network}</td><td><code>${w.address}</code></td><td>${w.label}</td><td class="green-txt">${w.status}</td></tr>`).join('');
}
loadModules();

function setTheme(theme) {
    document.body.setAttribute('data-theme', theme);
    saveProfile({ theme });
}
const emojis = ['🛡️', '⚡', '🤖', '🔥', '🦅', '👁️', '🐉', '🚀'];
let eIdx = 0;
function cycleEmoji() {
    eIdx = (eIdx + 1) % emojis.length;
    document.getElementById('status-emoji').innerText = emojis[eIdx];
    document.getElementById('badge-emoji').innerText = emojis[eIdx];
    saveProfile({ emoji: emojis[eIdx] });
}
function saveName() { saveProfile({ name: document.getElementById('profile-name').innerText.trim() || 'Zael85' }); }
function uploadAvatar(ev) {
    const file = ev.target.files[0];
    if (!file) return;
    const r = new FileReader();
    r.onload = (e) => { document.getElementById('avatar-img').src = e.target.result; saveProfile({ avatar: e.target.result }); };
    r.readAsDataURL(file);
}
function toggleMode() {
    const isPro = document.getElementById('mode-toggle').checked;
    document.body.className = isPro ? 'pro-mode' : 'free-mode';
    document.getElementById('mode-banner').className = isPro ? 'mode-pill pro-on' : 'mode-pill free-on';
    document.getElementById('mode-banner').innerText = isPro ? 'PRO ENTERPRISE ATIVO' : 'MODO RESIDENCIAL';
    document.getElementById('license-label').innerText = isPro ? 'Quantum XDR Enterprise' : 'Residencial Gratuita';
    saveProfile({ mode: isPro ? 'PRO' : 'FREE' });
}
async function saveProfile(p) { await fetch('/api/profile', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(p) }); }

async function auditPassword() {
    const password = document.getElementById('pwd-input').value;
    const res = await fetch('/api/password/audit', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({ password }) });
    const d = await res.json();
    document.getElementById('pwd-result').innerText = `Força: ${d.score}% (${d.level}) | Senha Militar Gerada: ${d.suggested}`;
}
async function addWallet() {
    const network = document.getElementById('w3-net').value;
    const address = document.getElementById('w3-addr').value;
    const res = await fetch('/api/web3/add', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({ network, address, label: 'Carteira Conectada' }) });
    const d = await res.json();
    if (d.ok) { document.getElementById('w3-addr').value = ''; loadModules(); appendLog(`[WEB3] Carteira ${network} adicionada ao escudo Watch-Only.`); }
}
async function resetFim() { await fetch('/api/fim/reset', { method: 'POST' }); appendLog('[FIM] Baseline recalibrada.'); loadModules(); }
async function blockIp() {
    const ip = document.getElementById('ip-input').value;
    const res = await fetch('/api/soar/block', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({ ip }) });
    const d = await res.json();
    document.getElementById('soar-msg').innerText = d.msg;
    appendLog(`[SOAR] ${d.msg}`);
}
let qActive = false;
async function toggleQuarantine() {
    qActive = !qActive;
    const res = await fetch('/api/quarantine', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({ enable: qActive }) });
    const d = await res.json();
    addChatMsg(qActive ? '🚨 Host isolado da rede (Quarentena Ativa)!' : '✅ Conexão de rede restaurada.', 'ai');
    appendLog(`[QUARENTENA] ${d.msg}`);
}
async function triggerSimulation() {
    const res = await fetch('/api/simulate', { method: 'POST' });
    const d = await res.json();
    d.logs.forEach(l => appendLog(l));
    addChatMsg(d.ai_msg, 'ai');
}
async function sendChat() {
    const inp = document.getElementById('chat-input');
    const txt = inp.value.trim();
    if (!txt) return;
    addChatMsg(txt, 'user');
    inp.value = '';
    const res = await fetch('/api/copilot', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({ message: txt }) });
    const d = await res.json();
    addChatMsg(d.reply, 'ai');
    if (d.action && d.action.type === 'theme') setTheme(d.action.value);
    if (d.action && d.action.type === 'simulate') triggerSimulation();
}
function addChatMsg(text, who) {
    const box = document.getElementById('chat-box');
    box.innerHTML += `<div class="msg ${who}">${text}</div>`;
    box.scrollTop = box.scrollHeight;
}
function appendLog(text) {
    const b = document.getElementById('log-stream');
    b.innerHTML += `<div>[${new Date().toLocaleTimeString()}] ${text}</div>`;
    b.scrollTop = b.scrollHeight;
}
async function runQuickScan() {
    appendLog('🔍 Executando Varredura 360°...');
    const res = await fetch('/api/scan', { method: 'POST' });
    const d = await res.json();
    d.logs.forEach(l => appendLog(l));
}


const tooltip = document.getElementById('cyber-tooltip');
document.addEventListener('mouseover', (e) => {
    const target = e.target.closest('[data-tip], button, .motor-card, .v-card');
    if (!target) { tooltip.classList.remove('visible'); return; }
    const text = target.getAttribute('data-tip') || target.innerText.trim().slice(0, 60);
    if (text) {
        tooltip.innerText = text;
        tooltip.classList.add('visible');
    }
});
document.addEventListener('mousemove', (e) => {
    if (!tooltip.classList.contains('visible')) return;
    const x = Math.min(e.clientX + 14, window.innerWidth - 270);
    const y = Math.min(e.clientY + 16, window.innerHeight - 50);
    tooltip.style.left = `${x}px`;
    tooltip.style.top = `${y}px`;
});
document.addEventListener('mouseout', (e) => {
    if (!e.relatedTarget || !e.relatedTarget.closest('[data-tip], button, .motor-card, .v-card')) {
        tooltip.classList.remove('visible');
    }
});

function playCyberBeep(freq = 680, duration = 0.06) {
    try {
        const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.type = 'sine';
        osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
        gain.gain.setValueAtTime(0.03, audioCtx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.0001, audioCtx.currentTime + duration);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start();
        osc.stop(audioCtx.currentTime + duration);
    } catch (e) {}
}
document.addEventListener('click', (e) => {
    if (e.target.closest('button')) playCyberBeep(740, 0.05);
});

function winAction(act) {
    if (window.pywebview && window.pywebview.api) {
        window.pywebview.api[act]();
    } else if (act === 'close') {
        window.close();
    }
}

async function refreshVaultStatus() {
    try {
        const res = await fetch('/api/vault/status');
        const d = await res.json();
        const box = document.getElementById('vault-display');
        if (!box) return;
        if (d.exists) {
            box.innerText = `🛡️ COFRE ATIVO | Endereço: ${d.address} | ID Quântico: ${d.quantum_id} | Cifra: ${d.algo}`;
        } else {
            box.innerText = '⚠️ Nenhum Cofre Quântico salvo neste PC. Crie uma carteira acima ou abra usando suas 12 palavras.';
        }
    } catch (e) {}
}
refreshVaultStatus();

async function createNativeVault() {
    const password = document.getElementById('vault-pwd').value;
    const res = await fetch('/api/vault/create', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ password })
    });
    const d = await res.json();
    const box = document.getElementById('vault-display');
    if (d.ok) {
        box.innerText = `✅ CARTEIRA CRIADA! Endereço: ${d.address} | ID: ${d.quantum_id}\n🔑 ANOTE SUAS 12 PALAVRAS: [ ${d.seed_phrase} ]`;
        appendLog(`[QUANTUM-VAULT] Carteira Nativa Pós-Quântica criada e cifrada: ${d.address}`);
        addChatMsg(`⚛️ Sua Carteira Nativa Pós-Quântica foi criada! Endereço: ${d.address}. Guarde suas 12 palavras em local físico seguro.`, 'ai');
        playCyberBeep(980, 0.12);
    } else {
        box.innerText = `❌ ${d.msg}`;
        playCyberBeep(280, 0.2);
    }
}

async function unlockNativeVault() {
    const password = document.getElementById('vault-pwd').value;
    const res = await fetch('/api/vault/unlock', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ password })
    });
    const d = await res.json();
    const box = document.getElementById('vault-display');
    if (d.ok) {
        box.innerText = `🔓 COFRE DESBLOQUEADO | Endereço: ${d.address} | ID: ${d.quantum_id || 'Q512'}\n🔑 SEED PHRASE (12 PALAVRAS): [ ${d.seed} ]`;
        appendLog(`[QUANTUM-VAULT] Cofre desbloqueado com sucesso: ${d.address}`);
        playCyberBeep(880, 0.08);
    } else {
        box.innerText = d.msg;
        appendLog(d.msg);
        playCyberBeep(280, 0.2);
    }
}

async function recoverNativeVault(saveToDisk = false) {
    const seed = document.getElementById('vault-seed-input').value;
    const password = document.getElementById('vault-pwd').value;
    const res = await fetch('/api/vault/recover', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({ seed, password, save: saveToDisk })
    });
    const d = await res.json();
    const box = document.getElementById('vault-display');
    if (d.ok) {
        const modo = d.saved ? 'SALVA NO COFRE LOCAL' : 'ABERTA EM MEMÓRIA RAM';
        box.innerText = `✅ ${d.msg} (${modo})\n💳 Endereço: ${d.address} | ID Quântico: ${d.quantum_id}\n🔑 Seed Verificada: [ ${d.seed} ]`;
        document.getElementById('vault-seed-input').value = '';
        appendLog(`[QUANTUM-VAULT] Carteira acessada via 12 palavras (${modo}): ${d.address}`);
        addChatMsg(`🔑 Carteira ${d.address} verificada com sucesso pelas 12 palavras!`, 'ai');
        playCyberBeep(960, 0.1);
    } else {
        box.innerText = `❌ ${d.msg}`;
        appendLog(`[QUANTUM-VAULT] Erro ao validar Seed Phrase: ${d.msg}`);
        playCyberBeep(280, 0.2);
    }
}

function lockNativeVault() {
    document.getElementById('vault-pwd').value = '';
    document.getElementById('vault-seed-input').value = '';
    refreshVaultStatus();
    appendLog('[QUANTUM-VAULT] Sessão da carteira bloqueada e limpa da tela.');
    playCyberBeep(620, 0.07);
}


// Modo Foco do Monitor Cardíaco (Duplo Clique)
function toggleEcgFocus() {
    const hero = document.querySelector('.hero-monitor');
    if (!hero) return;
    hero.classList.toggle('ecg-focused');
    setTimeout(resizeCanvas, 150);
    playCyberBeep(880, 0.07);
    appendLog(hero.classList.contains('ecg-focused') ? '[BIOMETRIA] Modo Foco ECG ativado (Duplo clique para sair).' : '[BIOMETRIA] Visualização padrão restaurada.');
}

// Atalhos de Teclado Profissionais (Ctrl+K = Copiloto IA | F5 = Varredura 360°)
document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        const chatInp = document.getElementById('chat-input');
        if (chatInp) { chatInp.focus(); playCyberBeep(820, 0.05); }
    } else if (e.key === 'F5') {
        e.preventDefault();
        runQuickScan();
    }
});

// Incremento suave de pontos Proof-of-Defense ($QXDR) enquanto o guardião está ativo
let nxgScore = 150;
setInterval(() => {
    nxgScore += 1;
    const el = document.getElementById('nxg-points');
    if (el) el.innerText = nxgScore;
}, 15000);


function updateFromSettings() {
    const name = document.getElementById('set-name').value.trim() || 'Zael85';
    const role = document.getElementById('set-role').value.trim() || 'Fundador & Admin';
    document.getElementById('profile-name').innerText = name;
    const rEl = document.getElementById('profile-role');
    if (rEl) rEl.innerText = role;
    saveProfile({ name, role });
    appendLog(`[PERFIL] Identidade atualizada: ${name} (${role}).`);
}

async function syncMotorsLive() {
    try {
        const res = await fetch('/api/modules');
        const d = await res.json();
        const fCount = document.getElementById('fim-count');
        const cCount = document.getElementById('conn-count');
        if (fCount) fCount.innerText = d.fim.files.length;
        if (cCount) cCount.innerText = d.net.connections.length;
    } catch (e) {}
}
setInterval(syncMotorsLive, 4000);
syncMotorsLive();
// === CONTROLE DO SENTINELA IA FLUTUANTE & MOLDURA DO HOST ===
function toggleCopilot(forceOpen = null) {
    const drawer = document.getElementById('copilot-drawer');
    const launcher = document.getElementById('ai-launcher');
    if (!drawer || !launcher) return;
    const willOpen = forceOpen !== null ? forceOpen : !drawer.classList.contains('open');
    drawer.classList.toggle('open', willOpen);
    launcher.classList.toggle('hidden', willOpen);
    playCyberBeep(willOpen ? 860 : 620, 0.06);
    if (willOpen) {
        const inp = document.getElementById('chat-input');
        if (inp) setTimeout(() => inp.focus(), 120);
    }
}

function quickAsk(question) {
    toggleCopilot(true);
    const inp = document.getElementById('chat-input');
    if (inp) {
        inp.value = question;
        sendChat();
    }
}

function setUiScale(scale) {
    document.body.style.zoom = scale;
    setTimeout(resizeCanvas, 150);
    appendLog(`[INTERFACE] Escala de visualização ajustada para ${Math.round(scale * 100)}%.`);
}

setInterval(() => {
    const clk = document.getElementById('host-clock');
    if (clk) clk.innerText = new Date().toLocaleTimeString('pt-BR');
}, 1000);

const _origUpdateTelemetry = updateTelemetry;
updateTelemetry = async function() {
    await _origUpdateTelemetry();
    try {
        const res = await fetch('/api/telemetry');
        const d = await res.json();
        if (d.hostname && document.getElementById('host-name')) document.getElementById('host-name').innerText = d.hostname;
        if (d.os_full && document.getElementById('host-os')) document.getElementById('host-os').innerText = d.os_full;
        if (d.uptime && document.getElementById('host-uptime')) document.getElementById('host-uptime').innerText = d.uptime;
    } catch (e) {}
};



// === STEALTH COCKPIT v4.5: BRASÕES, SIDEBAR RETRÁTIL, GLOBO DE ORIGEM & ALERTAS ===
const SVG_NS = 'http://' + 'www.w3.org/2000/svg';
const CYBER_AVATARS = [
    "data:image/svg+xml;utf8," + encodeURIComponent(`<svg xmlns="${SVG_NS}" viewBox="0 0 120 120"><rect width="120" height="120" rx="60" fill="#050b14"/><path d="M60 16 L94 30 V62 C94 84 60 104 60 104 C60 104 26 84 26 62 V30 Z" fill="none" stroke="#00ff9d" stroke-width="3"/><path d="M32 54 L52 44 L60 28 L68 44 L88 54 L72 62 L78 78 L60 68 L42 78 L48 62 Z" fill="none" stroke="#00f3ff" stroke-width="3" stroke-linejoin="round"/><circle cx="60" cy="52" r="4" fill="#00ff9d"/></svg>`),
    "data:image/svg+xml;utf8," + encodeURIComponent(`<svg xmlns="${SVG_NS}" viewBox="0 0 120 120"><rect width="120" height="120" rx="60" fill="#071120"/><path d="M22 48 L52 34 L60 22 L68 34 L98 48 L78 58 L88 76 L60 66 L32 76 L42 58 Z" fill="none" stroke="#00f3ff" stroke-width="3.5" stroke-linejoin="round"/><circle cx="48" cy="44" r="3" fill="#00ff88"/><circle cx="72" cy="44" r="3" fill="#00ff88"/></svg>`),
    "data:image/svg+xml;utf8," + encodeURIComponent(`<svg xmlns="${SVG_NS}" viewBox="0 0 120 120"><rect width="120" height="120" rx="60" fill="#071120"/><path d="M32 28 L44 52 L60 44 L76 52 L88 28 L92 68 L60 96 L28 68 Z" fill="none" stroke="#00f3ff" stroke-width="3.5" stroke-linejoin="round"/><polygon points="44,62 53,66 46,70" fill="#00ff88"/><polygon points="76,62 67,66 74,70" fill="#00ff88"/></svg>`),
    "data:image/svg+xml;utf8," + encodeURIComponent(`<svg xmlns="${SVG_NS}" viewBox="0 0 120 120"><rect width="120" height="120" rx="60" fill="#071120"/><polygon points="60,20 95,40 95,80 60,100 25,80 25,40" fill="none" stroke="#00f3ff" stroke-width="3.5"/><circle cx="60" cy="60" r="18" fill="none" stroke="#00ff88" stroke-width="3"/></svg>`)
];

let avatarIdx = 0;
(function() {
    const img = document.getElementById('avatar-img');
    if (img) img.src = CYBER_AVATARS[0];
})();

function cycleCyberAvatar() {
    avatarIdx = (avatarIdx + 1) % CYBER_AVATARS.length;
    const img = document.getElementById('avatar-img');
    if (img) {
        img.src = CYBER_AVATARS[avatarIdx];
        saveProfile({ avatar: CYBER_AVATARS[avatarIdx] });
        const names = ['Fênix Stealth', 'Águia Cibernética', 'Lobo Sentinela', 'Núcleo Sentinel'];
        appendLog(`[IDENTIDADE] Brasão alterado para: ${names[avatarIdx]}.`);
    }
}
function toggleSidebar() {
    const layout = document.querySelector('.app-layout');
    const btn = document.querySelector('.sidebar-collapse-btn');
    if (!layout) return;
    const collapsed = layout.classList.toggle('sidebar-collapsed');
    if (btn) btn.innerText = collapsed ? '▶' : '◀';
    setTimeout(resizeCanvas, 260);
    playCyberBeep(collapsed ? 600 : 820, 0.05);
}
document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'b') { e.preventDefault(); toggleSidebar(); }
});

const _origTriggerSim = triggerSimulation;
triggerSimulation = async function() {
    await _origTriggerSim();
    const globe = document.getElementById('threat-globe');
    const tNum = document.getElementById('threat-num');
    const tOrig = document.getElementById('threat-origin');
    if (globe && tNum && tOrig) {
        globe.classList.add('alert-active');
        tNum.innerText = '1'; tNum.style.color = '#ff3b5c';
        tOrig.innerText = '🚨 IP 185.220.101.45 (RU/TOR)';
        setTimeout(() => {
            globe.classList.remove('alert-active');
            tNum.innerText = '0'; tNum.style.color = '';
            tOrig.innerText = '🛡️ BLOQUEADO • PERÍMETRO OK';
        }, 9000);
    }
};

async function loadAlertChannels() {
    try {
        const res = await fetch('/api/alerts/config');
        const c = await res.json();
        if (document.getElementById('cfg-discord')) document.getElementById('cfg-discord').value = c.discord_webhook || '';
        if (document.getElementById('cfg-wpp-phone')) document.getElementById('cfg-wpp-phone').value = c.whatsapp_phone || '';
        if (document.getElementById('cfg-wpp-key')) document.getElementById('cfg-wpp-key').value = c.whatsapp_apikey || '';
        if (document.getElementById('cfg-email-to')) document.getElementById('cfg-email-to').value = c.email_to || '';
        if (document.getElementById('cfg-smtp-user')) document.getElementById('cfg-smtp-user').value = c.smtp_user || '';
        if (document.getElementById('cfg-smtp-pass')) document.getElementById('cfg-smtp-pass').value = c.smtp_pass || '';
    } catch (e) {}
}
loadAlertChannels();

async function saveAlertChannels() {
    const payload = {
        discord_webhook: document.getElementById('cfg-discord').value.trim(),
        whatsapp_phone: document.getElementById('cfg-wpp-phone').value.trim(),
        whatsapp_apikey: document.getElementById('cfg-wpp-key').value.trim(),
        email_to: document.getElementById('cfg-email-to').value.trim(),
        smtp_user: document.getElementById('cfg-smtp-user').value.trim(),
        smtp_pass: document.getElementById('cfg-smtp-pass').value.trim()
    };
    const res = await fetch('/api/alerts/config', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload) });
    const d = await res.json();
    if (d.ok) {
        document.getElementById('alert-test-msg').innerText = '✅ Canais salvos! Clique em "Disparar Teste Agora" para validar.';
        appendLog('[ALERTAS] Canais externos (Discord/WhatsApp/E-mail) salvos.');
    }
}

async function testAlertChannels() {
    document.getElementById('alert-test-msg').innerText = '⏳ Disparando alerta tático para os canais configurados...';
    const res = await fetch('/api/alerts/test', { method: 'POST' });
    const d = await res.json();
    document.getElementById('alert-test-msg').innerText = d.msg;
    appendLog(`[ALERTAS] ${d.msg}`);
}


async function runOnChainScan() {
    const address = document.getElementById('oc-addr').value.trim();
    const chain_id = document.getElementById('oc-chain').value;
    const box = document.getElementById('onchain-result');
    box.innerText = '⏳ Auditando endereço/contrato na blockchain...';
    const res = await fetch('/api/onchain/scan', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ address, chain_id }) });
    const d = await res.json();
    box.innerText = d.ok ? `🔎 ${d.entity} | RISCO: ${d.risk_score}/100 (${d.level})\n${d.flags.join(' • ')}` : `❌ ${d.msg}`;
    if (d.ok) appendLog(`[ON-CHAIN] ${address.slice(0,10)}... -> ${d.level} (${d.risk_score}/100)`);
}
async function scanLanDevices() {
    const box = document.getElementById('lan-list');
    box.innerText = '⏳ Mapeando dispositivos na rede local...';
    const res = await fetch('/api/lan/devices');
    const d = await res.json();
    box.innerHTML = d.devices.length ? d.devices.map(x => `<div>🖥️ <strong>${x.ip}</strong> • MAC: <code>${x.mac}</code> (${x.type})</div>`).join('') : 'Nenhum dispositivo extra encontrado na tabela ARP.';
}
async function runOsintCheck() {
    const target = document.getElementById('osint-input').value.trim();
    const res = await fetch('/api/osint/check', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ target }) });
    const d = await res.json();
    document.getElementById('osint-result').innerText = d.ok ? d.summary : d.msg;
}
async function triggerEicarTest() {
    appendLog('🧪 Injetando amostra padrão EICAR na zona monitorada...');
    const res = await fetch('/api/fim/test_eicar', { method: 'POST' });
    const d = await res.json();
    if (d.ok) {
        appendLog('🚨 [FIM-AV] Malware EICAR detectado e movido para Quarentena! Alerta disparado.');
        addChatMsg('🚨 **DETECÇÃO REAL (EICAR):** Encontrei um arquivo com assinatura maliciosa na pasta vigiada, isolei ele na Quarentena e disparei o alerta para seus canais configurados!', 'ai');
        toggleCopilot(true);
        playCyberBeep(260, 0.25);
        loadModules();
    }
}


// === QUANTUM XDR v5.0: TRANSPARENCIA, SIDEBAR PIN, CONTA PERSISTENTE & GRID 12 PALAVRAS ===
let lastUnlockedSeed = '';
function setGlassAlpha(alpha, persist = false) {
    const clamped = Math.max(0.45, Math.min(0.96, Number(alpha)));
    document.documentElement.style.setProperty('--glass-alpha', clamped.toFixed(2));
    document.body.classList.toggle('glass-translucent', clamped < 0.85);
    const slider = document.getElementById('top-alpha-slider');
    if (slider) slider.value = Math.round(clamped * 100);
    if (persist) { saveProfile({ transparency: clamped }); appendLog(`[VISUAL] Transparência ajustada para ${Math.round(clamped * 100)}% e salva.`); }
}
(function initSavedAlpha() { const s = document.getElementById('top-alpha-slider'); if (s) setGlassAlpha(Number(s.value) / 100, false); })();
function togglePinSidebar() {
    const layout = document.querySelector('.app-layout');
    const btn = document.getElementById('pin-sidebar-btn');
    if (!layout) return;
    const pinned = layout.classList.toggle('sidebar-pinned');
    if (btn) btn.innerText = pinned ? '📍' : '📌';
    setTimeout(resizeCanvas, 300);
}
async function saveFullAccountSettings() {
    const name = document.getElementById('set-name').value.trim() || 'Zael85';
    const role = document.getElementById('set-role').value.trim() || 'Fundador & Admin';
    const pin = document.getElementById('set-pin').value.trim();
    const payload = { name, role };
    if (pin) payload.pin = pin;
    const res = await fetch('/api/profile', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload) });
    const d = await res.json();
    if (d.ok) {
        document.getElementById('profile-name').innerText = name;
        const rEl = document.getElementById('profile-role'); if (rEl) rEl.innerText = role;
        document.getElementById('set-pin').value = '';
        const msg = document.getElementById('account-save-msg');
        if (msg) msg.innerText = pin ? '✅ Conta e nova Senha/PIN salvos permanentemente!' : '✅ Perfil salvo permanentemente!';
        appendLog(`[CONTA] Configurações de ${name} salvas no cofre persistente.`);
    }
}
function switchVaultSubtab(tab) {
    const isCreate = tab === 'create';
    document.getElementById('vpanel-create').style.display = isCreate ? 'flex' : 'none';
    document.getElementById('vpanel-recover').style.display = isCreate ? 'none' : 'block';
    document.getElementById('vtab-btn-create').classList.toggle('active', isCreate);
    document.getElementById('vtab-btn-recover').classList.toggle('active', !isCreate);
}
function renderSeedGrid(seedPhrase) {
    const wrap = document.getElementById('vault-seed-grid-wrap');
    const grid = document.getElementById('vault-seed-grid');
    if (!wrap || !grid) return;
    if (!seedPhrase) { wrap.style.display = 'none'; lastUnlockedSeed = ''; return; }
    lastUnlockedSeed = seedPhrase;
    const words = seedPhrase.trim().split(/\s+/);
    grid.innerHTML = words.map((w, i) => `<div class='seed-word-card'><span>${String(i+1).padStart(2,'0')}</span><strong>${w}</strong></div>`).join('');
    wrap.style.display = 'block';
}
function copySeedPhrase() { if (!lastUnlockedSeed) return; navigator.clipboard.writeText(lastUnlockedSeed); appendLog('[QUANTUM-VAULT] 12 palavras copiadas.'); }
createNativeVault = async function() {
    const password = document.getElementById('vault-pwd').value;
    const res = await fetch('/api/vault/create', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({ password }) });
    const d = await res.json(); const box = document.getElementById('vault-display');
    if (d.ok) { box.innerText = `✅ CARTEIRA QUANTUM XDR CRIADA! Endereço: ${d.address} | ID: ${d.quantum_id}`; renderSeedGrid(d.seed_phrase); appendLog(`[QUANTUM-VAULT] Carteira criada: ${d.address}`); }
    else { box.innerText = `❌ ${d.msg}`; renderSeedGrid(''); }
};
unlockNativeVault = async function() {
    const password = document.getElementById('vault-pwd').value;
    const res = await fetch('/api/vault/unlock', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({ password }) });
    const d = await res.json(); const box = document.getElementById('vault-display');
    if (d.ok) { box.innerText = `🔓 COFRE DESBLOQUEADO | Endereço: ${d.address} | ID: ${d.quantum_id || 'Q512'}`; renderSeedGrid(d.seed); }
    else { box.innerText = d.msg; renderSeedGrid(''); }
};
recoverNativeVault = async function(saveToDisk = false) {
    const seed = document.getElementById('vault-seed-input').value;
    const password = document.getElementById('vault-recover-pwd').value || document.getElementById('vault-pwd').value;
    const res = await fetch('/api/vault/recover', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({ seed, password, save: saveToDisk }) });
    const d = await res.json(); const box = document.getElementById('vault-display');
    if (d.ok) { const modo = d.saved ? 'SALVA NO COFRE LOCAL' : 'ABERTA EM RAM'; box.innerText = `✅ ${d.msg} (${modo}) | Endereço: ${d.address}`; renderSeedGrid(d.seed); document.getElementById('vault-seed-input').value = ''; }
    else { box.innerText = `❌ ${d.msg}`; renderSeedGrid(''); }
};
lockNativeVault = function() {
    document.getElementById('vault-pwd').value = ''; document.getElementById('vault-seed-input').value = '';
    if (document.getElementById('vault-recover-pwd')) document.getElementById('vault-recover-pwd').value = '';
    renderSeedGrid(''); refreshVaultStatus(); appendLog('[QUANTUM-VAULT] Sessão bloqueada e limpa.');
};
// === QUANTUM XDR v6.0: ESCUDO FAMILIA, ANTI-CLIPBOARD & TRANSPARENCIA NAS CONFIGURACOES ===
const _origSetAlpha = setGlassAlpha;
setGlassAlpha = function(alpha, persist = false) {
    _origSetAlpha(alpha, persist);
    const lbl = document.getElementById('alpha-pct-label');
    if (lbl) lbl.innerText = Math.round(Number(alpha) * 100) + '%';
};
async function scanFamilyShield() {
    const box = document.getElementById('family-scan-box');
    if (box) box.innerText = '⏳ Auditando processos ocultos, keyloggers e filtros DNS familiares...';
    const res = await fetch('/api/family/status');
    const d = await res.json();
    const pEl = document.getElementById('fam-proc-count');
    if (pEl) pEl.innerText = `${d.procs.scanned} processos ativos auditados`;
    if (box) {
        box.innerText = d.procs.clean
            ? `✅ REDE FAMILIAR SEGURA | ${d.procs.scanned} processos verificados (0 keyloggers/stealers) | ${d.state.blocked_count} domínios nocivos bloqueados.`
            : `🚨 ALERTA: ${d.procs.alerts.length} processo(s) suspeito(s) detectado(s)!`;
    }
    appendLog('[FAMÍLIA-SHIELD] Auditoria de proteção infantil e processos concluída.');
}
async function testClipboardNow() {
    try {
        const text = await navigator.clipboard.readText();
        const res = await fetch('/api/family/clipboard', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ text }) });
        const d = await res.json();
        const box = document.getElementById('family-scan-box');
        if (box) box.innerText = d.msg;
        appendLog(`[ANTI-CLIPPER] ${d.msg}`);
    } catch (e) {
        const box = document.getElementById('family-scan-box');
        if (box) box.innerText = '🛡️ Guarda Anti-Clipboard ativa em segundo plano.';
    }
}
// === PORTFÓLIO MULTICHAIN QUANTUM XDR ===
let activeWalletAddr = '';
function copyWalletAddress() {
    if (!activeWalletAddr) return;
    navigator.clipboard.writeText(activeWalletAddr);
    appendLog(`[QUANTUM-VAULT] Endereço ${activeWalletAddr} copiado.`);
}
function renderWalletPortfolio(address) {
    const wrap = document.getElementById('wallet-portfolio-wrap');
    const grid = document.getElementById('wallet-assets-grid');
    if (!wrap || !grid) return;
    if (!address) { wrap.style.display = 'none'; activeWalletAddr = ''; return; }
    activeWalletAddr = address;
    const pts = document.getElementById('nxg-points') ? document.getElementById('nxg-points').innerText : '165';
    const assets = [
        { sym: 'BRL', name: 'Real Brasileiro (PIX)', bal: 'R$ 0,00', net: 'Fiat Bridge' },
        { sym: '$QXDR', name: 'Quantum Defense Token', bal: `${pts}.00 QXDR`, net: 'Nativo / PoD' },
        { sym: 'USDT', name: 'Tether USD', bal: '0.00 USDT', net: 'ERC-20 / BEP-20' },
        { sym: 'BTC', name: 'Bitcoin', bal: '0.00000 BTC', net: 'Bitcoin Network' },
        { sym: 'ETH', name: 'Ethereum', bal: '0.0000 ETH', net: 'Ethereum Mainnet' },
        { sym: 'SOL', name: 'Solana', bal: '0.000 SOL', net: 'Solana Mainnet' }
    ];
    grid.innerHTML = assets.map(a => `<div class='asset-card'><div><strong>${a.sym}</strong><small>${a.name}</small></div><div class='asset-val'>${a.bal}<small>${a.net}</small></div></div>`).join('');
    wrap.style.display = 'block';
}
const _prevUnlock = unlockNativeVault;
unlockNativeVault = async function() {
    await _prevUnlock();
    const txt = document.getElementById('vault-display').innerText;
    const m = txt.match(/0xQXDR[A-Z0-9]+/);
    renderWalletPortfolio(m ? m[0] : '');
};
const _prevRecover = recoverNativeVault;
recoverNativeVault = async function(saveToDisk = false) {
    await _prevRecover(saveToDisk);
    const txt = document.getElementById('vault-display').innerText;
    const m = txt.match(/0xQXDR[A-Z0-9]+/);
    renderWalletPortfolio(m ? m[0] : '');
};
const _prevCreate = createNativeVault;
createNativeVault = async function() {
    await _prevCreate();
    const txt = document.getElementById('vault-display').innerText;
    const m = txt.match(/0xQXDR[A-Z0-9]+/);
    renderWalletPortfolio(m ? m[0] : '');
};
const _prevLock = lockNativeVault;
lockNativeVault = function() {
    _prevLock();
    renderWalletPortfolio('');
};
// === PRIVACIDADE DA SEED PHRASE (OCULTA POR PADRAO) ===
let seedVisible = false;
const _origSwitchVault = switchVaultSubtab;
switchVaultSubtab = function(tab) {
    document.getElementById('vpanel-create').style.display = (tab === 'create') ? 'flex' : 'none';
    document.getElementById('vpanel-recover').style.display = (tab === 'recover') ? 'block' : 'none';
    const wc = document.getElementById('vpanel-wconfig');
    if (wc) wc.style.display = (tab === 'wconfig') ? 'block' : 'none';
    document.getElementById('vtab-btn-create').classList.toggle('active', tab === 'create');
    document.getElementById('vtab-btn-recover').classList.toggle('active', tab === 'recover');
    const btnWc = document.getElementById('vtab-btn-wconfig');
    if (btnWc) btnWc.classList.toggle('active', tab === 'wconfig');
    if (tab !== 'wconfig') {
        seedVisible = false;
        const wrap = document.getElementById('vault-seed-grid-wrap');
        if (wrap) wrap.style.display = 'none';
        const b = document.getElementById('btn-toggle-seed');
        if (b) b.innerText = '👁️ Revelar 12 Palavras';
    }
};
renderSeedGrid = function(seedPhrase) {
    const wrap = document.getElementById('vault-seed-grid-wrap');
    const grid = document.getElementById('vault-seed-grid');
    if (!wrap || !grid) return;
    if (!seedPhrase) { wrap.style.display = 'none'; lastUnlockedSeed = ''; seedVisible = false; return; }
    lastUnlockedSeed = seedPhrase;
    const words = seedPhrase.trim().split(/\s+/);
    grid.innerHTML = words.map((w, i) => `<div class='seed-word-card'><span>${String(i+1).padStart(2,'0')}</span><strong>${w}</strong></div>`).join('');
    wrap.style.display = seedVisible ? 'block' : 'none';
};
function toggleSeedVisibility() {
    if (!lastUnlockedSeed) {
        appendLog('[QUANTUM-VAULT] Abra ou desbloqueie sua carteira primeiro para visualizar a Seed.');
        return;
    }
    seedVisible = !seedVisible;
    const wrap = document.getElementById('vault-seed-grid-wrap');
    const btn = document.getElementById('btn-toggle-seed');
    if (wrap) wrap.style.display = seedVisible ? 'block' : 'none';
    if (btn) btn.innerText = seedVisible ? '🙈 Ocultar 12 Palavras' : '👁️ Revelar 12 Palavras';
}
// === MASTER WALLET EXCHANGE ACTIONS ===
function drawDeterministicQR(addr) {
    const c = document.getElementById('receive-qr-canvas'); if (!c || !addr) return;
    const ctx = c.getContext('2d'); ctx.fillStyle = '#fff'; ctx.fillRect(0,0,96,96); ctx.fillStyle = '#060b14';
    for (let y=0; y<14; y++) for (let x=0; x<14; x++) {
        const f = (x<3&&y<3)||(x>10&&y<3)||(x<3&&y>10);
        if (f || (addr.charCodeAt((x*7+y*13)%addr.length)+x+y)%2===0) ctx.fillRect(6+x*6, 6+y*6, 5, 5);
    }
}
function toggleWalletAction(mode) {
    ['send','receive','history'].forEach(m => { const el = document.getElementById('wallet-action-'+m); if (el) el.style.display = (m===mode)?'block':'none'; });
    if (mode==='receive' && activeWalletAddr) { document.getElementById('receive-addr-box').innerText = activeWalletAddr; drawDeterministicQR(activeWalletAddr); }
    if (mode==='history') loadWalletTxHistory();
}
async function loadWalletTxHistory() {
    const res = await fetch('/api/vault/tx'); const d = await res.json(); const box = document.getElementById('tx-history-list');
    if (!box) return;
    box.innerHTML = (d.txs && d.txs.length) ? d.txs.map(t => `<div style='margin-bottom:4px;'>📤 <strong>-${t.amount} ${t.asset}</strong> → <code>${t.to.slice(0,14)}...</code> • <span class='green-txt'>${t.status}</span> <small>(${t.time})</small></div>`).join('') : 'Nenhuma transferência registrada.';
}
async function submitWalletSend() {
    const asset = document.getElementById('tx-asset').value, to = document.getElementById('tx-to').value.trim(), amount = parseFloat(document.getElementById('tx-amount').value || '0');
    const res = await fetch('/api/vault/tx', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({asset, to, amount}) });
    const d = await res.json(); const fb = document.getElementById('tx-send-feedback');
    if (d.ok) { fb.innerText = `✅ Enviado! Hash: ${d.tx.hash.slice(0,22)}...`; document.getElementById('tx-to').value=''; document.getElementById('tx-amount').value=''; appendLog(`[QUANTUM-VAULT] Envio de ${amount} ${asset} assinado.`); }
    else { fb.innerText = `❌ ${d.msg}`; }
}
// === FAMILY ACCOUNTS & METERS HUB ===
function renderFamilyAccounts(accounts) {
    const tbody = document.getElementById('fam-accounts-tbody');
    const cntEl = document.getElementById('m-fam-accs');
    const list = (accounts && accounts.length) ? accounts : [
        {platform: 'Steam / Valve', handle: 'Sessão Local (Tokens)', status: 'ESCUDADA', added: 'Nativo'},
        {platform: 'EA / Origin', handle: 'Sessão Local (Tokens)', status: 'ESCUDADA', added: 'Nativo'}
    ];
    if (cntEl) cntEl.innerText = list.length;
    if (tbody) tbody.innerHTML = list.map((a, i) => `<tr><td><strong>${a.platform}</strong></td><td><code>${a.handle}</code></td><td class='green-txt'>✔ ${a.status}</td><td>${a.added || 'Ativo'}</td><td><button class='btn-outline' style='padding:2px 8px;font-size:10px;' onclick='removeFamilyAccount(${i})'>✕</button></td></tr>`).join('');
}
scanFamilyShield = async function() {
    const res = await fetch('/api/family/status');
    const d = await res.json();
    if (document.getElementById('m-fam-procs')) document.getElementById('m-fam-procs').innerText = d.procs.scanned;
    if (document.getElementById('m-fam-dns')) document.getElementById('m-fam-dns').innerText = d.state.blocked_count;
    renderFamilyAccounts(d.state.accounts);
    const box = document.getElementById('family-scan-box');
    if (box) box.innerText = d.procs.clean ? `✅ ESCUDO ATIVO | ${d.procs.scanned} processos auditados em tempo real (0 keyloggers/stealers) | ${d.state.blocked_count} domínios nocivos bloqueados.` : `🚨 ALERTA: Processo suspeito detectado!`;
};
async function addFamilyAccount() {
    const platform = document.getElementById('fam-acc-platform').value;
    const handle = document.getElementById('fam-acc-handle').value.trim();
    const res = await fetch('/api/family/accounts', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({platform, handle}) });
    const d = await res.json();
    if (d.ok) { document.getElementById('fam-acc-handle').value = ''; renderFamilyAccounts(d.accounts); appendLog(`[FAMÍLIA-SHIELD] Conta ${platform} (${handle}) blindada.`); }
}
async function removeFamilyAccount(index) {
    const res = await fetch('/api/family/accounts/delete', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({index}) });
    const d = await res.json();
    if (d.ok) renderFamilyAccounts(d.accounts);
}
setTimeout(scanFamilyShield, 1200);
// === V7 EXECUTIVE BRIGHTNESS & GLASS ===
setGlassAlpha = function(alpha, persist = false) {
    const clamped = Math.max(0.35, Math.min(0.98, Number(alpha)));
    document.documentElement.style.setProperty('--glass-alpha', clamped.toFixed(2));
    const lbl = document.getElementById('alpha-pct-label');
    if (lbl) lbl.innerText = Math.round(clamped * 100) + '%';
    if (persist) { saveProfile({ transparency: clamped }); appendLog(`[VISUAL] Opacidade de vidro salva em ${Math.round(clamped * 100)}%.`); }
};
function setUiBrightness(val, persist = false) {
    const clamped = Math.max(0.75, Math.min(1.25, Number(val)));
    document.documentElement.style.setProperty('--ui-brightness', clamped.toFixed(2));
    const lbl = document.getElementById('bright-pct-label');
    if (lbl) lbl.innerText = Math.round(clamped * 100) + '%';
    if (persist) { saveProfile({ brightness: clamped }); appendLog(`[VISUAL] Brilho do painel salvo em ${Math.round(clamped * 100)}%.`); }
}
(function bootVisualPrefs() {
    const a = document.getElementById('top-alpha-slider'); if (a) setGlassAlpha(Number(a.value) / 100, false);
    const b = document.getElementById('ui-brightness-slider'); if (b) setUiBrightness(Number(b.value) / 100, false);
})();
// === STARKEY WALLET UI ENGINE & TOP SHORTCUT ===
function openWalletShortcut() {
    const btn = document.querySelector("button[onclick*=\"tab-web3\"]");
    switchTab('tab-web3', btn);
}
renderWalletPortfolio = function(address) {
    const wrap = document.getElementById('wallet-portfolio-wrap');
    const grid = document.getElementById('wallet-assets-grid');
    const topLbl = document.getElementById('top-wallet-label');
    if (!wrap || !grid) return;
    if (!address) {
        wrap.style.display = 'none'; activeWalletAddr = '';
        if (topLbl) topLbl.innerText = 'Wallet';
        return;
    }
    activeWalletAddr = address;
    if (topLbl) topLbl.innerText = address.slice(0, 7) + '...' + address.slice(-4);
    const pts = document.getElementById('nxg-points') ? Number(document.getElementById('nxg-points').innerText) : 175;
    const qxdrBal = Math.max(0, pts - (typeof spentQxdr !== 'undefined' ? spentQxdr : 0));
    const assets = [
        { sym: '$QXDR', name: 'Quantum Defense Token', bal: `${qxdrBal.toFixed(2)} QXDR`, usd: `$ ${(qxdrBal * 0.45).toFixed(2)}`, chg: '+6.4%', color: '#00ff9d' },
        { sym: 'BRL', name: 'Real Brasileiro (PIX)', bal: 'R$ 0,00', usd: 'R$ 0,00', chg: '0.0%', color: '#38bdf8' },
        { sym: 'USDT', name: 'Tether USD', bal: '0.00 USDT', usd: '$ 0.00', chg: '+0.01%', color: '#26a17b' },
        { sym: 'BTC', name: 'Bitcoin', bal: '0.00000 BTC', usd: '$ 0.00', chg: '+2.1%', color: '#f7931a' },
        { sym: 'ETH', name: 'Ethereum', bal: '0.0000 ETH', usd: '$ 0.00', chg: '+3.2%', color: '#627eea' },
        { sym: 'SOL', name: 'Solana', bal: '0.000 SOL', usd: '$ 0.00', chg: '+5.8%', color: '#14f195' }
    ];
    grid.className = 'starkey-list';
    grid.innerHTML = `<div class='starkey-hero'>` +
        `<div style='display:flex;justify-content:space-between;align-items:center;'>` +
        `<div><small style='color:var(--muted);font-size:10px;'>SALDO ESTIMADO MULTICHAIN</small><div style='font-size:24px;font-weight:800;color:var(--text);'>$ ${(qxdrBal * 0.45).toFixed(2)} <span style='font-size:11px;color:var(--green);'>USD</span></div></div>` +
        `<span class='tag'>${address.slice(0,8)}...${address.slice(-4)}</span></div>` +
        `<div class='starkey-actions'>` +
        `<button class='sk-act-btn' onclick="toggleWalletAction('send')"><span class='sk-act-ico'>📤</span>Enviar</button>` +
        `<button class='sk-act-btn' onclick="toggleWalletAction('receive')"><span class='sk-act-ico'>📥</span>Receber</button>` +
        `<button class='sk-act-btn' onclick="toggleWalletAction('history')"><span class='sk-act-ico'>📜</span>Extrato</button>` +
        `<button class='sk-act-btn' onclick="copyWalletAddress()"><span class='sk-act-ico'>📋</span>Copiar</button>` +
        `</div></div>` +
        assets.map(a => `<div class='sk-row'><div style='display:flex;align-items:center;gap:10px;'><div class='sk-coin-badge' style='background:${a.color}'>${a.sym.replace('$','').slice(0,3)}</div><div><strong>${a.sym}</strong><small style='display:block;color:var(--muted);font-size:10.5px;'>${a.name}</small></div></div><div style='text-align:right;'><strong style='font-family:Consolas,monospace;font-size:13px;'>${a.bal}</strong><small style='display:block;color:var(--green);font-size:10.5px;'>${a.usd} • ${a.chg}</small></div></div>`).join('');
    wrap.style.display = 'block';
};
// === AVATAR AUTO-RESIZE & PERSISTENCE FIX ===
uploadAvatar = function(ev) {
    const file = ev.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = function(e) {
        const img = new Image();
        img.onload = async function() {
            const c = document.createElement('canvas');
            c.width = 256; c.height = 256;
            const ctx = c.getContext('2d');
            const minSide = Math.min(img.width, img.height);
            const sx = (img.width - minSide) / 2;
            const sy = (img.height - minSide) / 2;
            ctx.drawImage(img, sx, sy, minSide, minSide, 0, 0, 256, 256);
            const compressed = c.toDataURL('image/jpeg', 0.85);
            document.getElementById('avatar-img').src = compressed;
            await saveProfile({ avatar: compressed });
            const msg = document.getElementById('account-save-msg');
            if (msg) msg.innerText = '✅ Foto de perfil redimensionada e salva permanentemente!';
            appendLog('[CONTA] Nova foto de perfil salva no cofre local.');
        };
        img.src = e.target.result;
    };
    reader.readAsDataURL(file);
};
// === RELEASE CANDIDATE V9: PIN LOCK & FORENSIC EXPORT ===
async function unlockAppSession() {
    const pin = document.getElementById('unlock-pin-input').value;
    const res = await fetch('/api/profile/verify-pin', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({pin}) });
    const d = await res.json();
    if (d.ok) { const m = document.getElementById('pin-lock-screen'); if (m) m.style.display = 'none'; appendLog('[SEGURANÇA] Sessão desbloqueada com sucesso pelo operador.'); }
    else { document.getElementById('pin-lock-err').innerText = '❌ Senha ou PIN incorreto.'; }
}
async function clearForensicHistory() {
    const res = await fetch('/api/logs/clear', { method:'POST' });
    const d = await res.json();
    if (d.ok) { loadModules(); appendLog('[FORENSE] Histórico de testes limpo.'); }
}
async function exportForensicReport() {
    const res = await fetch('/api/modules');
    const data = await res.json();
    const header = `QUANTUM XDR ($QXDR) - RELATÓRIO DE AUDITORIA FORENSE\nGerado em: ${new Date().toLocaleString()}\n====================================================================\n\n`;
    const body = (data.logs || []).map(l => `[${l.time}] [${l.module}] (${l.severity}) ${l.message} -> ${l.action}`).join('\n');
    const blob = new Blob([header + body], { type: 'text/plain;charset=utf-8' });
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = `QuantumXDR_Forensic_${Date.now()}.txt`; a.click();
    appendLog('[FORENSE] Dossiê forense exportado para o computador.');
}
// === HYPNOTIC TRIPLE ECG ENGINE & SPECTRUM ===
let subWave = [], specPhase = 0;
drawECG = function() {
    if (!canvas) return;
    if (!canvas.width) resizeCanvas();
    const w = canvas.width, h = canvas.height, mid = h / 2;
    ctx.clearRect(0, 0, w, h);
    const accent = getComputedStyle(document.body).getPropertyValue('--accent').trim() || '#00f3ff';
    const green = getComputedStyle(document.body).getPropertyValue('--green').trim() || '#00ff88';
    // Grade holográfica
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.035)'; ctx.lineWidth = 1;
    for (let x = 0; x < w; x += 32) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke(); }
    for (let y = 0; y < h; y += 32) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }
    // Espectro quântico na base
    specPhase += 0.06;
    const bars = 36, bw = w / bars;
    for (let b = 0; b < bars; b++) {
        const bh = (Math.sin(specPhase + b * 0.45) + 1.2) * (6 + currentCpu * 0.14);
        ctx.fillStyle = accent + '22';
        ctx.fillRect(b * bw + 2, h - bh, bw - 4, bh);
    }
    // Cálculo do pulso cardíaco + onda harmônica de rede
    const bpmFactor = 0.9 + (currentCpu / 65);
    phase = (phase + bpmFactor) % 90;
    const amp = (h * 0.33) * (0.78 + (currentCpu / 150));
    let yVal = mid;
    if (phase >= 10 && phase < 18) yVal = mid - Math.sin(((phase - 10) / 8) * Math.PI) * (amp * 0.24);
    else if (phase >= 24 && phase < 27) yVal = mid + ((phase - 24) / 3) * (amp * 0.26);
    else if (phase >= 27 && phase < 31) yVal = mid + (amp * 0.26) - Math.sin(((phase - 27) / 4) * Math.PI) * (amp * 1.28);
    else if (phase >= 31 && phase < 35) yVal = mid + Math.sin(((phase - 31) / 4) * Math.PI) * (amp * 0.46);
    else if (phase >= 44 && phase < 56) yVal = mid - Math.sin(((phase - 44) / 12) * Math.PI) * (amp * 0.34);
    else yVal = mid + Math.sin(phase * 0.4) * 1.4;
    const yHarmonic = mid + Math.sin(specPhase * 1.8) * (amp * 0.28) + Math.cos(specPhase * 0.9) * 5;
    ecgData.push(yVal); subWave.push(yHarmonic);
    const maxPts = Math.floor(w / 1.5);
    while (ecgData.length > maxPts) { ecgData.shift(); subWave.shift(); }
    // Onda secundária (Telemetria Neural)
    ctx.beginPath(); ctx.strokeStyle = accent + '55'; ctx.lineWidth = 1.4;
    for (let i = 0; i < subWave.length; i++) { const px = i * 1.5; if (i === 0) ctx.moveTo(px, subWave[i]); else ctx.lineTo(px, subWave[i]); }
    ctx.stroke();
    // Onda principal com brilho neon
    ctx.beginPath(); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    ctx.strokeStyle = green; ctx.lineWidth = 2.4; ctx.shadowBlur = 14; ctx.shadowColor = green;
    for (let i = 0; i < ecgData.length; i++) { const px = i * 1.5; if (i === 0) ctx.moveTo(px, ecgData[i]); else ctx.lineTo(px, ecgData[i]); }
    ctx.stroke();
    if (ecgData.length > 0) {
        const lx = (ecgData.length - 1) * 1.5, ly = ecgData[ecgData.length - 1];
        ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(lx, ly, 3.4, 0, Math.PI * 2); ctx.fill();
    }
    ctx.shadowBlur = 0;
    requestAnimationFrame(drawECG);
};
// === WEB3 PRO LIVE PRICES & SVG ICONS + SHIELDED BROWSER ===
let liveMarketData = null;
const COIN_SVGS = {
    'QXDR': `<svg width='34' height='34' viewBox='0 0 36 36'><circle cx='18' cy='18' r='18' fill='#062825'/><path d='M18 6L28 12V24L18 30L8 24V12L18 6Z' stroke='#00ff9d' stroke-width='2.2' fill='none'/><circle cx='18' cy='18' r='4.5' fill='#00f3ff'/></svg>`,
    'BTC': `<svg width='34' height='34' viewBox='0 0 36 36'><circle cx='18' cy='18' r='18' fill='#f7931a'/><path d='M23.2 15.6c.3-2.1-1.3-3.2-3.5-4l.7-2.8-1.7-.4-.7 2.7c-.4-.1-.9-.2-1.4-.3l.7-2.8-1.7-.4-.7 2.8c-.4-.1-.7-.2-1.1-.3l-2.3-.6-.5 1.8s1.3.3 1.2.3c.7.2.8.6.8 1l-.8 3.2c.1 0 .2.1.3.1l-.3-.1-1.1 4.5c-.1.2-.3.5-.8.4 0 0-1.2-.3-1.2-.3l-.8 1.9 2.2.5c.4.1.8.2 1.2.3l-.7 2.9 1.7.4.7-2.8c.5.1.9.2 1.4.3l-.7 2.8 1.7.4.7-2.9c2.9.6 5.1.3 6-2.3.7-2.1 0-3.3-1.5-4.1 1.1-.2 1.9-.9 2.1-2.4zm-3.8 5.3c-.5 2.1-4.1 1-5.2.7l.9-3.7c1.1.3 4.8.8 4.3 3zm.5-5.4c-.5 1.9-3.4.9-4.4.7l.8-3.4c1 .2 4.1.7 3.6 2.7z' fill='#fff'/></svg>`,
    'ETH': `<svg width='34' height='34' viewBox='0 0 36 36'><circle cx='18' cy='18' r='18' fill='#627eea'/><polygon points='18,6 11,18 18,22 25,18' fill='#fff' fill-opacity='0.9'/><polygon points='18,24 11,20 18,30 25,20' fill='#fff' fill-opacity='0.7'/></svg>`,
    'SOL': `<svg width='34' height='34' viewBox='0 0 36 36'><circle cx='18' cy='18' r='18' fill='#101827'/><path d='M10 22.5h13.5l2.5 2.5H12.5L10 22.5zm0-5.8h16l-2.5 2.5H10l2.5-2.5zm2.5-5.7H26l-2.5 2.5H10l2.5-2.5z' fill='#14f195'/></svg>`,
    'USDT': `<svg width='34' height='34' viewBox='0 0 36 36'><circle cx='18' cy='18' r='18' fill='#26a17b'/><path d='M19.8 19.3v5.7h-3.6v-5.7c-3.8-.2-6.7-.9-6.7-1.8 0-.9 2.9-1.6 6.7-1.8v-2.4h-4.7V10.5h13v2.8h-4.7v2.4c3.8.2 6.7.9 6.7 1.8 0 .9-2.9 1.6-6.7 1.8z' fill='#fff'/></svg>`,
    'BRL': `<svg width='34' height='34' viewBox='0 0 36 36'><circle cx='18' cy='18' r='18' fill='#009c3b'/><polygon points='18,6 30,18 18,30 6,18' fill='#ffdf00'/><circle cx='18' cy='18' r='5.5' fill='#002776'/></svg>`
};
function buildSparklineSVG(pts, isUp) {
    if (!pts || pts.length < 2) return '';
    const min = Math.min(...pts), max = Math.max(...pts), span = (max - min) || 1;
    const coords = pts.map((v, i) => `${(i * 11).toFixed(1)},${(22 - ((v - min) / span) * 18).toFixed(1)}`).join(' ');
    const col = isUp ? '#00ff9d' : '#ff3b5c';
    return `<svg width='72' height='26' viewBox='0 0 68 26' style='overflow:visible'><polyline fill='none' stroke='${col}' stroke-width='2' stroke-linecap='round' points='${coords}'/></svg>`;
}
async function fetchLiveCryptoPrices() {
    try { const res = await fetch('/api/market/prices'); const d = await res.json(); if (d.ok) { liveMarketData = d.prices; if (activeWalletAddr) renderWalletPortfolio(activeWalletAddr); } } catch (e) {}
}
fetchLiveCryptoPrices(); setInterval(fetchLiveCryptoPrices, 60000);
const _prevSubtabFn = switchVaultSubtab;
switchVaultSubtab = function(tab) {
    _prevSubtabFn(tab);
    const bp = document.getElementById('vpanel-browser'); if (bp) bp.style.display = (tab === 'browser') ? 'block' : 'none';
    const bb = document.getElementById('vtab-btn-browser'); if (bb) bb.classList.toggle('active', tab === 'browser');
};
function quickWeb3Url(u) { document.getElementById('w3-browser-url').value = u; launchShieldedWeb3(); }
async function launchShieldedWeb3() {
    const url = document.getElementById('w3-browser-url').value.trim();
    const box = document.getElementById('w3-browser-status');
    const res = await fetch('/api/web3/browse-check', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({url}) });
    const d = await res.json(); if (box) box.innerText = d.msg;
    if (d.ok && d.url) { window.open(d.url, '_blank', 'noopener,noreferrer'); appendLog(`[WEB3-BROWSER] dApp aberto: ${d.url}`); }
}
renderWalletPortfolio = function(address) {
    const wrap = document.getElementById('wallet-portfolio-wrap'), grid = document.getElementById('wallet-assets-grid'), topLbl = document.getElementById('top-wallet-label');
    if (!wrap || !grid) return;
    if (!address) { wrap.style.display = 'none'; activeWalletAddr = ''; if (topLbl) topLbl.innerText = 'Wallet'; return; }
    activeWalletAddr = address; if (topLbl) topLbl.innerText = address.slice(0, 7) + '...' + address.slice(-4);
    const m = liveMarketData || { QXDR:{usd:0.45,brl:2.61,chg:6.4,spark:[0.39,0.40,0.41,0.42,0.43,0.44,0.45]}, BTC:{usd:96420,brl:559236,chg:2.15,spark:[94100,94800,94500,95200,95900,96100,96420]}, ETH:{usd:3480.5,brl:20186.9,chg:3.42,spark:[3320,3360,3350,3410,3440,3465,3480]}, SOL:{usd:218.4,brl:1266.7,chg:5.84,spark:[202,206,205,211,214,216,218]}, USDT:{usd:1.0,brl:5.8,chg:0.01,spark:[1,1,1,1,1,1,1]}, BRL:{usd:0.172,brl:1.0,chg:0.0,spark:[1,1,1,1,1,1,1]} };
    const pts = document.getElementById('nxg-points') ? Number(document.getElementById('nxg-points').innerText) : 175;
    const qxdrBal = Math.max(0, pts - (typeof spentQxdr !== 'undefined' ? spentQxdr : 0));
    const totalUsd = qxdrBal * m.QXDR.usd, totalBrl = qxdrBal * m.QXDR.brl;
    const rows = [
        { key:'QXDR', sym:'$QXDR', name:'Quantum Defense Token', price:`$ ${m.QXDR.usd.toFixed(2)}`, bal:`${qxdrBal.toFixed(2)} QXDR`, sub:`R$ ${totalBrl.toFixed(2)}`, chg:m.QXDR.chg, spark:m.QXDR.spark },
        { key:'BTC', sym:'BTC', name:'Bitcoin', price:`$ ${m.BTC.usd.toLocaleString('en-US',{maximumFractionDigits:0})}`, bal:'0.00000 BTC', sub:`R$ ${m.BTC.brl.toLocaleString('pt-BR',{maximumFractionDigits:0})}`, chg:m.BTC.chg, spark:m.BTC.spark },
        { key:'ETH', sym:'ETH', name:'Ethereum', price:`$ ${m.ETH.usd.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})}`, bal:'0.0000 ETH', sub:`R$ ${m.ETH.brl.toLocaleString('pt-BR',{maximumFractionDigits:0})}`, chg:m.ETH.chg, spark:m.ETH.spark },
        { key:'SOL', sym:'SOL', name:'Solana', price:`$ ${m.SOL.usd.toFixed(2)}`, bal:'0.000 SOL', sub:`R$ ${m.SOL.brl.toFixed(2)}`, chg:m.SOL.chg, spark:m.SOL.spark },
        { key:'USDT', sym:'USDT', name:'Tether USD', price:`$ ${m.USDT.usd.toFixed(2)}`, bal:'0.00 USDT', sub:`R$ ${m.USDT.brl.toFixed(2)}`, chg:m.USDT.chg, spark:m.USDT.spark },
        { key:'BRL', sym:'BRL', name:'Real Brasileiro (PIX)', price:`R$ 1,00`, bal:'R$ 0,00', sub:`$ ${m.BRL.usd.toFixed(3)}`, chg:0.0, spark:m.BRL.spark }
    ];
    grid.className = 'starkey-list';
    grid.innerHTML = `<div class='starkey-hero'><div style='display:flex;justify-content:space-between;align-items:center;'><div><small style='color:var(--muted);font-size:10px;'>SALDO TOTAL MULTICHAIN (TEMPO REAL)</small><div style='font-size:26px;font-weight:800;color:var(--text);'>$ ${totalUsd.toFixed(2)} <span style='font-size:12px;color:var(--green);'>USD • R$ ${totalBrl.toFixed(2)}</span></div></div><span class='tag'>${address.slice(0,8)}...${address.slice(-4)}</span></div><div class='starkey-actions'><button class='sk-act-btn' onclick="toggleWalletAction('send')"><span class='sk-act-ico'>📤</span>Enviar</button><button class='sk-act-btn' onclick="toggleWalletAction('receive')"><span class='sk-act-ico'>📥</span>Receber</button><button class='sk-act-btn' onclick="switchVaultSubtab('browser')"><span class='sk-act-ico'>🌐</span>dApps Web3</button><button class='sk-act-btn' onclick="toggleWalletAction('history')"><span class='sk-act-ico'>📜</span>Extrato</button><button class='sk-act-btn' onclick="copyWalletAddress()"><span class='sk-act-ico'>📋</span>Copiar</button></div></div>` + rows.map(r => { const up = r.chg >= 0; return `<div class='sk-row'><div style='display:flex;align-items:center;gap:10px;min-width:175px;'>${COIN_SVGS[r.key]||''}<div><strong>${r.sym}</strong> <span style='font-size:11px;color:var(--muted);'>${r.price}</span><small style='display:block;color:var(--muted);font-size:10.5px;'>${r.name}</small></div></div><div>${buildSparklineSVG(r.spark, up)}</div><div style='text-align:right;'><strong style='font-family:Consolas,monospace;font-size:13px;'>${r.bal}</strong><small style='display:block;color:${up?'var(--green)':'var(--red)'};font-size:10.5px;'>${r.sub} • ${up?'+':''}${r.chg.toFixed(2)}%</small></div></div>`; }).join('');
    wrap.style.display = 'block';
};

async function inspectThreatIp() {
    const ip = document.getElementById('intel-ip-input').value.trim();
    if (!ip) return;
    const box = document.getElementById('intel-result');
    box.innerText = `🔍 Consultando OSINT, Geolocalização e AbuseIPDB para ${ip}...`;
    const res = await fetch('/api/intel/check', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({ ip }) });
    const d = await res.json();
    box.innerText = `🌍 IP: ${d.ip} | País: ${d.country} (${d.city}) | Provedor: ${d.isp} | Veredito: ${d.verdict}`;
    appendLog(`[THREAT-INTEL] ${d.ip} -> ${d.country} | ${d.isp} | ${d.verdict}`);
    addChatMsg(`🌍 Rastreamento **${d.ip}**: Localizado em **${d.country}** (${d.isp}). Veredito: **${d.verdict}**.`, 'ai');
    playCyberBeep(d.abuse_score >= 50 ? 340 : 860, 0.09);
}

async function loadProcesses() {
    const res = await fetch('/api/processes');
    const d = await res.json();
    const tbody = document.getElementById('procs-tbody');
    if (!tbody) return;
    tbody.innerHTML = d.processes.map(p => `<tr><td>${p.pid}</td><td><strong>${p.name}</strong></td><td>${p.cpu}%</td><td>${p.ram}%</td><td class="${p.risk==='ALTO'?'accent-txt':'green-txt'}">${p.risk}</td><td><button class="btn-danger" style="padding:3px 8px;font-size:10px;" onclick="killProc(${p.pid})">Encerrar</button></td></tr>`).join('');
}

async function killProc(pid) {
    const res = await fetch('/api/processes/kill', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({ pid }) });
    const d = await res.json();
    appendLog(`[ANTI-KEYLOGGER] ${d.msg}`);
    addChatMsg(`🛡️ ${d.msg}`, 'ai');
    loadProcesses();
}

function saveAbuseKey() {
    const key = document.getElementById('set-abuse-key').value.trim();
    saveProfile({ abuseipdb_key: key });
    appendLog('[THREAT-INTEL] Chave API AbuseIPDB salva no perfil local.');
}
