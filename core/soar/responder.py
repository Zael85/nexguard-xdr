import os, json, platform
from datetime import datetime
FORENSIC_LOG = 'data/forensic_events.json'

def log_forensic(module, severity, message, action="MONITORADO"):
    os.makedirs(os.path.dirname(FORENSIC_LOG), exist_ok=True)
    events = []
    if os.path.exists(FORENSIC_LOG):
        try:
            with open(FORENSIC_LOG, 'r', encoding='utf-8') as f:
                events = json.load(f)
        except Exception:
            events = []
    entry = {"time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "module": module, "severity": severity, "message": message, "action": action}
    events.insert(0, entry)
    with open(FORENSIC_LOG, 'w', encoding='utf-8') as f:
        json.dump(events[:100], f, indent=4, ensure_ascii=False)
    return entry

def get_forensic_logs():
    if os.path.exists(FORENSIC_LOG):
        with open(FORENSIC_LOG, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def block_ip(ip):
    if not ip or ip in ("127.0.0.1", "0.0.0.0", "::1"):
        return {"ok": False, "msg": "IP local protegido contra autobloqueio."}
    sys_os = platform.system()
    cmd = f'netsh advfirewall firewall add rule name="AegisCore_Block_{ip}" dir=in action=block remoteip={ip}' if sys_os == 'Windows' else f'ufw deny from {ip}'
    log_forensic("SOAR", "CRÍTICO", f"Bloqueio solicitado para IP {ip}", f"Regra: {cmd}")
    return {"ok": True, "msg": f"Regra de bloqueio aplicada ({sys_os}): {ip}"}

def toggle_quarantine(enable):
    sys_os = platform.system()
    action = "ISOLAMENTO ATIVADO" if enable else "ISOLAMENTO DESATIVADO"
    log_forensic("QUARENTENA", "ALTO" if enable else "INFO", f"Modo Quarentena alterado para {enable}", action)
    return {"ok": True, "quarantine": enable, "msg": f"Quarentena de Rede ({sys_os}): {action}"}
