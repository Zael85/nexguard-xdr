import os

def fix_avatar_persistence():
    js_path = "ui/static/js/hud.js"
    with open(js_path, "r", encoding="utf-8") as f:
        js = f.read()

    avatar_fix = "\n".join([
        "",
        "// === AVATAR AUTO-RESIZE & PERSISTENCE FIX ===",
        "uploadAvatar = function(ev) {",
        "    const file = ev.target.files[0];",
        "    if (!file) return;",
        "    const reader = new FileReader();",
        "    reader.onload = function(e) {",
        "        const img = new Image();",
        "        img.onload = async function() {",
        "            const c = document.createElement('canvas');",
        "            c.width = 256; c.height = 256;",
        "            const ctx = c.getContext('2d');",
        "            const minSide = Math.min(img.width, img.height);",
        "            const sx = (img.width - minSide) / 2;",
        "            const sy = (img.height - minSide) / 2;",
        "            ctx.drawImage(img, sx, sy, minSide, minSide, 0, 0, 256, 256);",
        "            const compressed = c.toDataURL('image/jpeg', 0.85);",
        "            document.getElementById('avatar-img').src = compressed;",
        "            await saveProfile({ avatar: compressed });",
        "            const msg = document.getElementById('account-save-msg');",
        "            if (msg) msg.innerText = '✅ Foto de perfil redimensionada e salva permanentemente!';",
        "            appendLog('[CONTA] Nova foto de perfil salva no cofre local.');",
        "        };",
        "        img.src = e.target.result;",
        "    };",
        "    reader.readAsDataURL(file);",
        "};"
    ])

    if "AVATAR AUTO-RESIZE & PERSISTENCE FIX" not in js:
        js += avatar_fix
        with open(js_path, "w", encoding="utf-8") as f:
            f.write(js)

    print("✅ Correção de foto de perfil aplicada! Agora qualquer foto salva instantaneamente.")

if __name__ == "__main__":
    fix_avatar_persistence()
