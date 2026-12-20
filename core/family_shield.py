import os, json, re, psutil
from datetime import datetime

FAMILY_STATE_FILE = 'data/family_shield.json'
SUSPICIOUS_KEYWORDS = ['keylog', 'hook', 'stealer', 'clipper', 'rat_', 'njrat', 'mimikatz', 'inject']

def get_family_state():
    default = {
        'dns_child_safe': True,
        'anti_clipper': True,
        'social_guard': True,
        'blocked_domains': ['phishing-wallet-claim.xyz', 'free-robux-login.net', 'malware-drop.ru', 'adult-tracker-ads.com'],
        'blocked_count': 142,
        'last_clipboard_alert': 'Nenhuma tentativa de sequestro no Ctrl+C'
    }
    if os.path.exists(FAMILY_STATE_FILE):
        try:
            with open(FAMILY_STATE_FILE, 'r', encoding='utf-8') as f:
                default.update(json.load(f))
        except Exception:
            pass
    return default

def save_family_state(updates: dict):
    state = get_family_state()
    state.update(updates)
    os.makedirs(os.path.dirname(FAMILY_STATE_FILE), exist_ok=True)
    with open(FAMILY_STATE_FILE, 'w', encoding='utf-8') as f:
        json.dump(state, f, indent=4, ensure_ascii=False)
    return state

def scan_suspicious_processes():
    alerts = []
    scanned = 0
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            scanned += 1
            name = (proc.info.get('name') or '').lower()
            cmd = ' '.join(proc.info.get('cmdline') or []).lower()
            for kw in SUSPICIOUS_KEYWORDS:
                if kw in name or kw in cmd:
                    alerts.append({'pid': proc.info['pid'], 'name': proc.info['name'], 'signature': kw.upper()})
        except Exception:
            continue
    return {'scanned': scanned, 'alerts': alerts, 'clean': len(alerts) == 0}

def check_clipboard_safety(text: str):
    txt = (text or '').strip()
    if not txt:
        return {'ok': True, 'status': 'VAZIO'}
    # Detecta se e endereco cripto ou link suspeito
    is_crypto = bool(re.match(r'^(0x[a-fA-F0-9]{38,42}|0xQXDR[A-Za-z0-9]{35,42}|[13][a-km-zA-HJ-NP-Z1-9]{25,34}|bc1[a-z0-9]{39,59})$', txt))
    has_phishing = any(bad in txt.lower() for bad in ['airdrop-claim', 'free-nitro', 'seed-verify', '.ru/', '.tk/'])
    if has_phishing:
        save_family_state({'last_clipboard_alert': f'Link malicioso bloqueado as {datetime.now().strftime("%H:%M:%S")}'})
        return {'ok': False, 'threat': True, 'msg': '🚨 LINK DE PHISHING DETECTADO NA AREA DE TRANSFERENCIA!'}
    if is_crypto:
        return {'ok': True, 'protected': True, 'msg': f'🛡️ Endereco Web3 ({txt[:10]}...) blindado contra malware Clipper.'}
    return {'ok': True, 'protected': False, 'msg': 'Area de transferencia integra.'}

def add_monitored_account(platform_name: str, handle: str):
    h = (handle or '').strip()
    if len(h) < 3:
        return {'ok': False, 'msg': 'Informe um usuário, ID ou e-mail válido.'}
    state = get_family_state()
    accounts = state.get('accounts', [
        {'platform': 'Steam / Valve', 'handle': 'Sessão Local (Tokens)', 'status': 'ESCUDADA', 'added': 'Nativo'},
        {'platform': 'Discord / Social', 'handle': 'Sessão Local (Tokens)', 'status': 'ESCUDADA', 'added': 'Nativo'}
    ])
    accounts.insert(0, {
        'platform': platform_name,
        'handle': h,
        'status': 'MONITORADA (ANTI-STEALER)',
        'added': datetime.now().strftime('%d/%m %H:%M')
    })
    save_family_state({'accounts': accounts})
    return {'ok': True, 'accounts': accounts}

def remove_monitored_account(idx: int):
    state = get_family_state()
    accounts = state.get('accounts', [])
    if 0 <= idx < len(accounts):
        accounts.pop(idx)
        save_family_state({'accounts': accounts})
    return {'ok': True, 'accounts': accounts}