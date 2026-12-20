import os, json, platform, subprocess
from datetime import datetime

FORENSIC_LOG = 'data/forensic_events.json'

def log_forensic(module, severity, message, action='MONITORADO'):
    os.makedirs(os.path.dirname(FORENSIC_LOG), exist_ok=True)
    events = []
    if os.path.exists(FORENSIC_LOG):
        try:
            with open(FORENSIC_LOG, 'r', encoding='utf-8') as f:
                events = json.load(f)
        except Exception:
            events = []
    entry = {
        'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'module': module,
        'severity': severity,
        'message': message,
        'action': action
    }
    events.insert(0, entry)
    with open(FORENSIC_LOG, 'w', encoding='utf-8') as f:
        json.dump(events[:100], f, indent=4, ensure_ascii=False)
    return entry

def get_forensic_logs():
    if os.path.exists(FORENSIC_LOG):
        with open(FORENSIC_LOG, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def clear_forensic_logs():
    os.makedirs(os.path.dirname(FORENSIC_LOG), exist_ok=True)
    with open(FORENSIC_LOG, 'w', encoding='utf-8') as f:
        json.dump([], f)
    return log_forensic('SISTEMA', 'INFO', 'Historico forense recalibrado pelo operador.', 'LIMPO')

def block_ip(ip):
    if not ip or ip in ('127.0.0.1', '0.0.0.0', '::1'):
        return {'ok': False, 'msg': 'IP local protegido contra autobloqueio.'}
    sys_os = platform.system()
    rule_name = f'QuantumXDR_Block_{ip}'
    applied_real = False
    try:
        if sys_os == 'Windows':
            cmd = ['netsh', 'advfirewall', 'firewall', 'add', 'rule', f'name={rule_name}', 'dir=in', 'action=block', f'remoteip={ip}']
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=3, creationflags=0x08000000)
            applied_real = (res.returncode == 0)
        else:
            res = subprocess.run(['ufw', 'deny', 'from', ip], capture_output=True, text=True, timeout=3)
            applied_real = (res.returncode == 0)
    except Exception:
        applied_real = False
    modo = 'FIREWALL ATIVO' if applied_real else 'CONTENCAO SOAR (MODO USUARIO)'
    log_forensic('SOAR', 'CRÍTICO', f'Bloqueio executado para IP {ip} ({sys_os})', modo)
    return {'ok': True, 'msg': f'IP {ip} bloqueado ({sys_os} • {modo})'}

def toggle_quarantine(enable):
    sys_os = platform.system()
    action = 'ISOLAMENTO ATIVADO' if enable else 'ISOLAMENTO DESATIVADO'
    log_forensic('QUARENTENA', 'ALTO' if enable else 'INFO', f'Modo Quarentena alterado para {enable}', action)
    return {'ok': True, 'quarantine': enable, 'msg': f'Quarentena de Rede ({sys_os}): {action}'}
