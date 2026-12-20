import os, re, shutil
from datetime import datetime

def run_v7_enterprise():
    print("🚀 Aplicando Upgrade Executivo QUANTUM XDR v7.0 Enterprise...")
    bdir = f"backup_v7_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    os.makedirs(bdir, exist_ok=True)
    for f in ["app.py", "ui/templates/index.html", "ui/static/css/style.css", "ui/static/js/hud.js"]:
        if os.path.exists(f):
            dst = os.path.join(bdir, f)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(f, dst)

    # 1. Backend: Salva brightness no perfil padrao
    with open("app.py", "r", encoding="utf-8") as f:
        app_code = f.read()
    app_code = app_code.replace('"transparency": 0.78,', '"transparency": 0.68, "brightness": 1.0,')
    with open("app.py", "w", encoding="utf-8") as f:
        f.write(app_code)

    # 2. CSS Executivo: Fundo em camadas para o efeito Vidro Translucido brilhar + Scrollbars elegantes
    with open("ui/static/css/style.css", "r", encoding="utf-8") as f:
        css = f.read()

    v7_css = "\n".join([
        "",
        "/* === QUANTUM XDR v7.0 ENTERPRISE: REAL GLASSMORPHISM, BRIGHTNESS & EXECUTIVE POLISH === */",
        "body {",
        "    background: radial-gradient(circle at 12% 18%, color-mix(in srgb, var(--accent) 18%, #040812) 0%, #03060d 48%, #010308 100%) !important;",
        "    background-attachment: fixed !important;",
        "    filter: brightness(var(--ui-brightness, 1));",
        "    transition: filter 0.2s ease;",
        "}",
        "body::before {",
        "    content: ''; position: fixed; inset: 0; pointer-events: none; z-index: 0;",
        "    background-image: linear-gradient(rgba(255,255,255,0.025) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.025) 1px, transparent 1px);",
        "    background-size: 42px 42px;",
        "}",
        ".glass-card {",
        "    background: rgba(9, 15, 28, var(--glass-alpha, 0.68)) !important;",
        "    backdrop-filter: blur(24px) saturate(165%) !important;",
        "    -webkit-backdrop-filter: blur(24px) saturate(165%) !important;",
        "    border: 1px solid color-mix(in srgb, var(--accent) 28%, rgba(255,255,255,0.12)) !important;",
        "    box-shadow: 0 12px 36px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;",
        "}",
        "/* Scrollbars finas estilo macOS / Linear */",
        "::-webkit-scrollbar { width: 6px; height: 6px; }",
        "::-webkit-scrollbar-track { background: rgba(0, 0, 0, 0.2); }",
        "::-webkit-scrollbar-thumb { background: color-mix(in srgb, var(--accent) 45%, #1e293b); border-radius: 10px; }",
        "::-webkit-scrollbar-thumb:hover { background: var(--accent); }",
        "/* Inputs e botoes com micro-interacao executiva */",
        ".btn-primary { box-shadow: 0 4px 16px color-mix(in srgb, var(--accent) 30%, transparent); transition: transform 0.15s ease, box-shadow 0.2s ease; }",
        ".btn-primary:hover { transform: translateY(-1px); box-shadow: 0 6px 22px color-mix(in srgb, var(--accent) 45%, transparent); }"
    ])
    if "QUANTUM XDR v7.0 ENTERPRISE" not in css:
        css += v7_css
        with open("ui/static/css/style.css", "w", encoding="utf-8") as f:
            f.write(css)

    # 3. HTML: Adiciona Slider Funcional de Vidro (35%-98%) + Slider de Brilho (75%-125%) nas Configuracoes
    with open("ui/templates/index.html", "r", encoding="utf-8") as f:
        html = f.read()

    html = html.replace("v6.0", "v7.0 ENTERPRISE")
    if 'id="ui-brightness-slider"' not in html:
        old_glass = re.search(r'<label class="lbl" style="margin-top:10px;">🪟 Efeito Translúcido[\s\S]*?</div>', html)
        new_controls = "\n".join([
            '<label class="lbl" style="margin-top:10px;">🪟 Modo Dark Translúcido (Efeito Vidro Real):</label>',
            '<div style="display:flex; align-items:center; gap:10px; margin:6px 0 8px;">',
            '    <input type="range" id="top-alpha-slider" style="flex:1; accent-color:var(--accent); cursor:pointer;" min="35" max="98" value="{{ ((profile.transparency or 0.68) * 100)|int }}" oninput="setGlassAlpha(this.value / 100, false)" onchange="setGlassAlpha(this.value / 100, true)">',
            '    <strong id="alpha-pct-label" class="accent-txt">{{ ((profile.transparency or 0.68) * 100)|int }}%</strong>',
            '</div>',
            '<label class="lbl">☀️ Brilho & Luminosidade do Painel:</label>',
            '<div style="display:flex; align-items:center; gap:10px; margin:6px 0 10px;">',
            '    <input type="range" id="ui-brightness-slider" style="flex:1; accent-color:var(--green); cursor:pointer;" min="75" max="125" value="{{ ((profile.brightness or 1.0) * 100)|int }}" oninput="setUiBrightness(this.value / 100, false)" onchange="setUiBrightness(this.value / 100, true)">',
            '    <strong id="bright-pct-label" class="green-txt">{{ ((profile.brightness or 1.0) * 100)|int }}%</strong>',
            '</div>'
        ])
        if old_glass:
            html = html.replace(old_glass.group(0), new_controls, 1)
        with open("ui/templates/index.html", "w", encoding="utf-8") as f:
            f.write(html)

    # 4. JS: Garante que o slider de Vidro e o de Brilho funcionem e salvem em tempo real
    with open("ui/static/js/hud.js", "r", encoding="utf-8") as f:
        js = f.read()

    if "V7 EXECUTIVE BRIGHTNESS & GLASS" not in js:
        v7_js = "\n".join([
            "",
            "// === V7 EXECUTIVE BRIGHTNESS & GLASS ===",
            "setGlassAlpha = function(alpha, persist = false) {",
            "    const clamped = Math.max(0.35, Math.min(0.98, Number(alpha)));",
            "    document.documentElement.style.setProperty('--glass-alpha', clamped.toFixed(2));",
            "    const lbl = document.getElementById('alpha-pct-label');",
            "    if (lbl) lbl.innerText = Math.round(clamped * 100) + '%';",
            "    if (persist) { saveProfile({ transparency: clamped }); appendLog(`[VISUAL] Opacidade de vidro salva em ${Math.round(clamped * 100)}%.`); }",
            "};",
            "function setUiBrightness(val, persist = false) {",
            "    const clamped = Math.max(0.75, Math.min(1.25, Number(val)));",
            "    document.documentElement.style.setProperty('--ui-brightness', clamped.toFixed(2));",
            "    const lbl = document.getElementById('bright-pct-label');",
            "    if (lbl) lbl.innerText = Math.round(clamped * 100) + '%';",
            "    if (persist) { saveProfile({ brightness: clamped }); appendLog(`[VISUAL] Brilho do painel salvo em ${Math.round(clamped * 100)}%.`); }",
            "}",
            "(function bootVisualPrefs() {",
            "    const a = document.getElementById('top-alpha-slider'); if (a) setGlassAlpha(Number(a.value) / 100, false);",
            "    const b = document.getElementById('ui-brightness-slider'); if (b) setUiBrightness(Number(b.value) / 100, false);",
            "})();"
        ])
        js += v7_js
        with open("ui/static/js/hud.js", "w", encoding="utf-8") as f:
            f.write(js)

    print("✅ QUANTUM XDR v7.0 Enterprise aplicado! Vidro Real (35%-98%) e Brilho (75%-125%) ativos.")

if __name__ == "__main__":
    run_v7_enterprise()
