import os

def apply_hypnotic_hud():
    print("✨ Aplicando Cockpit Hipnótico QUANTUM XDR (Bordas Orbitais + ECG Triplo + Radar Sonar)...")

    # 1. CSS: Bordas Orbitais Animadas, Brilho Sutil e Transições Suaves
    css_path = "ui/static/css/style.css"
    with open(css_path, "r", encoding="utf-8") as f:
        css = f.read()

    hypnotic_css = "\n".join([
        "",
        "/* === QUANTUM XDR HYPNOTIC HUD: ORBITAL BORDERS, SONAR & FLUID MOTION === */",
        "@property --border-angle { syntax: '<angle>'; inherits: true; initial-value: 0turn; }",
        "@keyframes spinBorder { to { --border-angle: 1turn; } }",
        "@keyframes radarSweep { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }",
        "@keyframes tabReveal { from { opacity: 0; transform: translateY(6px) scale(0.992); } to { opacity: 1; transform: translateY(0) scale(1); } }",
        ".tab-pane.active { animation: tabReveal 0.28s cubic-bezier(0.22, 1, 0.36, 1); }",
        ".hero-monitor, .starkey-hero {",
        "    --border-angle: 0turn;",
        "    border: 1.5px solid transparent !important;",
        "    background-image: linear-gradient(rgba(7, 13, 24, var(--glass-alpha, 0.72)), rgba(7, 13, 24, var(--glass-alpha, 0.72))),",
        "                      conic-gradient(from var(--border-angle), transparent 20%, var(--accent) 50%, var(--green) 65%, transparent 85%) !important;",
        "    background-origin: border-box !important;",
        "    background-clip: padding-box, border-box !important;",
        "    animation: spinBorder 6s linear infinite;",
        "}",
        ".v-card, .g-item, .set-card, .sk-row {",
        "    transition: transform 0.22s ease, border-color 0.25s ease, box-shadow 0.25s ease !important;",
        "}",
        ".v-card:hover, .g-item:hover, .set-card:hover {",
        "    transform: translateY(-2px);",
        "    border-color: var(--accent) !important;",
        "    box-shadow: 0 10px 28px color-mix(in srgb, var(--accent) 22%, rgba(0,0,0,0.6)) !important;",
        "}",
        ".mini-radar {",
        "    box-shadow: 0 0 28px color-mix(in srgb, var(--accent) 24%, transparent), inset 0 0 22px color-mix(in srgb, var(--green) 16%, transparent) !important;",
        "    border: 1.5px solid color-mix(in srgb, var(--accent) 55%, transparent) !important;",
        "}",
        ".mini-radar::before {",
        "    content: ''; position: absolute; inset: 18px; border-radius: 50%;",
        "    border: 1px dashed color-mix(in srgb, var(--accent) 35%, transparent);",
        "}",
        ".mini-radar::after {",
        "    content: ''; position: absolute; inset: 0; border-radius: 50%;",
        "    background: conic-gradient(from 0deg, color-mix(in srgb, var(--green) 42%, transparent) 0deg, transparent 75deg);",
        "    animation: radarSweep 3.2s linear infinite;",
        "    pointer-events: none;",
        "}"
    ])

    if "QUANTUM XDR HYPNOTIC HUD" not in css:
        css += hypnotic_css
        with open(css_path, "w", encoding="utf-8") as f:
            f.write(css)

    # 2. JS: ECG Neural Multi-Camadas + Espectro Quântico + Blips no Radar
    js_path = "ui/static/js/hud.js"
    with open(js_path, "r", encoding="utf-8") as f:
        js = f.read()

    if "HYPNOTIC TRIPLE ECG ENGINE" not in js:
        hypnotic_js = "\n".join([
            "",
            "// === HYPNOTIC TRIPLE ECG ENGINE & SPECTRUM ===",
            "let subWave = [], specPhase = 0;",
            "drawECG = function() {",
            "    if (!canvas) return;",
            "    if (!canvas.width) resizeCanvas();",
            "    const w = canvas.width, h = canvas.height, mid = h / 2;",
            "    ctx.clearRect(0, 0, w, h);",
            "    const accent = getComputedStyle(document.body).getPropertyValue('--accent').trim() || '#00f3ff';",
            "    const green = getComputedStyle(document.body).getPropertyValue('--green').trim() || '#00ff88';",
            "    // Grade holográfica",
            "    ctx.strokeStyle = 'rgba(255, 255, 255, 0.035)'; ctx.lineWidth = 1;",
            "    for (let x = 0; x < w; x += 32) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke(); }",
            "    for (let y = 0; y < h; y += 32) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }",
            "    // Espectro quântico na base",
            "    specPhase += 0.06;",
            "    const bars = 36, bw = w / bars;",
            "    for (let b = 0; b < bars; b++) {",
            "        const bh = (Math.sin(specPhase + b * 0.45) + 1.2) * (6 + currentCpu * 0.14);",
            "        ctx.fillStyle = accent + '22';",
            "        ctx.fillRect(b * bw + 2, h - bh, bw - 4, bh);",
            "    }",
            "    // Cálculo do pulso cardíaco + onda harmônica de rede",
            "    const bpmFactor = 0.9 + (currentCpu / 65);",
            "    phase = (phase + bpmFactor) % 90;",
            "    const amp = (h * 0.33) * (0.78 + (currentCpu / 150));",
            "    let yVal = mid;",
            "    if (phase >= 10 && phase < 18) yVal = mid - Math.sin(((phase - 10) / 8) * Math.PI) * (amp * 0.24);",
            "    else if (phase >= 24 && phase < 27) yVal = mid + ((phase - 24) / 3) * (amp * 0.26);",
            "    else if (phase >= 27 && phase < 31) yVal = mid + (amp * 0.26) - Math.sin(((phase - 27) / 4) * Math.PI) * (amp * 1.28);",
            "    else if (phase >= 31 && phase < 35) yVal = mid + Math.sin(((phase - 31) / 4) * Math.PI) * (amp * 0.46);",
            "    else if (phase >= 44 && phase < 56) yVal = mid - Math.sin(((phase - 44) / 12) * Math.PI) * (amp * 0.34);",
            "    else yVal = mid + Math.sin(phase * 0.4) * 1.4;",
            "    const yHarmonic = mid + Math.sin(specPhase * 1.8) * (amp * 0.28) + Math.cos(specPhase * 0.9) * 5;",
            "    ecgData.push(yVal); subWave.push(yHarmonic);",
            "    const maxPts = Math.floor(w / 1.5);",
            "    while (ecgData.length > maxPts) { ecgData.shift(); subWave.shift(); }",
            "    // Onda secundária (Telemetria Neural)",
            "    ctx.beginPath(); ctx.strokeStyle = accent + '55'; ctx.lineWidth = 1.4;",
            "    for (let i = 0; i < subWave.length; i++) { const px = i * 1.5; if (i === 0) ctx.moveTo(px, subWave[i]); else ctx.lineTo(px, subWave[i]); }",
            "    ctx.stroke();",
            "    // Onda principal com brilho neon",
            "    ctx.beginPath(); ctx.lineJoin = 'round'; ctx.lineCap = 'round';",
            "    ctx.strokeStyle = green; ctx.lineWidth = 2.4; ctx.shadowBlur = 14; ctx.shadowColor = green;",
            "    for (let i = 0; i < ecgData.length; i++) { const px = i * 1.5; if (i === 0) ctx.moveTo(px, ecgData[i]); else ctx.lineTo(px, ecgData[i]); }",
            "    ctx.stroke();",
            "    if (ecgData.length > 0) {",
            "        const lx = (ecgData.length - 1) * 1.5, ly = ecgData[ecgData.length - 1];",
            "        ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(lx, ly, 3.4, 0, Math.PI * 2); ctx.fill();",
            "    }",
            "    ctx.shadowBlur = 0;",
            "    requestAnimationFrame(drawECG);",
            "};"
        ])
        js += hypnotic_js
        with open(js_path, "w", encoding="utf-8") as f:
            f.write(js)

    print("✅ Cockpit Hipnótico aplicado! Rode o app para ver as bordas orbitais, ECG triplo e Radar Sonar.")

if __name__ == "__main__":
    apply_hypnotic_hud()
