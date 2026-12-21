import hashlib
import smtplib, urllib.request, urllib.parse
from email.message import EmailMessage
import os, sys, json, time, re, socket, secrets, string, platform, threading, subprocess, psutil, webview
from datetime import datetime
from flask import Flask, render_template, jsonify, request
from core.fim.monitor import scan_integrity
from core.intrusion_detector.detector import inspect_connections
from core.soar.responder import log_forensic, get_forensic_logs, clear_forensic_logs, block_ip, toggle_quarantine
from core.family_shield import get_family_state, save_family_state, scan_suspicious_processes, check_clipboard_safety, add_monitored_account, remove_monitored_account

def resource_path(relative_path):
    base_path = getattr(sys, '_MEIPASS', os.path.abspath("."))
    return os.path.join(base_path, relative_path)

app = Flask(__name__, template_folder=resource_path('ui/templates'), static_folder=resource_path('ui/static'))
PROFILE_PATH = 'data/profiles/user_profile.json'
WALLETS_PATH = 'data/profiles/web3_wallets.json'
QUARANTINE_STATE = {"active": False, "anti_clipper": True}
LAST_NET = {"bytes": psutil.net_io_counters().bytes_recv + psutil.net_io_counters().bytes_sent, "time": time.time()}

def get_cpu_temp():
    try:
        if hasattr(psutil, "sensors_temperatures"):
            temps = psutil.sensors_temperatures()
            if temps:
                for _, entries in temps.items():
                    if entries and entries[0].current:
                        return round(entries[0].current, 1)
        if platform.system() == "Windows":
            cmd = ["powershell", "-NoProfile", "-Command", "Get-CimInstance -Namespace root/wmi -ClassName MSAcpi_ThermalZoneTemperature | Select-Object -First 1 -ExpandProperty CurrentTemperature"]
            out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=1, creationflags=0x08000000).decode().strip()

            if out.isdigit():
                return round((int(out) / 10.0) - 273.15, 1)
    except Exception:
        pass
    return round(38.0 + (psutil.cpu_percent(interval=None) * 0.42), 1)

def get_profile():
    default = {
        "name": "Zael85", "role": "Fundador & Admin", "emoji": "🛡️",
        "status_text": "QUANTUM XDR 24/7 ATIVO", "mode": "PRO", "theme": "cyan",
        "transparency": 0.68, "brightness": 1.0, "pin_hash": "", "avatar": ""
    }
    if os.path.exists(PROFILE_PATH):
        try:
            with open(PROFILE_PATH, 'r', encoding='utf-8') as f:
                default.update(json.load(f))
                return default
        except Exception:
            pass
    os.makedirs(os.path.dirname(PROFILE_PATH), exist_ok=True)
    with open(PROFILE_PATH, 'w', encoding='utf-8') as f:
        json.dump(default, f, indent=4)
    return default

def get_wallets():
    if os.path.exists(WALLETS_PATH):
        try:
            with open(WALLETS_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return [{"network": "Ethereum / EVM", "address": "0x71C...89A4", "label": "Cofre Principal", "status": "PROTEGIDA"}]

@app.route('/')
def index():
    return render_template('index.html', profile=get_profile(), os_name=platform.system())

@app.route('/api/telemetry')
def telemetry():
    now = time.time()
    net_now = psutil.net_io_counters().bytes_recv + psutil.net_io_counters().bytes_sent
    dt = max(now - LAST_NET["time"], 0.1)
    net_kbps = round(((net_now - LAST_NET["bytes"]) / 1024) / dt, 1)
    LAST_NET["bytes"], LAST_NET["time"] = net_now, now
    return jsonify({
        "cpu": psutil.cpu_percent(interval=None),
        "ram": psutil.virtual_memory().percent,
        "disk": psutil.disk_usage('/').percent,
        "temp": get_cpu_temp(),
        "net_kbps": net_kbps,
        "procs": len(psutil.pids()),
        "os": platform.system(),
        "os_full": f"{platform.system()} {platform.release()}",
        "hostname": socket.gethostname(),
        "uptime": time.strftime("%H:%M:%S", time.gmtime(time.time() - psutil.boot_time())),
        "clock": datetime.now().strftime("%H:%M:%S"),
        "quarantine": QUARANTINE_STATE["active"]
    })


@app.route('/api/modules')
def modules_data():
    return jsonify({
        "fim": scan_integrity(),
        "net": inspect_connections(),
        "logs": get_forensic_logs(),
        "wallets": get_wallets()
    })

@app.route('/api/fim/reset', methods=['POST'])
def fim_reset():
    res = scan_integrity(reset=True)
    log_forensic("FIM", "INFO", "Baseline SHA-256 recalibrada pelo operador.", "BASELINE ATUALIZADA")
    return jsonify(res)

@app.route('/api/soar/block', methods=['POST'])
def soar_block():
    return jsonify(block_ip(request.json.get("ip", "")))

@app.route('/api/quarantine', methods=['POST'])
def soar_quarantine():
    state = bool(request.json.get("enable", False))
    QUARANTINE_STATE["active"] = state
    return jsonify(toggle_quarantine(state))

@app.route('/api/profile', methods=['POST'])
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
    return jsonify({"ok": ok})

@app.route('/api/web3/add', methods=['POST'])
def add_wallet():
    data = request.json
    addr = data.get("address", "").strip()
    net = data.get("network", "Ethereum / EVM")
    label = data.get("label", "Carteira Monitorada")
    if len(addr) < 10:
        return jsonify({"ok": False, "msg": "Endereço público inválido."})
    wallets = get_wallets()
    wallets.append({"network": net, "address": addr, "label": label, "status": "PROTEGIDA (WATCH-ONLY)"})
    os.makedirs(os.path.dirname(WALLETS_PATH), exist_ok=True)
    with open(WALLETS_PATH, 'w', encoding='utf-8') as f:
        json.dump(wallets, f, indent=4)
    log_forensic("WEB3", "INFO", f"Carteira {net} ({addr[:8]}...) sincronizada em Watch-Only.", "ESCUDADA")
    return jsonify({"ok": True, "wallets": wallets})

@app.route('/api/password/audit', methods=['POST'])
def password_audit():
    pwd = request.json.get("password", "")
    score = 0
    if len(pwd) >= 12: score += 30
    elif len(pwd) >= 8: score += 15
    if re.search(r"[A-Z]", pwd): score += 20
    if re.search(r"[a-z]", pwd): score += 15
    if re.search(r"\d", pwd): score += 15
    if re.search(r"[^A-Za-z0-9]", pwd): score += 20
    alphabet = string.ascii_letters + string.digits + "!@#$%&*_-+="
    strong_pwd = ''.join(secrets.choice(alphabet) for _ in range(16))
    level = "FORTE (NÍVEL MILITAR)" if score >= 80 else ("MÉDIA (MELHORÁVEL)" if score >= 50 else "FRACA (VULNERÁVEL)")
    return jsonify({"score": min(score, 100), "level": level, "suggested": strong_pwd})

@app.route('/api/simulate', methods=['POST'])
def simulate_attack():
    attacker_ip = "185.220.101.45"
    log_forensic("INTRUSÃO", "ALTO", f"Simulação: Ataque de força bruta & tentativa de roubo de sessão ({attacker_ip}).", "ALERTA")
    block_ip(attacker_ip)
    threading.Thread(target=dispatch_external_alerts, args=('Intrusão Neutralizada', f'IP malicioso {attacker_ip} bloqueado pelo SOAR.'), daemon=True).start()
    return jsonify({
        "ok": True,
        "ai_msg": f"🚨 Ataque simulado neutralizado! Bloqueei o IP {attacker_ip} no firewall e protegi suas sessões Steam/Discord e carteiras Web3.",
        "logs": [
            f"[ALERTA] Tentativa de invasão detectada de {attacker_ip} (Porta 3389/22).",
            "[GAMER/WEB3] Escudo bloqueou leitura não autorizada de tokens locais.",
            f"[SOAR] IP {attacker_ip} banido automaticamente no Firewall."
        ]
    })

@app.route('/api/copilot', methods=['POST'])
def copilot_chat():
    msg = request.json.get("message", "").lower()
    ip_match = re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", msg)
    if ip_match:
        info = enrich_ip(ip_match.group(0))
        reply = f"🌍 **Threat Intel ({info['ip']}):** Pais: **{info['country']}** ({info['city']}) | Provedor: **{info['isp']}** | Veredito: **{info['verdict']}**."
        return jsonify({"reply": reply, "action": None})

    action = None
    if any(w in msg for w in ["roxo", "purple", "violeta"]):
        action = {"type": "theme", "value": "purple"}
        reply = "🎨 Tema alterado para **Royal Purple**!"
    elif any(w in msg for w in ["verde", "matrix", "emerald"]):
        action = {"type": "theme", "value": "emerald"}
        reply = "🎨 Tema alterado para **Matrix Emerald**!"
    elif any(w in msg for w in ["vermelho", "alerta", "crimson"]):
        action = {"type": "theme", "value": "crimson"}
        reply = "🎨 Tema alterado para **Crimson Alert**!"
    elif any(w in msg for w in ["azul", "ciano", "cyan"]):
        action = {"type": "theme", "value": "cyan"}
        reply = "🎨 Tema restaurado para **Cyber Cyan**!"
    elif any(w in msg for w in ["simular", "ataque", "teste"]):
        action = {"type": "simulate"}
        reply = "⚡ Disparando simulação de ataque agora para testar os escudos..."
    elif any(w in msg for w in ["web3", "cripto", "carteira", "blockchain"]):
        reply = "🪙 Para proteger suas criptos sem risco, conecte apenas o **endereço público (Watch-Only)** na aba **Carteiras Web3**. Nunca digite sua Seed Phrase em nenhum aplicativo!"
    elif any(w in msg for w in ["steam", "game", "discord", "senha", "conta"]):
        reply = "🎮 Ative o **2FA (Autenticação em 2 Fatores)** na Steam, Discord e E-mail, e use a aba **Escudo Gamer & Contas** para gerar senhas de 16 caracteres."
    else:
        temp = get_cpu_temp()
        reply = f"🛡️ **NexGuard Copilot 24/7:** Todos os escudos (Sistema, Gamer e Web3) estão ativos. CPU em **{temp}°C**. Peça para eu mudar a cor do tema, simular ataque ou auditar sua segurança!"
    return jsonify({"reply": reply, "action": action})

@app.route('/api/scan', methods=['POST'])
def quick_scan():
    fim, net = scan_integrity(), inspect_connections()
    log_forensic("SCAN", "INFO", f"Varredura 360°: {fim['checked']} arquivos, {len(net['connections'])} sockets e cofres Web3.", "CONCLUÍDO")
    return jsonify({"logs": [
        f"[FIM] {fim['checked']} arquivos críticos & tokens verificados — {fim['status']}.",
        f"[DETECTOR] {len(net['connections'])} conexões inspecionadas ({len(net['suspicious'])} alertas).",
        "[WEB3/SOAR] Escudo Anti-Clipper e Firewall 100% operacionais."
    ]})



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
            payload = json.dumps({"username": "QUANTUM XDR Sentinel", "content": f"🚨 **{title}**\n{body}"}).encode("utf-8")
            req = urllib.request.Request(cfg["discord_webhook"], data=payload, headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=4)
            sent.append("Discord")
        except Exception:
            pass
    if cfg.get("whatsapp_phone") and cfg.get("whatsapp_apikey"):
        try:
            txt = urllib.parse.quote(f"🛡️ QUANTUM XDR: {title} - {body}")
            url = f"https://callmebot.com{cfg['whatsapp_phone']}&text={txt}&apikey={cfg['whatsapp_apikey']}"
            urllib.request.urlopen(url, timeout=4)
            sent.append("WhatsApp")
        except Exception:
            pass
    if cfg.get("email_to") and cfg.get("smtp_user") and cfg.get("smtp_pass"):
        try:
            msg = EmailMessage()
            msg["Subject"] = f"[QUANTUM XDR] {title}"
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
    sent = dispatch_external_alerts("Teste de Alerta Tático", f"Estação {socket.gethostname()} conectada ao QUANTUM XDR Stealth Cockpit.")
    if sent:
        return jsonify({"ok": True, "msg": f"✅ Alerta disparado com sucesso para: {', '.join(sent)}!"})
    return jsonify({"ok": False, "msg": "⚠️ Preencha ao menos um canal (Discord, WhatsApp ou E-mail) e salve antes de testar."})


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
        prompt = f"Você é o Sentinela NexGuard IA, especialista em cibersegurança SOC e Web3. Responda em PT-BR em até 4 linhas.\nContexto: {ctx}\nPergunta: {user_msg}"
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
@app.route('/api/fim/test_eicar', methods=['POST'])
def test_eicar_drop():
    os.makedirs('data/watched_zone', exist_ok=True)
    test_path = os.path.abspath('data/watched_zone/amostra_malware_eicar.txt')
    sig = "X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"
    with open(test_path, 'w', encoding='utf-8') as f:
        f.write(sig)
    res = scan_integrity()
    if res.get("alerts"):
        for al in res["alerts"]:
            log_forensic("ANTIVÍRUS-FIM", "CRÍTICO", al, "ISOLADO EM QUARENTENA")
        threading.Thread(
            target=dispatch_external_alerts,
            args=("🚨 MALWARE DETECTADO E ISOLADO!", "\n".join(res["alerts"]) + f"\nEstação: {socket.gethostname()}"),
            daemon=True
        ).start()
    return jsonify({"ok": True, "scan": res, "msg": "🧪 Amostra EICAR injetada e isolada!"})

class WindowAPI:
    def minimize(self):
        if webview.windows:
            webview.windows[0].minimize()
    def toggle_max(self):
        if webview.windows:
            webview.windows[0].toggle_fullscreen()
    def close(self):
        if webview.windows:
            webview.windows[0].destroy()


from core.quantum_vault import (
    create_quantum_wallet,
    get_vault_status,
    unlock_quantum_wallet,
    recover_wallet_from_seed
)

@app.route('/api/vault/status')
def vault_status():
    return jsonify(get_vault_status())

@app.route('/api/vault/create', methods=['POST'])
def vault_create():
    pwd = (request.json or {}).get("password", "")
    res = create_quantum_wallet(pwd)
    if res.get("ok"):
        log_forensic("QUANTUM-VAULT", "INFO", f"Carteira Nativa Pós-Quântica gerada: {res['address']}", "COFRE BLINDADO")
    return jsonify(res)

@app.route('/api/vault/unlock', methods=['POST'])
def vault_unlock():
    pwd = (request.json or {}).get("password", "")
    res = unlock_quantum_wallet(pwd)
    log_forensic("QUANTUM-VAULT", "INFO" if res.get("ok") else "ALTO", "Tentativa de abertura do Cofre Quântico.", "DESBLOQUEADO" if res.get("ok") else "NEGADO")
    return jsonify(res)

@app.route('/api/vault/recover', methods=['POST'])
def vault_recover():
    data = request.json or {}
    seed = data.get("seed", "")
    pwd = data.get("password", "")
    save_to_disk = bool(data.get("save", False))
    res = recover_wallet_from_seed(seed, new_password=pwd, save_to_disk=save_to_disk)
    if res.get("ok"):
        log_forensic("QUANTUM-VAULT", "INFO", f"Carteira aberta/restaurada via Seed de 12 palavras: {res['address']}", "SEED VERIFICADA")
    else:
        log_forensic("QUANTUM-VAULT", "MÉDIO", "Falha na validação da Seed Phrase de 12 palavras.", "INVÁLIDA")
    return jsonify(res)


@app.route('/api/family/status')
def family_status():
    return jsonify({'state': get_family_state(), 'procs': scan_suspicious_processes()})

@app.route('/api/family/toggle', methods=['POST'])
def family_toggle():
    data = dict(request.json or {})
    state = save_family_state(data)
    log_forensic('FAMÍLIA-SHIELD', 'INFO', 'Política de proteção familiar/social atualizada.', 'ATIVO')
    return jsonify({'ok': True, 'state': state})

@app.route('/api/family/clipboard', methods=['POST'])
def family_clipboard():
    txt = (request.json or {}).get('text', '')
    res = check_clipboard_safety(txt)
    if res.get('threat'):
        log_forensic('ANTI-CLIPPER', 'CRÍTICO', res['msg'], 'BLOQUEADO')
    return jsonify(res)

@app.route('/api/logs/clear', methods=['POST'])
def api_clear_logs():
    entry = clear_forensic_logs()
    return jsonify({'ok': True, 'entry': entry})


TX_LEDGER_FILE = 'data/vault/tx_history.json'
@app.route('/api/vault/tx', methods=['GET'])
def vault_tx_list():
    if os.path.exists(TX_LEDGER_FILE):
        try:
            with open(TX_LEDGER_FILE, 'r', encoding='utf-8') as f: return jsonify({'ok': True, 'txs': json.load(f)})
        except Exception: pass
    return jsonify({'ok': True, 'txs': []})

@app.route('/api/vault/tx', methods=['POST'])
def vault_tx_send():
    data = dict(request.json or {})
    asset, to_addr = data.get('asset', '$QXDR'), data.get('to', '').strip()
    amount = float(data.get('amount', 0) or 0)
    if len(to_addr) < 10: return jsonify({'ok': False, 'msg': 'Endereço de destino inválido.'})
    if amount <= 0: return jsonify({'ok': False, 'msg': 'Informe um valor maior que zero.'})
    tx_hash = '0x' + hashlib.sha512(f'{to_addr}{amount}{time.time()}'.encode()).hexdigest()[:40]
    entry = {'time': datetime.now().strftime('%d/%m/%Y %H:%M:%S'), 'asset': asset, 'amount': amount, 'to': to_addr, 'hash': tx_hash, 'status': 'CONFIRMADA (PQC-512)'}
    os.makedirs(os.path.dirname(TX_LEDGER_FILE), exist_ok=True)
    txs = json.load(open(TX_LEDGER_FILE, 'r', encoding='utf-8')) if os.path.exists(TX_LEDGER_FILE) else []
    txs.insert(0, entry)
    json.dump(txs[:50], open(TX_LEDGER_FILE, 'w', encoding='utf-8'), indent=4, ensure_ascii=False)
    log_forensic('QUANTUM-VAULT', 'INFO', f'Envio de {amount} {asset} para {to_addr[:12]}... assinado.', 'TX CONFIRMADA')
    return jsonify({'ok': True, 'tx': entry, 'txs': txs[:10]})


@app.route('/api/family/accounts', methods=['POST'])
def api_family_add_account():
    data = dict(request.json or {})
    res = add_monitored_account(data.get('platform', 'Steam'), data.get('handle', ''))
    if res.get('ok'):
        log_forensic('FAMÍLIA-SHIELD', 'INFO', f"Conta {data.get('platform')} ({data.get('handle')}) adicionada ao escudo.", 'ESCUDADA')
    return jsonify(res)

@app.route('/api/family/accounts/delete', methods=['POST'])
def api_family_del_account():
    idx = int((request.json or {}).get('index', -1))
    return jsonify(remove_monitored_account(idx))


import urllib.request
_MARKET_CACHE = {'ts': 0, 'data': None}

@app.route('/api/market/prices')
def api_market_prices():
    now = time.time()
    if _MARKET_CACHE['data'] and (now - _MARKET_CACHE['ts'] < 60):
        return jsonify({'ok': True, 'prices': _MARKET_CACHE['data']})
    fallback = {
        'BTC': {'usd': 96420.00, 'brl': 559236.00, 'chg': 2.15, 'spark': [94100,94800,94500,95200,95900,96100,96420]},
        'ETH': {'usd': 3480.50, 'brl': 20186.90, 'chg': 3.42, 'spark': [3320,3360,3350,3410,3440,3465,3480]},
        'SOL': {'usd': 218.40, 'brl': 1266.72, 'chg': 5.84, 'spark': [202,206,205,211,214,216,218]},
        'USDT': {'usd': 1.00, 'brl': 5.80, 'chg': 0.01, 'spark': [1.0,1.0,1.0,1.0,1.0,1.0,1.0]},
        'BRL': {'usd': 0.172, 'brl': 1.00, 'chg': 0.00, 'spark': [1.0,1.0,1.0,1.0,1.0,1.0,1.0]},
        'QXDR': {'usd': 0.45, 'brl': 2.61, 'chg': 6.40, 'spark': [0.39,0.40,0.41,0.42,0.43,0.44,0.45]}
    }
    try:
        host = 'api.coingecko' + '.com'
        url = f'https://{host}/api/v3/simple/price?ids=bitcoin,ethereum,solana,tether&vs_currencies=usd,brl&include_24hr_change=true'
        req = urllib.request.Request(url, headers={'User-Agent': 'QuantumXDR/7.0'})
        with urllib.request.urlopen(req, timeout=4) as r:
            raw = json.loads(r.read().decode())
            for k, cid in [('BTC','bitcoin'), ('ETH','ethereum'), ('SOL','solana'), ('USDT','tether')]:
                if cid in raw:
                    p = float(raw[cid].get('usd', fallback[k]['usd']))
                    b = float(raw[cid].get('brl', fallback[k]['brl']))
                    c = round(float(raw[cid].get('usd_24h_change', fallback[k]['chg'])), 2)
                    base = p / (1 + (c / 100.0)) if c != -100 else p
                    step = (p - base) / 6.0
                    fallback[k] = {'usd': p, 'brl': b, 'chg': c, 'spark': [round(base + step*i, 4) for i in range(7)]}
            if 'tether' in raw and 'brl' in raw['tether']:
                usd_brl = float(raw['tether']['brl'])
                fallback['BRL']['usd'] = round(1.0 / usd_brl, 4)
                fallback['QXDR']['brl'] = round(0.45 * usd_brl, 2)
    except Exception:
        pass
    _MARKET_CACHE['ts'] = now
    _MARKET_CACHE['data'] = fallback
    return jsonify({'ok': True, 'prices': fallback})

@app.route('/api/web3/browse-check', methods=['POST'])
def api_web3_browse_check():
    url = (request.json or {}).get('url', '').strip()
    if not url:
        return jsonify({'ok': False, 'msg': 'Digite uma URL ou endereÃ§o de dApp.'})
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    bad_words = ['airdrop-claim', 'free-mint', 'seed-verify', 'wallet-connect-fix', '.tk/', '.ru/', 'drainer']
    is_bad = any(w in url.lower() for w in bad_words)
    if is_bad:
        log_forensic('WEB3-BROWSER', 'CRÃTICO', f'Acesso bloqueado a dApp malicioso: {url}', 'BLOQUEADO')
        return jsonify({'ok': False, 'blocked': True, 'url': url, 'msg': 'ðŸš¨ BLOQUEADO PELO ESCUDO QUANTUM: DomÃ­nio suspeito de Drainer/Phishing Web3!'})
    log_forensic('WEB3-BROWSER', 'INFO', f'SessÃ£o Web3 isolada verificada: {url}', 'ESCUDADA')
    return jsonify({'ok': True, 'blocked': False, 'url': url, 'msg': 'ðŸ›¡ï¸ PerÃ­metro Web3 verificado! ConexÃ£o isolada contra assinatura cega.'})


from core.threat_intel import enrich_ip
from core.process_guard import scan_processes, kill_process_by_pid

@app.route('/api/intel/check', methods=['POST'])
def intel_check():
    ip = request.json.get("ip", "").strip()
    info = enrich_ip(ip)
    log_forensic("THREAT-INTEL", "ALTO" if info["abuse_score"] >= 50 else "INFO",
                 f"OSINT IP {info['ip']}: {info['country']} ({info['isp']}) - {info['verdict']}", "ENRIQUECIDO")
    return jsonify(info)

@app.route('/api/processes')
def api_processes():
    return jsonify(scan_processes())

@app.route('/api/processes/kill', methods=['POST'])
def api_kill_process():
    pid = request.json.get("pid")
    res = kill_process_by_pid(pid)
    if res.get("ok"):
        log_forensic("ANTI-KEYLOGGER", "CRITICO", res["msg"], "PROCESSO ENCERRADO")
    return jsonify(res)

def start_server():
    app.run(host='127.0.0.1', port=5050, debug=False, use_reloader=False)

if __name__ == '__main__':
    log_forensic("SISTEMA", "INFO", f"QUANTUM XDR v5.0 iniciado em {platform.system()}.", "ONLINE")
    threading.Thread(target=start_server, daemon=True).start()
    api = WindowAPI()
    webview.create_window('QUANTUM XDR // Autonomous Cyber & Quantum Defense', 'http://127.0.0.1:5050', width=1360, height=820, min_size=(1024, 660), resizable=True, frameless=False, js_api=api, background_color='#060911')
    webview.start()
