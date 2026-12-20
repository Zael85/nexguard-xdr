def hide_seed_by_default():
    # 1. Ajusta index.html para ter sub-aba de Configuracoes da Carteira onde a Seed fica protegida
    html_path = "ui/templates/index.html"
    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()

    old_tabs = '<button id="vtab-btn-recover" class="v-subtab" onclick="switchVaultSubtab(\'recover\')">🔑 Abrir com 12 Palavras</button>\n    </div>'
    new_tabs = '\n'.join([
        '<button id="vtab-btn-recover" class="v-subtab" onclick="switchVaultSubtab(\'recover\')">🔑 Abrir com 12 Palavras</button>',
        '        <button id="vtab-btn-wconfig" class="v-subtab" onclick="switchVaultSubtab(\'wconfig\')">⚙️ Config. Carteira</button>',
        '    </div>',
        '    <div id="vpanel-wconfig" style="display:none; margin:8px 0; padding:10px; background:rgba(6,12,22,0.7); border:1px solid var(--border); border-radius:10px;">',
        '        <div style="display:flex; justify-content:space-between; align-items:center;">',
        '            <div><strong style="font-size:12px; color:var(--text);">🔐 Backup da Frase Semente (12 Palavras)</strong><small style="display:block; color:var(--muted); font-size:11px;">Mantida oculta por segurança contra captura de tela.</small></div>',
        '            <button id="btn-toggle-seed" class="btn-outline" style="font-size:11px;" onclick="toggleSeedVisibility()">👁️ Revelar 12 Palavras</button>',
        '        </div>',
        '    </div>'
    ])
    if old_tabs in html and 'id="vpanel-wconfig"' not in html:
        html = html.replace(old_tabs, new_tabs, 1)

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)

    # 2. Ajusta hud.js para manter o grid de 12 palavras oculto por padrao ate clicar em Revelar
    js_path = "ui/static/js/hud.js"
    with open(js_path, "r", encoding="utf-8") as f:
        js = f.read()

    privacy_js = "\n".join([
        "",
        "// === PRIVACIDADE DA SEED PHRASE (OCULTA POR PADRAO) ===",
        "let seedVisible = false;",
        "const _origSwitchVault = switchVaultSubtab;",
        "switchVaultSubtab = function(tab) {",
        "    document.getElementById('vpanel-create').style.display = (tab === 'create') ? 'flex' : 'none';",
        "    document.getElementById('vpanel-recover').style.display = (tab === 'recover') ? 'block' : 'none';",
        "    const wc = document.getElementById('vpanel-wconfig');",
        "    if (wc) wc.style.display = (tab === 'wconfig') ? 'block' : 'none';",
        "    document.getElementById('vtab-btn-create').classList.toggle('active', tab === 'create');",
        "    document.getElementById('vtab-btn-recover').classList.toggle('active', tab === 'recover');",
        "    const btnWc = document.getElementById('vtab-btn-wconfig');",
        "    if (btnWc) btnWc.classList.toggle('active', tab === 'wconfig');",
        "    if (tab !== 'wconfig') {",
        "        seedVisible = false;",
        "        const wrap = document.getElementById('vault-seed-grid-wrap');",
        "        if (wrap) wrap.style.display = 'none';",
        "        const b = document.getElementById('btn-toggle-seed');",
        "        if (b) b.innerText = '👁️ Revelar 12 Palavras';",
        "    }",
        "};",
        "renderSeedGrid = function(seedPhrase) {",
        "    const wrap = document.getElementById('vault-seed-grid-wrap');",
        "    const grid = document.getElementById('vault-seed-grid');",
        "    if (!wrap || !grid) return;",
        "    if (!seedPhrase) { wrap.style.display = 'none'; lastUnlockedSeed = ''; seedVisible = false; return; }",
        "    lastUnlockedSeed = seedPhrase;",
        "    const words = seedPhrase.trim().split(/\\s+/);",
        "    grid.innerHTML = words.map((w, i) => `<div class='seed-word-card'><span>${String(i+1).padStart(2,'0')}</span><strong>${w}</strong></div>`).join('');",
        "    wrap.style.display = seedVisible ? 'block' : 'none';",
        "};",
        "function toggleSeedVisibility() {",
        "    if (!lastUnlockedSeed) {",
        "        appendLog('[QUANTUM-VAULT] Abra ou desbloqueie sua carteira primeiro para visualizar a Seed.');",
        "        return;",
        "    }",
        "    seedVisible = !seedVisible;",
        "    const wrap = document.getElementById('vault-seed-grid-wrap');",
        "    const btn = document.getElementById('btn-toggle-seed');",
        "    if (wrap) wrap.style.display = seedVisible ? 'block' : 'none';",
        "    if (btn) btn.innerText = seedVisible ? '🙈 Ocultar 12 Palavras' : '👁️ Revelar 12 Palavras';",
        "}"
    ])
    if "PRIVACIDADE DA SEED PHRASE" not in js:
        js += privacy_js
        with open(js_path, "w", encoding="utf-8") as f:
            f.write(js)

    print("✅ Privacidade aplicada! As 12 palavras agora ficam ocultas em '⚙️ Config. Carteira'.")

if __name__ == "__main__":
    hide_seed_by_default()
