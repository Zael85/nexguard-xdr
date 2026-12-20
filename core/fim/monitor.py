import os, hashlib, json, shutil

BASELINE_FILE = 'data/fim_baseline.json'
WATCHED_DIR = 'data/watched_zone'
QUARANTINE_DIR = 'data/quarantine_vault'
EICAR_SIG = b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"

def calculate_sha256(filepath):
    sha256 = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256.update(chunk)
        return sha256.hexdigest()
    except Exception:
        return None

def check_eicar_signature(filepath):
    try:
        with open(filepath, 'rb') as f:
            content = f.read(2048)
            return EICAR_SIG in content
    except Exception:
        return False

def get_critical_targets():
    os.makedirs(WATCHED_DIR, exist_ok=True)
    os.makedirs(QUARANTINE_DIR, exist_ok=True)
    if os.name == 'nt':
        targets = [
            r"C:\Windows\System32\drivers\etc\hosts",
            os.path.abspath("app.py"),
            os.path.abspath("core/fim/monitor.py"),
            os.path.abspath("data/vault/nexguard_quantum_vault.json")
        ]
    else:
        targets = ["/etc/passwd", "/etc/hosts", os.path.abspath("app.py")]

    # Inclui todos os arquivos depositados na zona vigiada
    for fname in os.listdir(WATCHED_DIR):
        fpath = os.path.abspath(os.path.join(WATCHED_DIR, fname))
        if os.path.isfile(fpath):
            targets.append(fpath)
    return targets

def scan_integrity(reset=False):
    targets = get_critical_targets()
    current_hashes, alerts, files_info = {}, [], []

    for path in targets:
        if os.path.exists(path):
            h = calculate_sha256(path)
            if not h:
                continue
            # Verifica assinatura maliciosa EICAR antes de tudo
            if check_eicar_signature(path):
                fname = os.path.basename(path)
                q_dest = os.path.join(QUARANTINE_DIR, fname + ".locked")
                try:
                    shutil.move(path, q_dest)
                except Exception:
                    pass
                files_info.append({"path": fname + " (QUARENTENA)", "hash": h[:16] + "...", "status": "🚨 MALWARE EICAR"})
                alerts.append(f"🚨 MALWARE DETECTADO E ISOLADO: {fname} (Assinatura EICAR)")
                continue

            current_hashes[path] = h
            files_info.append({"path": path, "hash": h[:16] + "...", "status": "ÍNTEGRO"})

    if reset or not os.path.exists(BASELINE_FILE):
        os.makedirs(os.path.dirname(BASELINE_FILE), exist_ok=True)
        with open(BASELINE_FILE, 'w', encoding='utf-8') as f:
            json.dump(current_hashes, f, indent=4)
        return {"status": "ALERT" if alerts else "OK", "checked": len(files_info), "alerts": alerts, "files": files_info}

    with open(BASELINE_FILE, 'r', encoding='utf-8') as f:
        baseline = json.load(f)

    for info in files_info:
        if "MALWARE" in info["status"]:
            continue
        old_h = baseline.get(info["path"])
        if old_h and current_hashes.get(info["path"]) != old_h:
            info["status"] = "ADULTERADO"
            alerts.append(f"[FIM] Adulteração detectada: {info['path']}")

    return {"status": "ALERT" if alerts else "OK", "checked": len(files_info), "alerts": alerts, "files": files_info}
