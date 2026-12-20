import os, re, shutil

# 0. Backup rápido de segurança antes de alterar
os.makedirs("backup_v44", exist_ok=True)
for f in ["app.py", "ui/templates/index.html", "ui/static/css/style.css", "ui/static/js/hud.js"]:
    if os.path.exists(f):
        shutil.copy2(f, os.path.join("backup_v44", os.path.basename(f)))

# 1. ATUALIZAR app.py
with open("app.py", "r", encoding="utf-8") as f:
    app_code = f.read()

if "smtplib" not in app_code:
    app_code = "import smtplib, urllib.request, urllib.parse\nfrom email.message import EmailMessage\n" + app_code

alerts_backend = '''
ALERTS_CFG_PATH = 'data/profiles/alerts_config.json'

def get_alerts_cfg():
    default = {"discord_webhook": "", "whatsapp_phone": "", "whatsapp_apikey": "", "email_to": "", "smtp_user": "", "smtp_pass": ""}
    if os.path.exists(ALERTS_CFG_PATH):
        try:
            with open(ALERTS_CFG_PATH, 'r', encoding='utf-8') as f:
                default.update(json.load(f))
        except Exception:
            pass
    return default

def dispatch_external_alerts(title, body):
    cfg = get_alerts_cfg()
    sent = []
    if cfg.get("discord_webhook", "").startswith("http"):
        try:
            payload = json.dumps({"username": "NexGuard XDR Sentinel", "content": f"🚨 **{title}**\\n{body}"}).encode("utf-8")
            req = urllib.request.Request(cfg["discord_webhook"], data=payload, headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=4)
            sent.append("Discord")
        except Exception:
            pass
    if cfg.get("whatsapp_phone") and cfg.get("whatsapp_apikey"):
        try:
            txt = urllib.parse.quote(f"🛡️ NexGuard XDR: {title} - {body}")
            url = f"https://callmebot.com{cfg['whatsapp_phone']}&text={txt}&apikey={cfg['whatsapp_apikey']}"
            urllib.request.urlopen(url, timeout=4)
            sent.append("WhatsApp")
        except Exception:
            pass
    if cfg.get("email_to") and cfg.get("smtp_user") and cfg.get("smtp_pass"):
        try:
            msg = EmailMessage()
            msg["Subject"] = f"[NexGuard XDR] {title}"
            msg["From"] = cfg["smtp_user"]
            msg["To"] = cfg["email_to"]
            msg.set_content(body)
            with smtplib.SMTP_SSL("https://gmail.com", 465, timeout=5) as smtp:
                smtp.login(cfg["smtp_user"], cfg["smtp_pass"])
                smtp.send_message(msg)
            sent.append("E-mail")
        except Exception:
            pass
    return sent

@app.route('/api/alerts/config', methods=['GET', 'POST'])
def alerts_config():
    if request.method == 'POST':
        cfg = get_alerts_cfg()
        cfg.update(request.json)
        os.makedirs(os.path.dirname(ALERTS_CFG_PATH), exist_ok=True)
        with open(ALERTS_CFG_PATH, 'w', encoding='utf-8') as f:
            json.dump(cfg, f, indent=4)
        log_forensic("ALERTAS", "INFO", "Canais externos (Discord/WhatsApp/E-mail) atualizados.", "SALVO")
        return jsonify({"ok": True, "config": cfg})
    return jsonify(get_alerts_cfg())

@app.route('/api/alerts/test', methods=['POST'])
def alerts_test():
    sent = dispatch_external_alerts("Teste de Alerta Tático", f"Estação {socket.gethostname()} conectada ao NexGuard XDR Stealth Cockpit.")
    if sent:
        return jsonify({"ok": True, "msg": f"✅ Alerta disparado com sucesso para: {', '.join(sent)}!"})
    return jsonify({"ok": False, "msg": "⚠️ Preencha ao menos um canal (Discord, WhatsApp ou E-mail) e salve antes de testar."})
'''

if "ALERTS_CFG_PATH" not in app_code:
    app_code = app_code.replace("class WindowAPI:", alerts_backend + "\nclass WindowAPI:")
    app_code = app_code.replace(
        "block_ip(attacker_ip)",
        "block_ip(attacker_ip)\n    threading.Thread(target=dispatch_external_alerts, args=('Intrusão Neutralizada', f'IP malicioso {attacker_ip} bloqueado pelo SOAR.'), daemon=True).start()"
    )

with open("app.py", "w", encoding="utf-8") as f:
    f.write(app_code)

# 2. ATUALIZAR ui/templates/index.html
with open("ui/templates/index.html", "r", encoding="utf-8") as f:
    html = f.read()

new_top_section = '''        <!-- COLUNA 1: SIDEBAR RETRÁTIL STEALTH COCKPIT -->
        <aside id="main-sidebar" class="sidebar glass-card stealth-cut">
            <button class="sidebar-collapse-btn" onclick="toggleSidebar()" data-tip="Recolher/Expandir barra lateral (Ctrl+B)">◀</button>

            <div class="profile-box">
                <div class="avatar-ring avatar-xl" onclick="cycleCyberAvatar()" data-tip="Clique para alternar brasão (Fênix, Águia, Lobo, Escudo)">
                    <img id="avatar-img" src="{{ profile.avatar if profile.avatar else '' }}" alt="Brasão Guardião">
                    <span id="status-emoji" class="emoji-btn">{{ profile.emoji }}</span>
                </div>

                <div class="host-frame hide-collapsed" data-tip="Telemetria em tempo real da máquina">
                    <div class="hf-row"><span>MÁQUINA</span><strong id="host-name">{{ hostname or 'LOCALHOST' }}</strong></div>
                    <div class="hf-row"><span>S.O.</span><strong id="host-os">{{ os_full or os_name }}</strong></div>
                    <div class="hf-row"><span>HORÁRIO</span><strong id="host-clock" class="accent-txt">--:--:--</strong></div>
                    <div class="hf-row"><span>UPTIME</span><strong id="host-uptime" class="green-txt">{{ uptime or '00:00:00' }}</strong></div>
                </div>

                <div class="status-badge hide-collapsed"><span id="badge-emoji">{{ profile.emoji }}</span> {{ profile.status_text }}</div>
                <h2 id="profile-name" class="hide-collapsed">{{ profile.name }}</h2>
                <p id="profile-role" class="sub-info hide-collapsed">{{ profile.role }}</p>
            </div>

            <nav class="menu-list">
                <button class="nav-btn active" onclick="switchTab('tab-home', this)" data-tip="Visão Geral"><span class="nav-ico">❖</span><span class="nav-txt">Visão Geral (Painel)</span></button>
                <button class="nav-btn" onclick="switchTab('tab-fim', this)" data-tip="Integridade FIM"><span class="nav-ico">📁</span><span class="nav-txt">Integridade (FIM)</span></button>
                <button class="nav-btn" onclick="switchTab('tab-net', this)" data-tip="Rede & Intrusão"><span class="nav-ico">🛡️</span><span class="nav-txt">Rede & Intrusão</span></button>
                <button class="nav-btn" onclick="switchTab('tab-gamer', this)" data-tip="Gamer & Contas"><span class="nav-ico">🎮</span><span class="nav-txt">Gamer & Contas</span></button>
                <button class="nav-btn" onclick="switchTab('tab-web3', this)" data-tip="Carteiras Web3"><span class="nav-ico">🪙</span><span class="nav-txt">Carteiras Web3</span></button>
                <button class="nav-btn" onclick="switchTab('tab-soar', this)" data-tip="Automação SOAR"><span class="nav-ico">⚡</span><span class="nav-txt">Automação SOAR</span></button>
                <button class="nav-btn pro-only" onclick="switchTab('tab-logs', this)" data-tip="Logs Forenses"><span class="nav-ico">📄</span><span class="nav-txt">Logs Forenses</span></button>
                <button class="nav-btn" data-tab="settings" onclick="switchTab('tab-settings', this)" data-tip="Configurações & Alertas"><span class="nav-ico">⚙️</span><span class="nav-txt">Configurações & Alertas</span></button>
            </nav>

            <div class="license-box">
                <span class="dot-live"></span>
                <div class="hide-collapsed">
                    <small>Licença Ativa:</small>
                    <strong id="license-label">{{ 'NexGuard Pro 360°' if profile.mode == 'PRO' else 'Residencial Gratuita' }}</strong>
                </div>
            </div>
        </aside>

        <!-- COLUNA 2: NÚCLEO CENTRAL STEALTH COCKPIT -->
        <main class="center-area">
            <header class="topbar glass-card stealth-cut pywebview-drag-region">
                <div class="top-brand-block">
                    <div class="top-title-row">
                        <svg class="brand-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2L3 6v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V6l-9-4z"/><path d="M9 12l2 2 4-4"/></svg>
                        <span class="top-title-main">NEXGUARD XDR</span>
                    </div>
                    <span class="top-title-sub">STEALTH COCKPIT • AUTONOMOUS QUANTUM DEFENSE v4.5</span>
                </div>
                <div class="top-meta">
                    <span class="meta-pill"><svg class="meta-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 15 8.5 22 9.3 17 14 18.2 21 12 17.7 5.8 21 7 14 2 9.3 9 8.5 12 2"/></svg> $NXG: <strong id="nxg-points" class="green-txt">150</strong></span>
                    <span class="meta-pill"><svg class="meta-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z"/></svg> TEMP: <strong id="top-temp">--°C</strong></span>
                    <span class="meta-pill"><svg class="meta-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg> SO: <strong>{{ os_name.upper() }}</strong></span>
                    <button class="btn-ai-toggle" onclick="toggleCopilot()" data-tip="Abrir Sentinela IA (Ctrl+K)">
                        <svg class="meta-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="8" width="18" height="12" rx="3"/><circle cx="9" cy="14" r="1.5"/><circle cx="15" cy="14" r="1.5"/><path d="M12 2v6"/></svg>
                        Sentinela IA
                    </button>
                </div>
            </header>'''

html = re.sub(r'<aside[\s\S]*?</header>', new_top_section, html, count=1)

new_globe = '''<div id="threat-globe" class="mini-radar threat-globe" data-tip="Globo de Monitoramento: rastreia origem de conexões e ataques">
                            <div class="globe-grid"></div>
                            <div class="radar-sweep"></div>
                            <div id="globe-ping" class="globe-ping"></div>
                            <div class="radar-center">
                                <strong id="threat-num">0</strong>
                                <small>AMEAÇAS</small>
                                <span id="threat-origin" class="origin-tag">🌐 PERÍMETRO LIMPO</span>
                            </div>
                        </div>'''

html = re.sub(r'<div class="mini-radar">[\s\S]*?</div>\s*</div>', new_globe, html, count=1)

alerts_card_html = '''                    <div class="set-card" style="margin-bottom:14px;">
                        <div class="box-head" style="margin-bottom:4px;">
                            <h4>📡 Central de Disparo de Alertas (Discord, WhatsApp & E-mail)</h4>
                            <span class="tag">NOTIFICAÇÃO INSTANTÂNEA</span>
                        </div>
                        <p class="sub-info">Receba alertas imediatos no celular ou servidor sempre que o NexGuard bloquear uma intrusão.</p>
                        <div class="settings-grid" style="margin-bottom:6px;">
                            <div>
                                <label class="lbl">💬 Webhook do Discord (URL):</label>
                                <input type="text" id="cfg-discord" placeholder="https://discord.com...">
                                <label class="lbl">📱 WhatsApp (DDI+DDD+Número, ex: 5511999999999):</label>
                                <input type="text" id="cfg-wpp-phone" placeholder="5511999999999">
                                <label class="lbl">🔑 API Key CallMeBot (WhatsApp):</label>
                                <input type="password" id="cfg-wpp-key" placeholder="Chave API gratuita do CallMeBot">
                            </div>
                            <div>
                                <label class="lbl">📧 E-mail de Destino para Alertas:</label>
                                <input type="email" id="cfg-email-to" placeholder="seuemail@gmail.com">
                                <label class="lbl">📤 E-mail Remetente (Gmail SMTP):</label>
                                <input type="email" id="cfg-smtp-user" placeholder="seuemail@gmail.com">
                                <label class="lbl">🔐 Senha de App do Gmail (16 dígitos):</label>
                                <input type="password" id="cfg-smtp-pass" placeholder="Senha de aplicativo Google">
                            </div>
                        </div>
                        <div class="btn-group">
                            <button class="btn-primary" onclick="saveAlertChannels()">💾 Salvar Canais de Alerta</button>
                            <button class="btn-outline" onclick="testAlertChannels()">🚀 Disparar Teste Agora</button>
                        </div>
                        <div id="alert-test-msg" class="console-box" style="margin-top:8px; margin-bottom:0;">Status: Configure seus canais acima e clique em Disparar Teste.</div>
                    </div>

                    <div class="about-quantum">'''

if "cfg-discord" not in html:
    html = html.replace('<div class="about-quantum">', alerts_card_html, 1)

with open("ui/templates/index.html", "w", encoding="utf-8") as f:
    f.write(html)

# 3. ATUALIZAR ui/static/css/style.css
with open("ui/static/css/style.css", "r", encoding="utf-8") as f:
    css = f.read()

stealth_css = '''
/* === CONCEITO 2: STEALTH COCKPIT (VIDRO TRANSPARENTE + CANTOS CHANFRADOS + SIDEBAR RETRÁTIL) === */
:root {
    --bg: #04070d;
    --card: rgba(7, 14, 24, 0.30) !important;
    --accent: #00ff9d;
    --green: #00f3ff;
    --border: rgba(0, 255, 157, 0.34);
    --text: #f0f9ff;
}
.glass-card {
    background: rgba(7, 14, 24, 0.30) !important;
    backdrop-filter: blur(18px) saturate(140%) !important;
    -webkit-backdrop-filter: blur(18px) saturate(140%) !important;
    border: 1px solid rgba(0, 255, 157, 0.34) !important;
    box-shadow: inset 0 0 18px rgba(0, 255, 157, 0.05), 0 8px 32px rgba(0, 0, 0, 0.55) !important;
}
.stealth-cut {
    clip-path: polygon(0 12px, 12px 0, calc(100% - 12px) 0, 100% 12px, 100% calc(100% - 12px), calc(100% - 12px) 100%, 12px 100%, 0 calc(100% - 12px));
}
.top-title-main, .v-card strong, .m-top h3, #profile-name {
    text-shadow: 0 2px 10px rgba(0, 0, 0, 0.95), 0 0 12px color-mix(in srgb, var(--accent) 45%, transparent);
}
.sidebar { position: relative; transition: all 0.25s ease; }
.app-layout.sidebar-collapsed { grid-template-columns: 74px 1fr !important; }
.app-layout.sidebar-collapsed .sidebar { padding: 14px 8px; align-items: center; }
.app-layout.sidebar-collapsed .hide-collapsed,
.app-layout.sidebar-collapsed .nav-txt { display: none !important; }
.app-layout.sidebar-collapsed .nav-btn { justify-content: center; padding: 10px 0; }
.app-layout.sidebar-collapsed .avatar-ring.avatar-xl { width: 48px; height: 48px; margin-bottom: 12px; }
.app-layout.sidebar-collapsed .emoji-btn { width: 18px; height: 18px; font-size: 10px; }
.sidebar-collapse-btn {
    position: absolute; top: 10px; right: 10px; width: 24px; height: 24px; border-radius: 6px;
    border: 1px solid var(--border); background: rgba(255,255,255,0.06); color: var(--accent);
    font-size: 10px; cursor: pointer; display: flex; align-items: center; justify-content: center; z-index: 10;
}
.sidebar-collapse-btn:hover { background: var(--accent); color: #040811; }
.app-layout.sidebar-collapsed .sidebar-collapse-btn { right: 50%; transform: translateX(50%); top: 6px; }
.app-layout.sidebar-collapsed .profile-box { margin-top: 22px; }
.avatar-ring.avatar-xl {
    width: 96px; height: 96px; margin: 4px auto 12px; border-radius: 50%; padding: 3px;
    background: linear-gradient(135deg, var(--accent), transparent 60%, var(--green));
    box-shadow: 0 0 22px color-mix(in srgb, var(--accent) 35%, transparent); transition: 0.25s;
}
.avatar-ring.avatar-xl:hover { transform: scale(1.05); }
.avatar-ring.avatar-xl img { border: 2px solid #060911; background: #07101f; }
.nav-btn { display: flex; align-items: center; gap: 9px; }
.nav-ico { font-size: 14px; width: 18px; text-align: center; flex-shrink: 0; }
.top-title-row { display: flex; align-items: center; gap: 8px; }
.brand-svg { width: 22px; height: 22px; color: var(--accent); filter: drop-shadow(0 0 8px var(--accent)); }
.meta-pill, .btn-ai-toggle { display: inline-flex; align-items: center; gap: 6px; }
.meta-svg { width: 14px; height: 14px; color: var(--accent); flex-shrink: 0; }
.btn-ai-toggle:hover .meta-svg { color: #040811; }

.threat-globe {
    flex: 0 0 156px !important; width: 156px !important; height: 156px !important;
    border: 1.5px solid var(--accent) !important;
    box-shadow: inset 0 0 22px rgba(0, 255, 157, 0.18), 0 0 18px rgba(0, 255, 157, 0.15);
}
.globe-grid {
    position: absolute; inset: 6px; border-radius: 50%;
    background:
        repeating-radial-gradient(circle, transparent 0, transparent 18px, rgba(0, 255, 157, 0.14) 19px),
        linear-gradient(90deg, transparent 49%, rgba(0, 255, 157, 0.2) 50%, transparent 51%),
        linear-gradient(0deg, transparent 49%, rgba(0, 255, 157, 0.2) 50%, transparent 51%);
}
.globe-ping {
    position: absolute; top: 28%; right: 26%; width: 9px; height: 9px; border-radius: 50%;
    background: var(--red); box-shadow: 0 0 12px var(--red); opacity: 0; transition: opacity 0.3s;
}
.threat-globe.alert-active { border-color: var(--red) !important; box-shadow: inset 0 0 28px rgba(255, 59, 92, 0.35), 0 0 24px rgba(255, 59, 92, 0.45); }
.threat-globe.alert-active .globe-ping { opacity: 1; animation: pingPulse 1s infinite; }
.origin-tag { display: block; margin-top: 3px; font-size: 8.5px; font-weight: 800; color: var(--accent); }
.threat-globe.alert-active .origin-tag { color: var(--red); }
@keyframes pingPulse { 0% { transform: scale(0.9); } 50% { transform: scale(1.6); } 100% { transform: scale(0.9); } }
'''

if "STEALTH COCKPIT" not in css:
    css += "\n" + stealth_css
with open("ui/static/css/style.css", "w", encoding="utf-8") as f:
    f.write(css)
# 4. ATUALIZAR ui/static/js/hud.js
with open("ui/static/js/hud.js", "r", encoding="utf-8") as f:
    js = f.read()

stealth_js = '''
// === STEALTH COCKPIT v4.5: BRASÕES, SIDEBAR RETRÁTIL, GLOBO DE ORIGEM & ALERTAS ===
const CYBER_AVATARS = [
    "data:image/svg+xml;utf8," + encodeURIComponent(`<svg xmlns="http://w3.org" viewBox="0 0 120 120"><rect width="120" height="120" rx="60" fill="#050b14"/><path d="M60 16 L94 30 V62 C94 84 60 104 60 104 C60 104 26 84 26 62 V30 Z" fill="none" stroke="#00ff9d" stroke-width="3"/><path d="M32 54 L52 44 L60 28 L68 44 L88 54 L72 62 L78 78 L60 68 L42 78 L48 62 Z" fill="none" stroke="#00f3ff" stroke-width="3" stroke-linejoin="round"/><circle cx="60" cy="52" r="4" fill="#00ff9d"/></svg>`),
    "data:image/svg+xml;utf8," + encodeURIComponent(`<svg xmlns="http://w3.org" viewBox="0 0 120 120"><rect width="120" height="120" rx="60" fill="#071120"/><path d="M22 48 L52 34 L60 22 L68 34 L98 48 L78 58 L88 76 L60 66 L32 76 L42 58 Z" fill="none" stroke="#00f3ff" stroke-width="3.5" stroke-linejoin="round"/><circle cx="48" cy="44" r="3" fill="#00ff88"/><circle cx="72" cy="44" r="3" fill="#00ff88"/></svg>`),
    "data:image/svg+xml;utf8," + encodeURIComponent(`<svg xmlns="http://w3.org" viewBox="0 0 120 120"><rect width="120" height="120" rx="60" fill="#071120"/><path d="M32 28 L44 52 L60 44 L76 52 L88 28 L92 68 L60 96 L28 68 Z" fill="none" stroke="#00f3ff" stroke-width="3.5" stroke-linejoin="round"/><polygon points="44,62 53,66 46,70" fill="#00ff88"/><polygon points="76,62 67,66 74,70" fill="#00ff88"/></svg>`),
    "data:image/svg+xml;utf8," + encodeURIComponent(`<svg xmlns="http://w3.org" viewBox="0 0 120 120"><rect width="120" height="120" rx="60" fill="#071120"/><polygon points="60,20 95,40 95,80 60,100 25,80 25,40" fill="none" stroke="#00f3ff" stroke-width="3.5"/><circle cx="60" cy="60" r="18" fill="none" stroke="#00ff88" stroke-width="3"/></svg>`)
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
'''

if "STEALTH COCKPIT v4.5" not in js:
    js += "\n" + stealth_js
with open("ui/static/js/hud.js", "w", encoding="utf-8") as f:
    f.write(js)

print("\n✅ ATUALIZAÇÃO STEALTH COCKPIT APLICADA COM SUCESSO EM TODOS OS 4 ARQUIVOS!")
