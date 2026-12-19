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
    document.getElementById('license-label').innerText = isPro ? 'NexGuard Pro 360°' : 'Residencial Gratuita';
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
            box.innerText = '⚠️ Nenhum Cofre Quântico criado ainda. Digite uma Senha Mestra acima e clique em Gerar Carteira Quântica.';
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
        box.innerText = `✅ CARTEIRA CRIADA! Endereço: ${d.address} | ID: ${d.quantum_id} | ANOTE SUA SEED (12 PALAVRAS): [ ${d.seed_phrase} ]`;
        appendLog(`[QUANTUM-VAULT] Carteira Nativa Pós-Quântica criada e cifrada: ${d.address}`);
        addChatMsg(`⚛️ Sua Carteira Nativa Pós-Quântica foi criada com sucesso! Guarde suas 12 palavras em local físico seguro.`, 'ai');
        playCyberBeep(980, 0.12);
    } else {
        box.innerText = `❌ ${d.msg}`;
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
        box.innerText = `🔓 COFRE DESBLOQUEADO | Endereço: ${d.address} | SEED PHRASE: [ ${d.seed} ]`;
        playCyberBeep(880, 0.08);
    } else {
        box.innerText = d.msg;
        appendLog(d.msg);
        playCyberBeep(280, 0.2);
    }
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

// Incremento suave de pontos Proof-of-Defense ($NXG) enquanto o guardião está ativo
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
