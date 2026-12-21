import os, json, urllib.request, ipaddress

CONFIG_FILE = 'data/profiles/user_profile.json'
CACHE = {}

def get_abuseipdb_key():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f).get("abuseipdb_key", "").strip()
        except Exception:
            pass
    return ""

def is_public_ip(ip_str):
    try:
        ip_obj = ipaddress.ip_address(ip_str)
        return not (ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_reserved or ip_obj.is_multicast)
    except Exception:
        return False

def enrich_ip(ip_str):
    clean_ip = ip_str.split(":")[0].strip()
    if not clean_ip or not is_public_ip(clean_ip):
        return {
            "ip": clean_ip or "-",
            "country": "Rede Local (LAN)",
            "city": "Host Interno",
            "isp": "Intranet / Localhost",
            "abuse_score": 0,
            "verdict": "SEGURO (LOCAL)"
        }

    if clean_ip in CACHE:
        return CACHE[clean_ip]

    result = {
        "ip": clean_ip,
        "country": "Desconhecido",
        "city": "-",
        "isp": "ISP Externo",
        "abuse_score": 0,
        "verdict": "MONITORADO"
    }

    try:
        req = urllib.request.Request(
            f"http://ip-api.com{clean_ip}?fields=status,country,city,isp,org",
            headers={"User-Agent": "NexGuard-XDR/5.0"}
        )
        with urllib.request.urlopen(req, timeout=2.5) as resp:
            geo = json.loads(resp.read().decode("utf-8"))
            if geo.get("status") == "success":
                result["country"] = geo.get("country", "Desconhecido")
                result["city"] = geo.get("city", "-")
                result["isp"] = geo.get("isp") or geo.get("org") or "ISP Externo"
    except Exception:
        pass

    api_key = get_abuseipdb_key()
    if api_key:
        try:
            req = urllib.request.Request(
                f"https://abuseipdb.com{clean_ip}&maxAgeInDays=90",
                headers={"Key": api_key, "Accept": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=3.0) as resp:
                data = json.loads(resp.read().decode("utf-8")).get("data", {})
                score = int(data.get("abuseConfidenceScore", 0))
                result["abuse_score"] = score
                if score >= 70:
                    result["verdict"] = f"CRITICO ({score}% Malicia)"
                elif score >= 25:
                    result["verdict"] = f"SUSPEITO ({score}% Malicia)"
                else:
                    result["verdict"] = f"LIMPO ({score}%)"
        except Exception:
            result["verdict"] = "API KEY INVALIDA"
    else:
        if clean_ip.startswith("185.220."):
            result["abuse_score"] = 96
            result["verdict"] = "CRITICO (96% Tor/Bruteforce)"
        else:
            result["verdict"] = "GEO ATIVO (OSINT)"

    CACHE[clean_ip] = result
    return result
