import os, re, shutil
from datetime import datetime

def run_v8_ultimate():
    print("🚀 Iniciando Reforma Completa QUANTUM XDR v8.0 Ultimate...")
    bdir = f"backup_v8_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    os.makedirs(bdir, exist_ok=True)
    for f in ["ui/templates/index.html", "ui/static/css/style.css", "ui/static/js/hud.js"]:
        if os.path.exists(f):
            dst = os.path.join(bdir, f)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(f, dst)

    # 1. CSS: 8 Temas (Dark Full Black, Iron Man, Gold, Frost, etc.) + Starkey Wallet UI
    with open("ui/static/css/style.css", "r", encoding="utf-8") as f:
        css = f.read()

    v8_css = "\n".join([
        "",
        "/* === QUANTUM XDR v8.0 ULTIMATE: TEMAS EXECUTIVOS & STARKEY WALLET UI === */",
        "body[data-theme='oled'] {",
        "    --bg: #000000; --accent: #ffffff; --green: #00ff9d; --border: rgba(255, 255, 255, 0.16);",
        "    background: #000000 !important;",
        "}",
        "body[data-theme='oled'] .glass-card { background: rgba(5, 5, 7, var(--glass-alpha, 0.92)) !important; }",
        "body[data-theme='ironman'] {",
        "    --accent: #ffb703; --green: #00e5ff; --red: #ff2a2a; --border: rgba(255, 183, 3, 0.35);",
        "    background: radial-gradient(circle at 18% 20%, #3a0707 0%, #140303 52%, #050101 100%) !important;",
        "}",
        "body[data-theme='ironman'] .glass-card { background: rgba(24, 5, 5, var(--glass-alpha, 0.78)) !important; border-color: rgba(255, 183, 3, 0.35) !important; }",
        "body[data-theme='gold'] { --accent: #ffd166; --border: rgba(255, 209, 102, 0.32); }",
        "body[data-theme='frost'] { --accent: #7dd3fc; --green: #34d399; --border: rgba(125, 211, 252, 0.32); }",
        ".theme-grid-8 { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; margin: 8px 0 12px; }",
        ".btn-wallet-top {",
        "    display: inline-flex; align-items: center; gap: 6px; padding: 5px 12px; border-radius: 20px;",
        "    background: color-mix(in srgb, var(--accent) 15%, rgba(10,17,30,0.9));",
        "    border: 1px solid var(--accent); color: var(--accent); font-size: 11px; font-weight: 700;",
        "    cursor: pointer; transition: 0.2s;",
        "}",
        ".btn-wallet-top:hover { background: var(--accent); color: #050911; transform: translateY(-1px); }",
        "/* Starkey Wallet Style Hero & Asset Rows */",
        ".starkey-hero {",
        "    background: linear-gradient(135deg, color-mix(in srgb, var(--accent) 22%, #08101e) 0%, rgba(7, 13, 24, 0.95) 100%);",
        "    border: 1px solid color-mix(in srgb, var(--accent) 40%, transparent);",
        "    border-radius: 18px; padding: 16px 18px; margin-top: 10px;",
        "}",
        ".starkey-actions { display: flex; gap: 12px; margin: 14px 0 6px; }",
        ".sk-act-btn {",
        "    flex: 1; display: flex; flex-direction: column; align-items: center; gap: 5px;",
        "    background: rgba(255, 255, 255, 0.05); border: 1px solid var(--border); border-radius: 14px;",
        "    padding: 10px 6px; color: var(--text); font-size: 11.5px; font-weight: 600; cursor: pointer; transition: 0.2s;",
        "}",
        ".sk-act-btn:hover { border-color: var(--accent); background: color-mix(in srgb, var(--accent) 14%, transparent); transform: translateY(-2px); }",
        ".sk-act-ico { width: 32px; height: 32px; border-radius: 50%; background: color-mix(in srgb, var(--accent) 20%, #0b1322); color: var(--accent); display: flex; align-items: center; justify-content: center; font-size: 15px; }",
        ".starkey-list { display: flex; flex-direction: column; gap: 8px; margin-top: 12px; }",
        ".sk-row {",
        "    display: flex; justify-content: space-between; align-items: center; padding: 11px 14px;",
        "    background: rgba(6, 11, 20, 0.82); border: 1px solid rgba(255, 255, 255, 0.07); border-radius: 14px; transition: 0.18s;",
        "}",
        ".sk-row:hover { border-color: var(--accent); background: rgba(12, 20, 36, 0.92); }",
        ".sk-coin-badge { width: 34px; height: 34px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 12px; color: #040812; }"
    ])
    if "QUANTUM XDR v8.0 ULTIMATE" not in css:
        css += v8_css
        with open("ui/static/css/style.css", "w", encoding="utf-8") as f:
            f.write(css)

    # 2. HTML: Icone Wallet no Topo + 8 Temas (Dark Full & Homem de Ferro) + Layout Starkey
    with open("ui/templates/index.html", "r", encoding="utf-8") as f:
        html = f.read()

    # Adiciona botao rapido da Wallet no topo direito
    if 'id="top-wallet-btn"' not in html:
        html = html.replace(
            '<span class="meta-pill"><svg class="meta-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg> SO: <strong>{{ os_name.upper() }}</strong></span>',
            '<span class="meta-pill"><svg class="meta-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg> SO: <strong>{{ os_name.upper() }}</strong></span>\n                    <button id="top-wallet-btn" class="btn-wallet-top" onclick="openWalletShortcut()" data-tip="Abrir Quantum Wallet ($QXDR)">💳 <span id="top-wallet-label">Wallet</span></button>'
        )

    # Substitui os 4 temas antigos pelos 8 temas (incluindo Dark Full OLED e Iron Man)
    old_themes = re.search(r'<button class="theme-opt" style="border-color:#00f3ff[\s\S]*?Crimson Alert</button>\s*</div>', html)
    if old_themes:
        new_themes = "\n".join([
            '<div class="theme-grid-8">',
            '    <button class="theme-opt" style="border-color:#ffffff; color:#ffffff; background:#000" onclick="setTheme(\'oled\')">🌑 Dark Full Black</button>',
            '    <button class="theme-opt" style="border-color:#ffb703; color:#ffb703; background:rgba(180,20,20,0.2)" onclick="setTheme(\'ironman\')">🦾 Modo Homem de Ferro</button>',
            '    <button class="theme-opt" style="border-color:#00f3ff; color:#00f3ff" onclick="setTheme(\'cyan\')">💎 Quantum Cyan</button>',
            '    <button class="theme-opt" style="border-color:#00ff88; color:#00ff88" onclick="setTheme(\'emerald\')">🟢 Matrix Emerald</button>',
            '    <button class="theme-opt" style="border-color:#b829ff; color:#b829ff" onclick="setTheme(\'purple\')">🟣 Nebula Purple</button>',
            '    <button class="theme-opt" style="border-color:#ff3b5c; color:#ff3b5c" onclick="setTheme(\'crimson\')">🔴 Crimson Alert</button>',
            '    <button class="theme-opt" style="border-color:#ffd166; color:#ffd166" onclick="setTheme(\'gold\')">🟡 Solar Gold</button>',
            '    <button class="theme-opt" style="border-color:#7dd3fc; color:#7dd3fc" onclick="setTheme(\'frost\')">❄️ Arctic Frost</button>',
            '</div>'
        ])
        html = html.replace(old_themes.group(0), new_themes, 1)

    with open("ui/templates/index.html", "w", encoding="utf-8") as f:
        f.write(html)

    # 3. JS: Renderizacao estilo Starkey Wallet + Atalho do Topo
    with open("ui/static/js/hud.js", "r", encoding="utf-8") as f:
        js = f.read()

    if "STARKEY WALLET UI ENGINE" not in js:
        v8_js = "\n".join([
            "",
            "// === STARKEY WALLET UI ENGINE & TOP SHORTCUT ===",
            "function openWalletShortcut() {",
            "    const btn = document.querySelector(\"button[onclick*=\\\"tab-web3\\\"]\");",
            "    switchTab('tab-web3', btn);",
            "}",
            "renderWalletPortfolio = function(address) {",
            "    const wrap = document.getElementById('wallet-portfolio-wrap');",
            "    const grid = document.getElementById('wallet-assets-grid');",
            "    const topLbl = document.getElementById('top-wallet-label');",
            "    if (!wrap || !grid) return;",
            "    if (!address) {",
            "        wrap.style.display = 'none'; activeWalletAddr = '';",
            "        if (topLbl) topLbl.innerText = 'Wallet';",
            "        return;",
            "    }",
            "    activeWalletAddr = address;",
            "    if (topLbl) topLbl.innerText = address.slice(0, 7) + '...' + address.slice(-4);",
            "    const pts = document.getElementById('nxg-points') ? Number(document.getElementById('nxg-points').innerText) : 175;",
            "    const qxdrBal = Math.max(0, pts - (typeof spentQxdr !== 'undefined' ? spentQxdr : 0));",
            "    const assets = [",
            "        { sym: '$QXDR', name: 'Quantum Defense Token', bal: `${qxdrBal.toFixed(2)} QXDR`, usd: `$ ${(qxdrBal * 0.45).toFixed(2)}`, chg: '+6.4%', color: '#00ff9d' },",
            "        { sym: 'BRL', name: 'Real Brasileiro (PIX)', bal: 'R$ 0,00', usd: 'R$ 0,00', chg: '0.0%', color: '#38bdf8' },",
            "        { sym: 'USDT', name: 'Tether USD', bal: '0.00 USDT', usd: '$ 0.00', chg: '+0.01%', color: '#26a17b' },",
            "        { sym: 'BTC', name: 'Bitcoin', bal: '0.00000 BTC', usd: '$ 0.00', chg: '+2.1%', color: '#f7931a' },",
            "        { sym: 'ETH', name: 'Ethereum', bal: '0.0000 ETH', usd: '$ 0.00', chg: '+3.2%', color: '#627eea' },",
            "        { sym: 'SOL', name: 'Solana', bal: '0.000 SOL', usd: '$ 0.00', chg: '+5.8%', color: '#14f195' }",
            "    ];",
            "    grid.className = 'starkey-list';",
            "    grid.innerHTML = `<div class='starkey-hero'>` +",
            "        `<div style='display:flex;justify-content:space-between;align-items:center;'>` +",
        "        `<div><small style='color:var(--muted);font-size:10px;'>SALDO ESTIMADO MULTICHAIN</small><div style='font-size:24px;font-weight:800;color:var(--text);'>$ ${(qxdrBal * 0.45).toFixed(2)} <span style='font-size:11px;color:var(--green);'>USD</span></div></div>` +",
        "        `<span class='tag'>${address.slice(0,8)}...${address.slice(-4)}</span></div>` +",
        "        `<div class='starkey-actions'>` +",
        "        `<button class='sk-act-btn' onclick=\"toggleWalletAction('send')\"><span class='sk-act-ico'>📤</span>Enviar</button>` +",
        "        `<button class='sk-act-btn' onclick=\"toggleWalletAction('receive')\"><span class='sk-act-ico'>📥</span>Receber</button>` +",
        "        `<button class='sk-act-btn' onclick=\"toggleWalletAction('history')\"><span class='sk-act-ico'>📜</span>Extrato</button>` +",
        "        `<button class='sk-act-btn' onclick=\"copyWalletAddress()\"><span class='sk-act-ico'>📋</span>Copiar</button>` +",
        "        `</div></div>` +",
        "        assets.map(a => `<div class='sk-row'><div style='display:flex;align-items:center;gap:10px;'><div class='sk-coin-badge' style='background:${a.color}'>${a.sym.replace('$','').slice(0,3)}</div><div><strong>${a.sym}</strong><small style='display:block;color:var(--muted);font-size:10.5px;'>${a.name}</small></div></div><div style='text-align:right;'><strong style='font-family:Consolas,monospace;font-size:13px;'>${a.bal}</strong><small style='display:block;color:var(--green);font-size:10.5px;'>${a.usd} • ${a.chg}</small></div></div>`).join('');",
        "    wrap.style.display = 'block';",
        "};"
        ])
        js += v8_js
        with open("ui/static/js/hud.js", "w", encoding="utf-8") as f:
            f.write(js)

    print("✅ QUANTUM XDR v8.0 Ultimate aplicado (Dark Full Black, Homem de Ferro, Ícone Wallet no Topo & Starkey UI)!")

if __name__ == "__main__":
    run_v8_ultimate()
