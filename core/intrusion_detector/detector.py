import psutil
SUSPICIOUS_PORTS = {22, 23, 445, 3389, 4444, 5900}

def inspect_connections():
    connections, suspicious = [], []
    try:
        for conn in psutil.net_connections(kind='inet'):
            if conn.status in ('ESTABLISHED', 'LISTEN', 'SYN_RECV'):
                laddr = f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "-"
                raddr = f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "AGUARDANDO"
                port = conn.laddr.port if conn.laddr else 0
                is_sus = port in SUSPICIOUS_PORTS and conn.status == 'ESTABLISHED'
                item = {"local": laddr, "remote": raddr, "status": conn.status, "pid": conn.pid or 0, "risk": "ALTO" if is_sus else "NORMAL"}
                connections.append(item)
                if is_sus:
                    suspicious.append(item)
    except Exception:
        pass
    return {"connections": connections[:15], "suspicious": suspicious}
