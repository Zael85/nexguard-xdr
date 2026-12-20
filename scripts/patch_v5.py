import os, re, shutil

os.makedirs("backup_v45", exist_ok=True)
for f in ["app.py", "ui/templates/index.html", "ui/static/css/style.css", "ui/static/js/hud.js"]:
    if os.path.exists(f):
        shutil.copy2(f, os.path.join("backup_v45", os.path.basename(f)))

with open("app.py", "r", encoding="utf-8") as f:
    app_code = f.read()

v5_backend = '''
try:
    from google import genai as google_genai
except Exception:
    google_genai = None

def get_gemini_key():
    cfg = get_alerts_cfg() if 'get_alerts_cfg' in globals() else {}
    return cfg.get("gemini_api_key", "") or os.environ.get("GEMINI_API_KEY", "")

def ask_gemini_gateway(user_msg):
    api_key = get_gemini_key().strip()
    if not api_key or not google_genai:
        return None
    try:
        procs = sorted([(p.info['name'], p.info['memory_percent'] or 0) for p in psutil.process_iter(['name', 'memory_percent'])], key=lambda x: x[1], reverse=True)[:3]
        top3 = ", ".join([f"{n} ({m:.1f}%)" for n, m in procs])
        ctx = f"Host: {socket.gethostname()} | CPU: {psutil.cpu_percent()}% ({get_cpu_temp()}°C) | RAM: {psutil.virtual_memory().percent}% | Top: {top3}"
        client = google_genai.Client(api_key=api_key)
        prompt = f"Você é o Sentinela NexGuard IA, especialista em cibersegurança SOC e Web3. Responda em PT-BR em até 4 linhas.\\nContexto: {ctx}\\nPergunta: {user_msg}"
        return client.models.generate_content(model="gemini-2.5-flash", contents=prompt).text.strip()
    except Exception:
        return None

@app.route('/api/onchain/scan', methods=['POST'])
def onchain_scan():
    data = request.json or {}
    addr = data.get("address", "").strip()
    chain_id = str(data.get("chain_id", "1")).strip()
    if not re.match(r"^0x[a-fA-F0-9]{40}$", addr):
        return jsonify({"ok": False, "msg": "Endereço inválido. Use formato 0x... (42 caracteres)."})
    risk_score, flags, entity = 0, [], "Carteira / Contrato EVM"
    try:
        req = urllib.request.Request(f"https://gopluslabs.io{addr}?chain_id={chain_id}", headers={"User-Agent": "NexGuard/5.0"})
        res_addr = json.loads(urllib.request.urlopen(req, timeout=6).read().decode()).get("result", {})
        for k, (lbl, pts) in {"phishing_activities": ("Phishing Detectado", 85), "stealing_attack": ("Wallet Drainer / Roubo", 95), "cybercrime": ("Cibercrime Reportado", 90), "sanctioned": ("Blacklist OFAC", 100)}.items():
            if str(res_addr.get(k, "0")) == "1":
                risk_score = max(risk_score, pts)
                flags.append(f"🚨 {lbl}")
    except Exception:
        flags.append("⚠️ Consulta parcial de reputação.")
    try:
        req_t = urllib.request.Request(f"https://gopluslabs.io{chain_id}?contract_addresses={addr.lower()}", headers={"User-Agent": "NexGuard/5.0"})
        tok = json.loads(urllib.request.urlopen(req_t, timeout=6).read().decode()).get("result", {}).get(addr.lower(), {})
        if tok:
            entity = f"Token ({tok.get('token_name','Token')} / {tok.get('token_symbol','')})"
            if str(tok.get("is_honeypot", "0")) == "1":
                risk_score = 100
                flags.append("🍯 HONEYPOT: Compra liberada, venda bloqueada!")
            if str(tok.get("is_mintable", "0")) == "1":
                risk_score = max(risk_score, 55)
                flags.append("⚠️ Contrato Mintável (risco de inflação)")
    except Exception:
        pass
    if not flags:
        flags.append("✅ Sem registros de phishing, drainer ou honeypot.")
    level = "CRÍTICO (ALTO RISCO)" if risk_score >= 70 else ("ATENÇÃO" if risk_score >= 35 else "SEGURO")
    log_forensic("ON-CHAIN", "ALTO" if risk_score >= 70 else "INFO", f"Auditoria On-Chain {addr[:10]}... -> {level}", "AUDITADO")
    return jsonify({"ok": True, "entity": entity, "risk_score": risk_score, "level": level, "flags": flags})

@app.route('/api/lan/devices')
def lan_devices():
    devices = []
    try:
        out = subprocess.check_output(["arp", "-a"], creationflags=0x08000000).decode("cp850", errors="ignore")
        for line in out.splitlines():
            m = re.search(r"(\d+\.\d+\.\d+\.\d+)\s+([0-9a-fA-F-]{17})\s+(\w+)", line)
            if m and not m.group(1).endswith(".255"):
                devices.append({"ip": m.group(1), "mac": m.group(2).upper(), "type": m.group(3).upper()})
    except Exception:
        pass
    return jsonify({"devices": devices})

@app.route('/api/osint/check', methods=['POST'])
def osint_check():
    target = (request.json or {}).get("target", "").strip()
    if not target:
        return jsonify({"ok": False, "msg": "Digite um número de telefone (+55...) ou link suspeito."})
    if target.startswith("http") or "." in target and not target.replace("+","").isdigit():
        risk = 75 if any(w in target.lower() for w in [".xyz", ".top", ".click", "pix-", "resgate", "atualiza", "login-", "bit.ly"]) else 15
        status = "🚨 LINK SUSPEITO DE PHISHING" if risk >= 50 else "✅ DOMÍNIO SEM PADRÃO MALICIOSO ÓBVIO"
        return jsonify({"ok": True, "summary": f"{status} | Alvo: {target[:45]} | Risco: {risk}/100"})
    digits = re.sub(r"\D", "", target)
    ddd_map = {"11": "SP (Capital)", "21": "RJ", "31": "MG", "41": "PR", "51": "RS", "61": "DF", "71": "BA", "81": "PE", "85": "CE"}
    ddd = digits[2:4] if digits.startswith("55") and len(digits) >= 12 else (digits[:2] if len(digits) >= 10 else "??")
    reg = ddd_map.get(ddd, f"DDD {ddd}")
    voip = "⚠️ Possível Linha Virtual / VoIP (atenção a golpes)" if (len(digits) >= 11 and digits[-9] not in ["9", "8", "7"]) else "📱 Linha Móvel Padrão"
    return jsonify({"ok": True, "summary": f"🔎 OSINT Telefone: Região {reg} | {voip} | DDI: {'Brasil (+55)' if digits.startswith('55') else 'Internacional/Local'}"})
'''

if "onchain_scan" not in app_code:
    app_code = app_code.replace("class WindowAPI:", v5_backend + "\nclass WindowAPI:")
    app_code = app_code.replace("    else:\n        reply = (", "    else:\n        ai_reply = ask_gemini_gateway(msg)\n        if ai_reply:\n            return jsonify({'reply': f'✨ **Gemini Sentinel:** {ai_reply}', 'action': None})\n        reply = (", 1)

with open("app.py", "w", encoding="utf-8") as f:
    f.write(app_code)

with open("ui/templates/index.html", "r", encoding="utf-8") as f:
    html = f.read()

onchain_ui = '''<div class="about-quantum" style="margin-bottom:14px;">
                        <div class="box-head" style="margin-bottom:6px;">
                            <div><span class="about-badge">🕵️ INTELIGÊNCIA ON-CHAIN • ANTI-PHISHING & HONEYPOT</span><h3>🔍 Radar Forense On-Chain (Endereços & Tokens)</h3></div>
                            <span class="tag">GOPLUS INTEL</span>
                        </div>
                        <div class="form-row" style="margin:8px 0;">
                            <select id="oc-chain" style="max-width:165px;"><option value="1">Ethereum</option><option value="56">BNB Chain</option><option value="137">Polygon</option><option value="8453">Base</option></select>
                            <input type="text" id="oc-addr" placeholder="Cole endereço 0x... ou contrato de token">
                            <button class="btn-primary" onclick="runOnChainScan()">🛡️ Auditar Risco</button>
                        </div>
                        <div id="onchain-result" class="console-box" style="margin:0;">Aguardando endereço 0x... para rastreamento on-chain.</div>
                    </div>
                    <p class="sub-info">Conecte apenas seu endereço público.'''

if "oc-addr" not in html:
    html = html.replace('<p class="sub-info">Conecte apenas seu endereço público.', onchain_ui, 1)

lan_osint_ui = '''<h3>🛡️ Conexões Ativas & Portas Críticas</h3><button class="btn-outline" onclick="loadModules()">🔍 Atualizar</button></div>
                    <div class="settings-grid" style="margin-bottom:12px;">
                        <div class="set-card">
                            <div class="box-head"><h4>📡 Ativos na Rede Local (LAN / Wi-Fi)</h4><button class="btn-outline" onclick="scanLanDevices()">🔄 Varrer Rede</button></div>
                            <div id="lan-list" class="console-box" style="margin:0;max-height:110px;overflow-y:auto;">Clique em Varrer Rede para listar dispositivos conectados ao roteador.</div>
                        </div>
                        <div class="set-card">
                            <h4>🕵️ Verificador OSINT (Número Suspeito ou Link)</h4>
                            <div class="form-row" style="margin:4px 0;"><input type="text" id="osint-input" placeholder="+55 11 99999-9999 ou link suspeito..."><button class="btn-primary" onclick="runOsintCheck()">Verificar</button></div>
                            <div id="osint-result" class="console-box" style="margin:0;">Cole um telefone ou URL para checar risco.</div>
                        </div>
                    </div>'''

if "osint-input" not in html:
    html = html.replace('<h3>🛡️ Conexões Ativas & Portas Críticas</h3><button class="btn-outline" onclick="loadModules()">🔍 Atualizar</button></div>', lan_osint_ui, 1)

if "cfg-gemini" not in html and 'id="cfg-discord"' in html:
    html = html.replace('<input type="text" id="cfg-discord" placeholder="https://discord.com...">', '<input type="text" id="cfg-discord" placeholder="https://discord.com..."><label class="lbl">✨ Chave API Google Gemini (AI Gateway):</label><input type="password" id="cfg-gemini" placeholder="AIzaSy... (Opcional)">', 1)

with open("ui/templates/index.html", "w", encoding="utf-8") as f:
    f.write(html)

with open("ui/static/css/style.css", "r", encoding="utf-8") as f:
    css = f.read()

polish_css = '''
body {
    background-color: #04070d !important;
    background-image: radial-gradient(circle at 20% 20%, rgba(0,255,157,0.08) 0%, transparent 45%), linear-gradient(rgba(0,255,157,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(0,255,157,0.03) 1px, transparent 1px) !important;
    background-size: 100% 100%, 34px 34px, 34px 34px !important;
}
.glass-card, .stealth-cut { border-radius: 2px !important; clip-path: polygon(0 11px, 11px 0, calc(100% - 11px) 0, 100% 11px, 100% calc(100% - 11px), calc(100% - 11px) 100%, 11px 100%, 0 calc(100% - 11px)) !important; background: rgba(6,13,22,0.42) !important; backdrop-filter: blur(18px) !important; }
.globe-grid { animation: globeSpin 18s linear infinite; }
@keyframes globeSpin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
'''
if "globeSpin" not in css:
    css += "\n" + polish_css
with open("ui/static/css/style.css", "w", encoding="utf-8") as f:
    f.write(css)

with open("ui/static/js/hud.js", "r", encoding="utf-8") as f:
    js = f.read()

v5_js = '''
async function runOnChainScan() {
    const address = document.getElementById('oc-addr').value.trim();
    const chain_id = document.getElementById('oc-chain').value;
    const box = document.getElementById('onchain-result');
    box.innerText = '⏳ Auditando endereço/contrato na blockchain...';
    const res = await fetch('/api/onchain/scan', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ address, chain_id }) });
    const d = await res.json();
    box.innerText = d.ok ? `🔎 ${d.entity} | RISCO: ${d.risk_score}/100 (${d.level})\\n${d.flags.join(' • ')}` : `❌ ${d.msg}`;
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
'''
if "runOnChainScan" not in js:
    js += "\n" + v5_js
with open("ui/static/js/hud.js", "w", encoding="utf-8") as f:
    f.write(js)

print("✅ NEXGUARD v5.0 APLICADO COM SUCESSO!")
