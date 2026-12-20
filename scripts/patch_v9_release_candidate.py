import os, re, shutil
from datetime import datetime

def run_final_release_patch():
    print("🚀 Aplicando Patch Final Release Candidate (PIN Lock + Relatório Forense + Build Spec)...")

    # 1. HTML: Modal de Bloqueio por PIN (se ativado) + Botoes Exportar e Limpar nos Logs Forenses
    with open("ui/templates/index.html", "r", encoding="utf-8") as f:
        html = f.read()

    if 'id="pin-lock-screen"' not in html:
        pin_modal = "\n".join([
            '<body class="{{ \'pro-mode\' if profile.mode == \'PRO\' else \'free-mode\' }}" data-theme="{{ profile.theme or \'cyan\' }}">',
            '    {% if profile.pin_hash %}',
            '    <div id="pin-lock-screen" style="position:fixed;inset:0;z-index:9999;background:rgba(2,5,12,0.92);backdrop-filter:blur(26px);display:flex;align-items:center;justify-content:center;">',
            '        <div class="glass-card" style="width:360px;padding:28px;text-align:center;">',
            '            <div style="font-size:38px;margin-bottom:8px;">🛡️</div>',
            '            <h3 style="color:var(--accent);margin-bottom:4px;">QUANTUM XDR BLOQUEADO</h3>',
            '            <p style="font-size:12px;color:var(--muted);margin-bottom:14px;">Operador: <strong>{{ profile.name }}</strong> • Autenticação Obrigatória</p>',
            '            <input type="password" id="unlock-pin-input" placeholder="Digite sua Senha / PIN de acesso..." style="text-align:center;margin-bottom:10px;" onkeypress="if(event.key===\'Enter\') unlockAppSession()">',
            '            <button class="btn-primary" style="width:100%;" onclick="unlockAppSession()">🔓 Desbloquear Cockpit</button>',
            '            <div id="pin-lock-err" style="font-size:11px;color:var(--red);margin-top:8px;"></div>',
            '        </div>',
            '    </div>',
            '    {% endif %}'
        ])
        html = re.sub(r'<body[^>]*>', pin_modal, html, count=1)

    if 'onclick="exportForensicReport()"' not in html:
        html = html.replace(
            '<tbody id="logs-tbody"></tbody></table>',
            '<tbody id="logs-tbody"></tbody></table>\n                    <div style="display:flex;gap:8px;margin-top:10px;"><button class="btn-primary" onclick="exportForensicReport()">📥 Exportar Dossiê Forense (.TXT)</button><button class="btn-outline" onclick="clearForensicHistory()">🧹 Limpar Logs de Teste</button></div>'
        )

    with open("ui/templates/index.html", "w", encoding="utf-8") as f:
        f.write(html)

    # 2. JS: Funcoes de Desbloqueio PIN, Exportar Relatorio e Limpar Logs
    with open("ui/static/js/hud.js", "r", encoding="utf-8") as f:
        js = f.read()

    if "RELEASE CANDIDATE V9" not in js:
        v9_js = "\n".join([
            "",
            "// === RELEASE CANDIDATE V9: PIN LOCK & FORENSIC EXPORT ===",
            "async function unlockAppSession() {",
            "    const pin = document.getElementById('unlock-pin-input').value;",
            "    const res = await fetch('/api/profile/verify-pin', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({pin}) });",
            "    const d = await res.json();",
            "    if (d.ok) { const m = document.getElementById('pin-lock-screen'); if (m) m.style.display = 'none'; appendLog('[SEGURANÇA] Sessão desbloqueada com sucesso pelo operador.'); }",
            "    else { document.getElementById('pin-lock-err').innerText = '❌ Senha ou PIN incorreto.'; }",
            "}",
            "async function clearForensicHistory() {",
            "    const res = await fetch('/api/logs/clear', { method:'POST' });",
            "    const d = await res.json();",
            "    if (d.ok) { loadModules(); appendLog('[FORENSE] Histórico de testes limpo.'); }",
            "}",
            "async function exportForensicReport() {",
            "    const res = await fetch('/api/modules');",
            "    const data = await res.json();",
            "    const header = `QUANTUM XDR ($QXDR) - RELATÓRIO DE AUDITORIA FORENSE\\nGerado em: ${new Date().toLocaleString()}\\n====================================================================\\n\\n`;",
            "    const body = (data.logs || []).map(l => `[${l.time}] [${l.module}] (${l.severity}) ${l.message} -> ${l.action}`).join('\\n');",
            "    const blob = new Blob([header + body], { type: 'text/plain;charset=utf-8' });",
            "    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = `QuantumXDR_Forensic_${Date.now()}.txt`; a.click();",
            "    appendLog('[FORENSE] Dossiê forense exportado para o computador.');",
            "}"
        ])
        js += v9_js
        with open("ui/static/js/hud.js", "w", encoding="utf-8") as f:
            f.write(js)

    # 3. Cria Quantum_XDR.spec atualizado para empacotamento Windows/Linux
    spec_lines = [
        "# -*- mode: python ; coding: utf-8 -*-",
        "a = Analysis(",
        "    ['app.py'],",
        "    pathex=[],",
        "    binaries=[],",
        "    datas=[('ui', 'ui'), ('core', 'core')],",
        "    hiddenimports=['webview', 'psutil', 'flask', 'core.family_shield', 'core.quantum_vault'],",
        "    hookspath=[],",
        "    runtime_hooks=[],",
        "    excludes=[],",
        "    noarchive=False,",
        ")",
        "pyz = PYZ(a.pure)",
        "exe = EXE(",
        "    pyz, a.scripts, a.binaries, a.datas, [],",
        "    name='Quantum_XDR',",
        "    debug=False, strip=False, upx=True, console=False",
        ")"
    ]
    with open("Quantum_XDR.spec", "w", encoding="utf-8") as f:
        f.write("\n".join(spec_lines) + "\n")

    print("✅ PIN Lock, Exportação Forense e Quantum_XDR.spec prontos!")

if __name__ == "__main__":
    run_final_release_patch()

