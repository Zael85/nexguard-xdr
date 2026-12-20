def apply_final_polish():
    with open("ui/static/css/style.css", "r", encoding="utf-8") as f:
        css = f.read()

    polish_css = "\n".join([
        "",
        "/* === ACABAMENTO FINAL DE RESPIRAÇÃO & BLIPS DO RADAR === */",
        ".center-area { padding: 10px 14px 10px 8px !important; }",
        ".mini-radar span.blip-dot {",
        "    position: absolute; width: 5px; height: 5px; border-radius: 50%;",
        "    background: var(--green); box-shadow: 0 0 8px var(--green);",
        "    animation: pulseBlip 2.4s infinite ease-in-out;",
        "}",
        "@keyframes pulseBlip { 0%, 100% { opacity: 0.25; transform: scale(0.8); } 50% { opacity: 1; transform: scale(1.3); } }"
    ])
    if "ACABAMENTO FINAL DE RESPIRAÇÃO" not in css:
        css += polish_css
        with open("ui/static/css/style.css", "w", encoding="utf-8") as f:
            f.write(css)

    with open("ui/templates/index.html", "r", encoding="utf-8") as f:
        html = f.read()

    if "blip-dot" not in html:
        html = html.replace(
            '<div class="mini-radar"',
            '<div class="mini-radar"'
        ).replace(
            'PERÍMETRO LIMPO</small>',
            'PERÍMETRO LIMPO</small><span class="blip-dot" style="top:24%;left:32%;"></span><span class="blip-dot" style="top:68%;left:64%;animation-delay:0.8s;"></span><span class="blip-dot" style="top:35%;left:72%;animation-delay:1.5s;"></span>'
        )
        with open("ui/templates/index.html", "w", encoding="utf-8") as f:
            f.write(html)

    print("✅ Acabamento final aplicado!")

if __name__ == "__main__":
    apply_final_polish()
