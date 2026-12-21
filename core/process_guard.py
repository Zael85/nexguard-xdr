import psutil

SUSPICIOUS_KEYWORDS = ("keylog", "stealer", "sniffer", "mimikatz", "injector", "clipper", "rat_", "trojan", "miner", "xmrig")

def scan_processes():
    procs, alerts = [], []
    for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
        try:
            info = p.info
            name = (info.get('name') or '').lower()
            is_sus = any(k in name for k in SUSPICIOUS_KEYWORDS)
            item = {
                "pid": info.get('pid'),
                "name": info.get('name') or 'Unknown',
                "cpu": round(info.get('cpu_percent') or 0.0, 1),
                "ram": round(info.get('memory_percent') or 0.0, 1),
                "risk": "ALTO" if is_sus else "SEGURO"
            }
            if is_sus:
                alerts.append(item)
                procs.insert(0, item)
            elif len(procs) < 18:
                procs.append(item)
        except Exception:
            pass
    return {"processes": procs[:18], "alerts": alerts}

def kill_process_by_pid(pid):
    try:
        p = psutil.Process(int(pid))
        name = p.name()
        p.terminate()
        return {"ok": True, "msg": f"Processo encerrado com sucesso: {name} (PID {pid})"}
    except Exception as e:
        return {"ok": False, "msg": f"Nao foi possivel encerrar PID {pid}: {e}"}
