import os, json, hmac, base64, hashlib, secrets

VAULT_FILE = 'data/vault/nexguard_quantum_vault.json'

WORDLIST = [
    "quantum", "shield", "nexus", "cipher", "vortex", "matrix", "aegis", "photon",
    "nebula", "cosmos", "sentinel", "fortress", "obsidian", "lattice", "entropy", "pulse",
    "horizon", "vertex", "prism", "zenith", "cobalt", "emerald", "titan", "aurora",
    "spectre", "guardian", "plasma", "orbit", "beacon", "crystal", "omega", "nova",
    "vector", "flux", "kronos", "hyperion", "cipheron", "stratos", "helios", "pylon",
    "monolith", "bastion", "citadel", "warden", "enigma", "paradox", "gravity", "singularity",
    "neutron", "proton", "electron", "quasar", "pulsar", "eclipse", "solstice", "equinox",
    "zenon", "argon", "krypton", "xenon", "radon", "carbon", "silicon", "titanium"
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

def _normalize_seed(seed_phrase: str) -> list:
    return [w.strip().lower() for w in seed_phrase.strip().split() if w.strip()]

def _derive_wallet_from_seed(seed_words: list) -> dict:
    # Derivação determinística estilo BIP-39 com PBKDF2-HMAC-SHA512
    clean_seed = " ".join(seed_words)
    master_seed = hashlib.pbkdf2_hmac(
        'sha512',
        clean_seed.encode('utf-8'),
        b'quantum-xdr-vault-v1',
        2048,
        dklen=64
    )
    priv_hex = master_seed.hex()
    pub_address = "0xQXDR" + hashlib.sha256(master_seed).hexdigest()[:37].upper()
    quantum_fingerprint = "Q512-" + hashlib.sha512(pub_address.encode()).hexdigest()[:20].upper()
    return {
        "seed": clean_seed,
        "priv": priv_hex,
        "address": pub_address,
        "quantum_id": quantum_fingerprint
    }

def _save_encrypted_vault(wallet_info: dict, master_password: str, label: str = "Cofre Principal $QXDR") -> str:
    salt = os.urandom(32)
    key = _derive_key(master_password, salt)
    payload = json.dumps({
        "seed": wallet_info["seed"],
        "priv": wallet_info["priv"],
        "address": wallet_info["address"]
    }).encode('utf-8')
    ciphertext = _xor_stream(payload, key)
    mac = hmac.new(key, salt + ciphertext, hashlib.sha512).hexdigest()

    cipher_algo = "PBKDF2-SHA512 (600k) + SHA512-CTR + HMAC-SHA512"
    os.makedirs(os.path.dirname(VAULT_FILE), exist_ok=True)
    vault_data = {
        "label": label,
        "address": wallet_info["address"],
        "quantum_id": wallet_info["quantum_id"],
        "cipher_algo": cipher_algo,
        "salt": base64.b64encode(salt).decode(),
        "ciphertext": base64.b64encode(ciphertext).decode(),
        "mac": mac
    }
    with open(VAULT_FILE, 'w', encoding='utf-8') as f:
        json.dump(vault_data, f, indent=4)
    return cipher_algo

def create_quantum_wallet(master_password: str, label: str = "Cofre Principal $QXDR"):
    if len(master_password) < 8:
        return {"ok": False, "msg": "A Senha Mestra deve ter pelo menos 8 caracteres."}

    # Gera 12 palavras com entropia criptográfica de hardware (os.urandom / secrets)
    seed_words = [secrets.choice(WORDLIST) for _ in range(12)]
    wallet_info = _derive_wallet_from_seed(seed_words)
    algo = _save_encrypted_vault(wallet_info, master_password, label)

    return {
        "ok": True,
        "address": wallet_info["address"],
        "quantum_id": wallet_info["quantum_id"],
        "seed_phrase": wallet_info["seed"],
        "algo": algo
    }

def recover_wallet_from_seed(seed_phrase: str, new_password: str = "", save_to_disk: bool = True):
    words = _normalize_seed(seed_phrase)
    if len(words) != 12:
        return {"ok": False, "msg": f"A frase de recuperação deve conter exatamente 12 palavras (você digitou {len(words)})."}

    invalid_words = [w for w in words if w not in WORDLIST]
    wallet_info = _derive_wallet_from_seed(words)

    if save_to_disk:
        if len(new_password) < 8:
            return {"ok": False, "msg": "Para salvar o cofre restaurado neste PC, defina uma Senha Mestra de pelo menos 8 caracteres."}
        _save_encrypted_vault(wallet_info, new_password, "Cofre Restaurado $QXDR")

    warning = ""
    if invalid_words:
        warning = f" (Nota: palavras externas detectadas: {', '.join(invalid_words[:3])})"

    return {
        "ok": True,
        "address": wallet_info["address"],
        "quantum_id": wallet_info["quantum_id"],
        "seed": wallet_info["seed"],
        "saved": save_to_disk,
        "msg": f"Carteira aberta com sucesso via Seed Phrase!{warning}"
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
    return {
        "ok": True,
        "seed": decrypted["seed"],
        "address": decrypted["address"],
        "quantum_id": d.get("quantum_id")
    }
