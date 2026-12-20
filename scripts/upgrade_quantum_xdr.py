import os
import re
import shutil
from datetime import datetime

BACKUP_DIR = f"backup_quantum_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
FILES_TO_BACKUP = [
    "app.py",
    "core/quantum_vault.py",
    "ui/templates/index.html",
    "ui/static/css/style.css",
    "ui/static/js/hud.js"
]

def make_backup():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    for f in FILES_TO_BACKUP:
        if os.path.exists(f):
            dest = os.path.join(BACKUP_DIR, f)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copy2(f, dest)
    print(f"📦 Backup criado com segurança em: {BACKUP_DIR}/")

def update_quantum_vault():
    path = "core/quantum_vault.py"
    with open(path, "r", encoding="utf-8") as f:
        code = f.read()
    code = code.replace('"0xNXG"', '"0xQXDR"')
    code = code.replace('$NXG', '$QXDR')
    code = code.replace('NexGuard Quantum Vault', 'Quantum XDR Vault')
    code = code.replace('nexguard-quantum-vault-v1', 'quantum-xdr-vault-v1')
    with open(path, "w", encoding="utf-8") as f:
        f.write(code)
    print("✅ core/quantum_vault.py atualizado para $QXDR (0xQXDR...)")

def update_app_py():
    path = "app.py"
    with open(path, "r", encoding="utf-8") as f:
        code = f.read()

    # 1. Adiciona hashlib no import se não existir
    if "import hashlib" not in code:
        code = "import hashlib\n" + code

    # 2. Atualiza perfil padrão para incluir transparency e pin_hash
    old_default = '''    default = {
        "name": "Zael85", "role": "Fundador & Admin", "emoji": "🛡️",
        "status_text": "NEXGUARD 24/7 ATIVO", "mode": "PRO", "theme": "cyan", "avatar": ""
    }'''
    new_default = '''    default = {
        "name": "Zael85", "role": "Fundador & Admin", "emoji": "🛡️",
        "status_text": "QUANTUM XDR 24/7 ATIVO", "mode": "PRO", "theme": "cyan",
        "transparency": 0.78, "pin_hash": "", "avatar": ""
    }'''
    if old_default in code:
        code = code.replace(old_default, new_default)

    # 3. Atualiza /api/profile para salvar senha/PIN com SHA-512 e verificar desbloqueio
    old_route = '''@app.route('/api/profile', methods=['POST'])
def update_profile():
    profile = get_profile()
    profile.update(request.json)
    with open(PROFILE_PATH, 'w', encoding='utf-8') as f:
        json.dump(profile, f, indent=4)
    return jsonify({"ok": True, "profile": profile})'''

    new_route = '''@app.route('/api/profile', methods=['POST'])
def update_profile():
    profile = get_profile()
    data = dict(request.json or {})
    new_pin = data.pop("pin", "").strip()
    if new_pin:
        profile["pin_hash"] = hashlib.sha512(new_pin.encode("utf-8")).hexdigest()
    profile.update(data)
    os.makedirs(os.path.dirname(PROFILE_PATH), exist_ok=True)
    with open(PROFILE_PATH, 'w', encoding='utf-8') as f:
        json.dump(profile, f, indent=4)
    safe_profile = {k: v for k, v in profile.items() if k != "pin_hash"}
    safe_profile["has_pin"] = bool(profile.get("pin_hash"))
    return jsonify({"ok": True, "profile": safe_profile})

@app.route('/api/profile/verify-pin', methods=['POST'])
def verify_profile_pin():
    profile = get_profile()
    saved_hash = profile.get("pin_hash", "")
    if not saved_hash:
        return jsonify({"ok": True})
    pin = (request.json or {}).get("pin", "").strip()
    ok = hashlib.sha512(pin.encode("utf-8")).hexdigest() == saved_hash
    return jsonify({"ok": ok})'''

    if old_route in code:
        code = code.replace(old_route, new_route)

    # 4. Atualiza marcas NexGuard -> Quantum XDR
    code = code.replace("NexGuard XDR v4.4 Quantum Edition", "QUANTUM XDR // Autonomous Cyber & Quantum Defense")
    code = code.replace("NexGuard XDR v3.0", "QUANTUM XDR v5.0")
    code = code.replace("NexGuard XDR", "QUANTUM XDR")

    with open(path, "w", encoding="utf-8") as f:
        f.write(code)
    print("✅ app.py atualizado com persistência de conta/senha/transparência e marca QUANTUM XDR")

def update_css():
    path = "ui/static/css/style.css"
    with open(path, "r", encoding="utf-8") as f:
        css = f.read()

    # Substitui --card para suportar transparência dinâmica (--glass-alpha)
    css = re.sub(
        r"--card:\s*rgba\([^)]+\);",
        "--glass-alpha: 0.78;\n    --card: rgba(10, 17, 30, var(--glass-alpha));",
        css,
        count=1
    )

    extra_css = """

/* === UPGRADE QUANTUM XDR v5.0: AUTO-HOVER SIDEBAR, GLASSMORPHISM & SEED GRID === */
body.glass-translucent {
    background: radial-gradient(circle at 15% 20%, #091526 0%, #04070e 65%, #020409 100%);
}
.glass-card {
    background: rgba(10, 17, 30, var(--glass-alpha, 0.78)) !important;
    backdrop-filter: blur(18px) saturate(140%) !important;
    -webkit-backdrop-filter: blur(18px) saturate(140%) !important;
    transition: background 0.25s ease, border-color 0.25s ease;
}

/* Sidebar elegante com abertura automática no Hover */
.app-layout {
    grid-template-columns: 74px 1fr !important;
    transition: grid-template-columns 0.28s cubic-bezier(0.22, 1, 0.36, 1);
}
.app-layout.sidebar-pinned {
    grid-template-columns: 245px 1fr !important;
}
#main-sidebar {
    width: 74px;
    overflow: hidden;
    transition: width 0.28s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.28s ease;
    z-index: 50;
}
#main-sidebar:hover,
.app-layout.sidebar-pinned #main-sidebar {
    width: 245px;
    box-shadow: 12px 0 35px rgba(0, 0, 0, 0.65);
}
#main-sidebar .hide-collapsed,
#main-sidebar .nav-txt {
    opacity: 0;
    white-space: nowrap;
    transition: opacity 0.2s ease;
    pointer-events: none;
}
#main-sidebar:hover .hide-collapsed,
#main-sidebar:hover .nav-txt,
.app-layout.sidebar-pinned #main-sidebar .hide-collapsed,
.app-layout.sidebar-pinned #main-sidebar .nav-txt {
    opacity: 1;
    pointer-events: auto;
}
#main-sidebar .avatar-ring {
    width: 44px;
    height: 44px;
    transition: all 0.25s ease;
}
#main-sidebar:hover .avatar-ring,
.app-layout.sidebar-pinned #main-sidebar .avatar-ring {
    width: 74px;
    height: 74px;
}

/* Seletor rápido de transparência e temas no topo */
.glass-controls {
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid var(--border);
    padding: 4px 10px;
    border-radius: 20px;
    font-size: 11px;
}
.glass-controls input[type="range"] {
    width: 72px;
    accent-color: var(--accent);
    cursor: pointer;
}
.mini-swatch {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    border: 1px solid rgba(255,255,255,0.7);
    cursor: pointer;
    transition: transform 0.15s;
}
.mini-swatch:hover { transform: scale(1.25); }

/* Abas limpas da Carteira & Grid de 12 Palavras */
.vault-subtabs {
    display: flex;
    gap: 8px;
    margin: 10px 0 12px;
}
.v-subtab {
    flex: 1;
    padding: 8px 12px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: rgba(255, 255, 255, 0.03);
    color: var(--muted);
    font-weight: 600;
    font-size: 12px;
    cursor: pointer;
    transition: 0.2s;
}
.v-subtab.active {
    background: color-mix(in srgb, var(--accent) 16%, transparent);
    color: var(--accent);
    border-color: var(--accent);
}
.seed-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
    margin-top: 10px;
}
.seed-word-card {
    background: rgba(6, 11, 20, 0.85);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 6px 10px;
    font-family: 'Consolas', monospace;
    font-size: 12px;
    display: flex;
    justify-content: space-between;
    color: var(--text);
}
.seed-word-card span {
    color: var(--muted);
    font-size: 10px;
}
"""
    if "UPGRADE QUANTUM XDR v5.0" not in css:
        css += extra_css
        with open(path, "w", encoding="utf-8") as f:
            f.write(css)
    print("✅ ui/static/css/style.css atualizado (Auto-Hover Sidebar, Transparência & Grid 12 Palavras)")


def update_html():
    path = "ui/templates/index.html"
    with open(path, "r", encoding="utf-8") as f:
        html = f.read()

    html = html.replace("NexGuard XDR // Guardião Digital 24/7", "QUANTUM XDR // Autonomous Cyber & Quantum Defense")
    html = html.replace("NEXGUARD XDR", "QUANTUM XDR")
    html = html.replace("NexGuard XDR", "QUANTUM XDR")
    html = html.replace("NexGuard Pro 360°", "Quantum XDR Enterprise")
    html = html.replace("Sentinela NexGuard IA", "Sentinela Quantum IA")
    html = html.replace("$NXG", "$QXDR")

    html = html.replace(
        'onclick="toggleSidebar()" data-tip="Recolher/Expandir barra lateral (Ctrl+B)">◀</button>',
        'id="pin-sidebar-btn" onclick="togglePinSidebar()" data-tip="Fixar/Desafixar barra lateral (Auto-abertura ao aproximar o mouse)">📌</button>'
    )

    old_top_btn = re.search(r'<button class="btn-ai-toggle"[\s\S]*?</button>', html)
    if old_top_btn:
        glass_widget = "\n".join([
            '<div class="glass-controls" data-tip="Personalize o Tema e o Efeito Translúcido do Cockpit">',
            '    <span class="mini-swatch" style="background:#00f3ff" onclick="setTheme(\'cyan\')" title="Quantum Cyan"></span>',
            '    <span class="mini-swatch" style="background:#00ff88" onclick="setTheme(\'emerald\')" title="Matrix Emerald"></span>',
            '    <span class="mini-swatch" style="background:#b829ff" onclick="setTheme(\'purple\')" title="Nebula Purple"></span>',
            '    <span class="mini-swatch" style="background:#ff3b5c" onclick="setTheme(\'crimson\')" title="Crimson Alert"></span>',
            '    <span style="color:var(--muted);margin-left:4px;">Vidro:</span>',
            '    <input type="range" id="top-alpha-slider" min="45" max="96" value="{{ ((profile.transparency or 0.78) * 100)|int }}" oninput="setGlassAlpha(this.value / 100, false)" onchange="setGlassAlpha(this.value / 100, true)">',
            '</div>'
        ])
        html = html.replace(old_top_btn.group(0), glass_widget)

    vault_pattern = re.compile(r'<div class="about-quantum" style="margin-bottom:14px;">[\s\S]*?<div id="vault-display"[\s\S]*?</div>\s*</div>')
    new_vault_html = "\n".join([
        '<div class="about-quantum" style="margin-bottom:14px;">',
        '    <div class="box-head" style="margin-bottom:6px;">',
        '        <div>',
        '            <span class="about-badge">⚛️ CRIPTOGRAFIA PBKDF2-SHA512 (600K) + HMAC-SHA512</span>',
        '            <h3>🔐 Carteira Nativa Quantum XDR Vault ($QXDR / Multichain)</h3>',
        '        </div>',
        '        <span id="vault-badge" class="tag">AUTOCUSTÓDIA BLINDADA</span>',
        '    </div>',
        '    <div class="vault-subtabs">',
        '        <button id="vtab-btn-create" class="v-subtab active" onclick="switchVaultSubtab(\'create\')">➕ Nova Carteira / Senha</button>',
        '        <button id="vtab-btn-recover" class="v-subtab" onclick="switchVaultSubtab(\'recover\')">🔑 Abrir com 12 Palavras</button>',
        '    </div>',
        '    <div id="vpanel-create" class="form-row" style="margin:8px 0;">',
        '        <input type="password" id="vault-pwd" placeholder="Senha Mestra (mín. 8 caracteres) para criar ou abrir...">',
        '        <button class="btn-primary" style="white-space:nowrap;" onclick="createNativeVault()">⚛️ Gerar Carteira</button>',
        '        <button class="btn-outline" style="white-space:nowrap;" onclick="unlockNativeVault()">🔓 Abrir Cofre</button>',
        '        <button class="btn-outline" style="white-space:nowrap;" onclick="lockNativeVault()">🔒 Bloquear</button>',
        '    </div>',
        '    <div id="vpanel-recover" style="display:none; margin:8px 0;">',
        '        <div class="form-row" style="margin-bottom:6px;">',
        '            <input type="text" id="vault-seed-input" placeholder="Cole ou digite suas 12 palavras separadas por espaço...">',
        '        </div>',
        '        <div class="form-row">',
        '            <input type="password" id="vault-recover-pwd" placeholder="Nova Senha Mestra (opcional, se quiser salvar neste PC)">',
        '            <button class="btn-primary" style="white-space:nowrap;" onclick="recoverNativeVault(false)">⚡ Abrir Agora (RAM)</button>',
        '            <button class="btn-outline" style="white-space:nowrap;" onclick="recoverNativeVault(true)">💾 Restaurar & Salvar</button>',
        '            <button class="btn-outline" style="white-space:nowrap;" onclick="lockNativeVault()">🔒 Bloquear</button>',
        '        </div>',
        '    </div>',
        '    <div id="vault-display" class="console-box" style="margin-top:10px;">Status do Cofre: Verificando integridade quântica...</div>',
        '    <div id="vault-seed-grid-wrap" style="display:none; margin-top:10px;">',
        '        <div style="display:flex; justify-content:space-between; align-items:center;">',
        '            <small style="color:#00ff88; font-weight:bold;">🔑 FRASE SEMENTE DE RECUPERAÇÃO (12 PALAVRAS):</small>',
        '            <button class="btn-outline" style="padding:4px 10px; font-size:11px;" onclick="copySeedPhrase()">📋 Copiar 12 Palavras</button>',
        '        </div>',
        '        <div id="vault-seed-grid" class="seed-grid"></div>',
        '    </div>',
        '</div>'
    ])
    if vault_pattern.search(html):
        html = vault_pattern.sub(new_vault_html, html, count=1)

    old_profile_card = re.search(r'<div class="set-card">\s*<h4>👤 Perfil do Operador[\s\S]*?</div>\s*</div>\s*<div class="set-card">', html)
    if old_profile_card:
        new_profile_card = "\n".join([
            '<div class="set-card">',
            '    <h4>👤 Conta do Operador, Senha & Plano</h4>',
            '    <p class="sub-info">Suas configurações e senha ficam salvas permanentemente no cofre local.</p>',
            '    <label class="lbl">Nome de Exibição:</label>',
            '    <input type="text" id="set-name" value="{{ profile.name }}">',
            '    <label class="lbl">Cargo / Título:</label>',
            '    <input type="text" id="set-role" value="{{ profile.role }}">',
            '    <label class="lbl">🔐 Senha / PIN de Proteção da Conta (Opcional):</label>',
            '    <input type="password" id="set-pin" placeholder="Digite para definir ou alterar sua senha de acesso">',
            '    <input type="file" id="avatar-input" accept="image/*" hidden onchange="uploadAvatar(event)">',
            '    <div class="btn-group" style="margin-top:8px;">',
            '        <button class="btn-primary" onclick="saveFullAccountSettings()">💾 Salvar Conta & Senha</button>',
            '        <button class="btn-outline" onclick="document.getElementById(\'avatar-input\').click()">🖼️ Foto</button>',
            '        <button class="btn-outline" onclick="cycleEmoji()">🎭 Ícone</button>',
            '    </div>',
            '    <div id="account-save-msg" style="font-size:11px; color:var(--green); margin-top:6px;"></div>',
            '    <div class="plan-selector" style="margin-top:10px;">',
            '        <span class="lbl">Escolha seu Plano:</span>',
            '        <div class="mode-row">',
            '            <span>FREE</span>',
            '            <label class="switch">',
            '                <input type="checkbox" id="mode-toggle" {% if profile.mode == \'PRO\' %}checked{% endif %} onchange="toggleMode()">',
            '                <span class="slider"></span>',
            '            </label>',
            '            <span class="accent-txt">PRO ENTERPRISE</span>',
            '        </div>',
            '        <div id="mode-banner" class="mode-pill {{ \'pro-on\' if profile.mode == \'PRO\' else \'free-on\' }}">',
            '            {{ \'PRO ENTERPRISE ATIVO\' if profile.mode == \'PRO\' else \'MODO RESIDENCIAL GRATUITO\' }}',
            '        </div>',
            '    </div>',
            '</div>',
            '<div class="set-card">'
        ])
        html = html.replace(old_profile_card.group(0), new_profile_card)

    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print("✅ ui/templates/index.html atualizado com sucesso!")

def update_hud_js():
    path = "ui/static/js/hud.js"
    with open(path, "r", encoding="utf-8") as f:
        js = f.read()

    js = js.replace("NexGuard Pro 360°", "Quantum XDR Enterprise")
    js = js.replace("$NXG", "$QXDR")

    append_js = "\n".join([
        "",
        "// === QUANTUM XDR v5.0: TRANSPARENCIA, SIDEBAR PIN, CONTA PERSISTENTE & GRID 12 PALAVRAS ===",
        "let lastUnlockedSeed = '';",
        "function setGlassAlpha(alpha, persist = false) {",
        "    const clamped = Math.max(0.45, Math.min(0.96, Number(alpha)));",
        "    document.documentElement.style.setProperty('--glass-alpha', clamped.toFixed(2));",
        "    document.body.classList.toggle('glass-translucent', clamped < 0.85);",
        "    const slider = document.getElementById('top-alpha-slider');",
        "    if (slider) slider.value = Math.round(clamped * 100);",
        "    if (persist) { saveProfile({ transparency: clamped }); appendLog(`[VISUAL] Transparência ajustada para ${Math.round(clamped * 100)}% e salva.`); }",
        "}",
        "(function initSavedAlpha() { const s = document.getElementById('top-alpha-slider'); if (s) setGlassAlpha(Number(s.value) / 100, false); })();",
        "function togglePinSidebar() {",
        "    const layout = document.querySelector('.app-layout');",
        "    const btn = document.getElementById('pin-sidebar-btn');",
        "    if (!layout) return;",
        "    const pinned = layout.classList.toggle('sidebar-pinned');",
        "    if (btn) btn.innerText = pinned ? '📍' : '📌';",
        "    setTimeout(resizeCanvas, 300);",
        "}",
        "async function saveFullAccountSettings() {",
        "    const name = document.getElementById('set-name').value.trim() || 'Zael85';",
        "    const role = document.getElementById('set-role').value.trim() || 'Fundador & Admin';",
        "    const pin = document.getElementById('set-pin').value.trim();",
        "    const payload = { name, role };",
        "    if (pin) payload.pin = pin;",
        "    const res = await fetch('/api/profile', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload) });",
        "    const d = await res.json();",
        "    if (d.ok) {",
        "        document.getElementById('profile-name').innerText = name;",
        "        const rEl = document.getElementById('profile-role'); if (rEl) rEl.innerText = role;",
        "        document.getElementById('set-pin').value = '';",
        "        const msg = document.getElementById('account-save-msg');",
        "        if (msg) msg.innerText = pin ? '✅ Conta e nova Senha/PIN salvos permanentemente!' : '✅ Perfil salvo permanentemente!';",
        "        appendLog(`[CONTA] Configurações de ${name} salvas no cofre persistente.`);",
        "    }",
        "}",
        "function switchVaultSubtab(tab) {",
        "    const isCreate = tab === 'create';",
        "    document.getElementById('vpanel-create').style.display = isCreate ? 'flex' : 'none';",
        "    document.getElementById('vpanel-recover').style.display = isCreate ? 'none' : 'block';",
        "    document.getElementById('vtab-btn-create').classList.toggle('active', isCreate);",
        "    document.getElementById('vtab-btn-recover').classList.toggle('active', !isCreate);",
        "}",
        "function renderSeedGrid(seedPhrase) {",
        "    const wrap = document.getElementById('vault-seed-grid-wrap');",
        "    const grid = document.getElementById('vault-seed-grid');",
        "    if (!wrap || !grid) return;",
        "    if (!seedPhrase) { wrap.style.display = 'none'; lastUnlockedSeed = ''; return; }",
        "    lastUnlockedSeed = seedPhrase;",
        "    const words = seedPhrase.trim().split(/\\s+/);",
        "    grid.innerHTML = words.map((w, i) => `<div class='seed-word-card'><span>${String(i+1).padStart(2,'0')}</span><strong>${w}</strong></div>`).join('');",
        "    wrap.style.display = 'block';",
        "}",
        "function copySeedPhrase() { if (!lastUnlockedSeed) return; navigator.clipboard.writeText(lastUnlockedSeed); appendLog('[QUANTUM-VAULT] 12 palavras copiadas.'); }",
        "createNativeVault = async function() {",
        "    const password = document.getElementById('vault-pwd').value;",
        "    const res = await fetch('/api/vault/create', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({ password }) });",
        "    const d = await res.json(); const box = document.getElementById('vault-display');",
        "    if (d.ok) { box.innerText = `✅ CARTEIRA QUANTUM XDR CRIADA! Endereço: ${d.address} | ID: ${d.quantum_id}`; renderSeedGrid(d.seed_phrase); appendLog(`[QUANTUM-VAULT] Carteira criada: ${d.address}`); }",
        "    else { box.innerText = `❌ ${d.msg}`; renderSeedGrid(''); }",
        "};",
        "unlockNativeVault = async function() {",
        "    const password = document.getElementById('vault-pwd').value;",
        "    const res = await fetch('/api/vault/unlock', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({ password }) });",
        "    const d = await res.json(); const box = document.getElementById('vault-display');",
        "    if (d.ok) { box.innerText = `🔓 COFRE DESBLOQUEADO | Endereço: ${d.address} | ID: ${d.quantum_id || 'Q512'}`; renderSeedGrid(d.seed); }",
        "    else { box.innerText = d.msg; renderSeedGrid(''); }",
        "};",
        "recoverNativeVault = async function(saveToDisk = false) {",
        "    const seed = document.getElementById('vault-seed-input').value;",
        "    const password = document.getElementById('vault-recover-pwd').value || document.getElementById('vault-pwd').value;",
        "    const res = await fetch('/api/vault/recover', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({ seed, password, save: saveToDisk }) });",
        "    const d = await res.json(); const box = document.getElementById('vault-display');",
        "    if (d.ok) { const modo = d.saved ? 'SALVA NO COFRE LOCAL' : 'ABERTA EM RAM'; box.innerText = `✅ ${d.msg} (${modo}) | Endereço: ${d.address}`; renderSeedGrid(d.seed); document.getElementById('vault-seed-input').value = ''; }",
        "    else { box.innerText = `❌ ${d.msg}`; renderSeedGrid(''); }",
        "};",
        "lockNativeVault = function() {",
        "    document.getElementById('vault-pwd').value = ''; document.getElementById('vault-seed-input').value = '';",
        "    if (document.getElementById('vault-recover-pwd')) document.getElementById('vault-recover-pwd').value = '';",
        "    renderSeedGrid(''); refreshVaultStatus(); appendLog('[QUANTUM-VAULT] Sessão bloqueada e limpa.');",
        "};"
    ])

    if "QUANTUM XDR v5.0" not in js:
        js += append_js
        with open(path, "w", encoding="utf-8") as f:
            f.write(js)
    print("✅ ui/static/js/hud.js atualizado com sucesso!")

if __name__ == "__main__":
    print("🚀 Iniciando Upgrade Automático para QUANTUM XDR ($QXDR)...")
    make_backup()
    update_quantum_vault()
    update_app_py()
    update_css()
    update_html()
    update_hud_js()
    print("\n🎉 ATUALIZAÇÃO QUANTUM XDR CONCLUÍDA COM SUCESSO!")
