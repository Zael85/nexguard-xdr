import os, hashlib, json
BASELINE_FILE = 'data/fim_baseline.json'

def calculate_sha256(filepath):
    sha256 = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256.update(chunk)
        return sha256.hexdigest()
    except Exception:
        return None

def get_critical_targets():
    if os.name == 'nt':
        return [r"C:\Windows\System32\drivers\etc\hosts", os.path.abspath("app.py"), os.path.abspath("core/fim/monitor.py"), os.path.abspath("data/vault/nexguard_quantum_vault.json")]
    return ["/etc/passwd", "/etc/hosts", os.path.abspath("app.py")]

def scan_integrity(reset=False):
    targets = get_critical_targets()
    current_hashes, alerts, files_info = {}, [], []
    for path in targets:
        if os.path.exists(path):
            h = calculate_sha256(path)
            if h:
                current_hashes[path] = h
                files_info.append({"path": path, "hash": h[:16] + "...", "status": "ÍNTEGRO"})
    if reset or not os.path.exists(BASELINE_FILE):
        os.makedirs(os.path.dirname(BASELINE_FILE), exist_ok=True)
        with open(BASELINE_FILE, 'w', encoding='utf-8') as f:
            json.dump(current_hashes, f, indent=4)
        return {"status": "OK", "checked": len(current_hashes), "alerts": [], "files": files_info}
    with open(BASELINE_FILE, 'r', encoding='utf-8') as f:
        baseline = json.load(f)
    for info in files_info:
        old_h = baseline.get(info["path"])
        if old_h and current_hashes.get(info["path"]) != old_h:
            info["status"] = "ADULTERADO"
            alerts.append(f"[FIM] Adulteração detectada: {info['path']}")
    return {"status": "ALERT" if alerts else "OK", "checked": len(current_hashes), "alerts": alerts, "files": files_info}
