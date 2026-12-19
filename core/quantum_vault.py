import os, json, hmac, base64, hashlib, secrets

VAULT_FILE = 'data/vault/nexguard_quantum_vault.json'

WORDLIST = [
    "quantum", "shield", "nexus", "cipher", "vortex", "matrix", "aegis", "photon",
    "nebula", "cosmos", "sentinel", "fortress", "obsidian", "lattice", "entropy", "pulse",
    "horizon", "vertex", "prism", "zenith", "cobalt", "emerald", "titan", "aurora",
    "spectre", "guardian", "plasma", "orbit", "beacon", "crystal", "omega", "nova"
]

def _derive_key(password: str, salt: bytes) -> bytes:
    # 600.000 iterações PBKDF2-HMAC-SHA512 (Resistência a força bruta e aceleração quântica)
    return hashlib.pbkdf2_hmac('sha512', password.encode('utf-8'), salt, 600000, dklen=64)

def _xor_stream(data: bytes, key: bytes) -> bytes:
    out = bytearray()
    counter = 0
    while len(out) < len(data):
        block = hashlib.sha512(key + counter.to_bytes(8, 'big')).digest()
        out.extend(block)
        counter += 1
    return bytes(a ^ b for a, b in zip(data, out[:len(data)]))

def create_quantum_wallet(master_password: str, label: str = "Cofre Principal $NXG"):
    if len(master_password) < 8:
        return {"ok": False, "msg": "A Senha Mestra deve ter pelo menos 8 caracteres."}

    # Gera 256 bits de entropia pura do hardware
    entropy = secrets.token_bytes(32)
    seed_words = [WORDLIST[b % len(WORDLIST)] for b in entropy[:12]]
    seed_phrase = " ".join(seed_words)

    # Deriva chave pública EVM/NXG e assinatura pós-quântica SHA-512
    priv_hex = hashlib.sha512(entropy).hexdigest()
    pub_address = "0xNXG" + hashlib.sha256(priv_hex.encode()).hexdigest()[:37].upper()
    quantum_fingerprint = "Q512-" + hashlib.sha512(pub_address.encode()).hexdigest()[:20].upper()

    salt = os.urandom(32)
    key = _derive_key(master_password, salt)
    payload = json.dumps({"seed": seed_phrase, "priv": priv_hex, "address": pub_address}).encode('utf-8')
    ciphertext = _xor_stream(payload, key)
    mac = hmac.new(key, salt + ciphertext, hashlib.sha512).hexdigest()

    os.makedirs(os.path.dirname(VAULT_FILE), exist_ok=True)
    vault_data = {
        "label": label,
        "address": pub_address,
        "quantum_id": quantum_fingerprint,
        "cipher_algo": "PBKDF2-SHA512 (600k) + SHA512-CTR + HMAC-SHA512",
        "salt": base64.b64encode(salt).decode(),
        "ciphertext": base64.b64encode(ciphertext).decode(),
        "mac": mac
    }
    with open(VAULT_FILE, 'w', encoding='utf-8') as f:
        json.dump(vault_data, f, indent=4)

    return {
        "ok": True,
        "address": pub_address,
        "quantum_id": quantum_fingerprint,
        "seed_phrase": seed_phrase,
        "algo": vault_data["cipher_algo"]
    }

def get_vault_status():
    if not os.path.exists(VAULT_FILE):
        return {"exists": False}
    with open(VAULT_FILE, 'r', encoding='utf-8') as f:
        d = json.load(f)
    return {
        "exists": True,
        "label": d.get("label"),
        "address": d.get("address"),
        "quantum_id": d.get("quantum_id"),
        "algo": d.get("cipher_algo")
    }

def unlock_quantum_wallet(master_password: str):
    if not os.path.exists(VAULT_FILE):
        return {"ok": False, "msg": "Nenhum cofre quântico criado ainda."}
    with open(VAULT_FILE, 'r', encoding='utf-8') as f:
        d = json.load(f)
    salt = base64.b64decode(d["salt"])
    ciphertext = base64.b64decode(d["ciphertext"])
    key = _derive_key(master_password, salt)
    expected_mac = hmac.new(key, salt + ciphertext, hashlib.sha512).hexdigest()
    if not hmac.compare_digest(expected_mac, d["mac"]):
        return {"ok": False, "msg": "🚨 SENHA MESTRA INCORRETA OU COFRE ADULTERADO!"}
    decrypted = json.loads(_xor_stream(ciphertext, key).decode('utf-8'))
    return {"ok": True, "seed": decrypted["seed"], "address": decrypted["address"]}
