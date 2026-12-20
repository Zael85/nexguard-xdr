import os
import shutil
from datetime import datetime

def backup_readme():
    if os.path.exists("README.md"):
        os.makedirs("backup_docs", exist_ok=True)
        shutil.copy2("README.md", f"backup_docs/README_{datetime.now().strftime('%H%M%S')}.md")

def update_css_rounded():
    path = "ui/static/css/style.css"
    with open(path, "r", encoding="utf-8") as f:
        css = f.read()

    extra = "\n".join([
        "",
        "/* === ACABAMENTO FINAL QUANTUM XDR: BORDAS ARREDONDADAS & PORTFÓLIO MULTICHAIN === */",
        ".glass-card, .v-card, .set-card, .g-item, .about-quantum { border-radius: 16px !important; }",
        ".btn-primary, .btn-outline, input, select, .console-box { border-radius: 10px !important; }",
        "#main-sidebar:hover ~ .center-area { margin-left: 170px; transition: margin-left 0.28s cubic-bezier(0.22, 1, 0.36, 1); }",
        ".center-area { transition: margin-left 0.28s cubic-bezier(0.22, 1, 0.36, 1); }",
        ".portfolio-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-top: 10px; }",
        ".asset-card { background: rgba(6, 12, 22, 0.85); border: 1px solid var(--border); border-radius: 12px; padding: 10px 12px; display: flex; justify-content: space-between; align-items: center; }",
        ".asset-card strong { font-size: 13px; color: var(--text); }",
        ".asset-card small { display: block; font-size: 10px; color: var(--muted); }",
        ".asset-val { text-align: right; font-family: 'Consolas', monospace; font-size: 12.5px; color: var(--green); }"
    ])
    if "ACABAMENTO FINAL QUANTUM XDR" not in css:
        css += extra
        with open(path, "w", encoding="utf-8") as f:
            f.write(css)
    print("✅ Bordas arredondadas (16px) e layout da sidebar ajustados!")

def update_html_and_js():
    # Atualiza texto inicial v4.4 -> v6.0 no index.html
    html_path = "ui/templates/index.html"
    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()
    html = html.replace("QUANTUM XDR v4.4 operacional", "QUANTUM XDR v6.0 operacional")
    html = html.replace("4.4.0 Quantum Edition", "6.0.0 Quantum & Family Defense")
    if 'id="wallet-portfolio-wrap"' not in html:
        portfolio_html = "\n".join([
            '<div id="vault-display" class="console-box" style="margin-top:10px;">Status do Cofre: Verificando integridade quântica...</div>',
            '<div id="wallet-portfolio-wrap" style="display:none; margin-top:10px;">',
            '    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">',
            '        <small style="color:var(--accent); font-weight:bold;">💎 PORTFÓLIO MULTICHAIN ATIVO (AUTOCUSTÓDIA)</small>',
            '        <button class="btn-outline" style="padding:4px 10px; font-size:11px;" onclick="copyWalletAddress()">📋 Copiar Endereço 0xQXDR</button>',
            '    </div>',
            '    <div id="wallet-assets-grid" class="portfolio-grid"></div>',
            '</div>'
        ])
        html = html.replace('<div id="vault-display" class="console-box" style="margin-top:10px;">Status do Cofre: Verificando integridade quântica...</div>', portfolio_html, 1)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)

    # Atualiza hud.js para renderizar os ativos BRL, $QXDR, USDT, BTC, ETH, SOL ao abrir a carteira
    js_path = "ui/static/js/hud.js"
    with open(js_path, "r", encoding="utf-8") as f:
        js = f.read()

    portfolio_js = "\n".join([
        "",
        "// === PORTFÓLIO MULTICHAIN QUANTUM XDR ===",
        "let activeWalletAddr = '';",
        "function copyWalletAddress() {",
        "    if (!activeWalletAddr) return;",
        "    navigator.clipboard.writeText(activeWalletAddr);",
        "    appendLog(`[QUANTUM-VAULT] Endereço ${activeWalletAddr} copiado.`);",
        "}",
        "function renderWalletPortfolio(address) {",
        "    const wrap = document.getElementById('wallet-portfolio-wrap');",
        "    const grid = document.getElementById('wallet-assets-grid');",
        "    if (!wrap || !grid) return;",
        "    if (!address) { wrap.style.display = 'none'; activeWalletAddr = ''; return; }",
        "    activeWalletAddr = address;",
        "    const pts = document.getElementById('nxg-points') ? document.getElementById('nxg-points').innerText : '165';",
        "    const assets = [",
        "        { sym: 'BRL', name: 'Real Brasileiro (PIX)', bal: 'R$ 0,00', net: 'Fiat Bridge' },",
        "        { sym: '$QXDR', name: 'Quantum Defense Token', bal: `${pts}.00 QXDR`, net: 'Nativo / PoD' },",
        "        { sym: 'USDT', name: 'Tether USD', bal: '0.00 USDT', net: 'ERC-20 / BEP-20' },",
        "        { sym: 'BTC', name: 'Bitcoin', bal: '0.00000 BTC', net: 'Bitcoin Network' },",
        "        { sym: 'ETH', name: 'Ethereum', bal: '0.0000 ETH', net: 'Ethereum Mainnet' },",
        "        { sym: 'SOL', name: 'Solana', bal: '0.000 SOL', net: 'Solana Mainnet' }",
        "    ];",
        "    grid.innerHTML = assets.map(a => `<div class='asset-card'><div><strong>${a.sym}</strong><small>${a.name}</small></div><div class='asset-val'>${a.bal}<small>${a.net}</small></div></div>`).join('');",
        "    wrap.style.display = 'block';",
        "}",
        "const _prevUnlock = unlockNativeVault;",
        "unlockNativeVault = async function() {",
        "    await _prevUnlock();",
        "    const txt = document.getElementById('vault-display').innerText;",
        "    const m = txt.match(/0xQXDR[A-Z0-9]+/);",
        "    renderWalletPortfolio(m ? m[0] : '');",
        "};",
        "const _prevRecover = recoverNativeVault;",
        "recoverNativeVault = async function(saveToDisk = false) {",
        "    await _prevRecover(saveToDisk);",
        "    const txt = document.getElementById('vault-display').innerText;",
        "    const m = txt.match(/0xQXDR[A-Z0-9]+/);",
        "    renderWalletPortfolio(m ? m[0] : '');",
        "};",
        "const _prevCreate = createNativeVault;",
        "createNativeVault = async function() {",
        "    await _prevCreate();",
        "    const txt = document.getElementById('vault-display').innerText;",
        "    const m = txt.match(/0xQXDR[A-Z0-9]+/);",
        "    renderWalletPortfolio(m ? m[0] : '');",
        "};",
        "const _prevLock = lockNativeVault;",
        "lockNativeVault = function() {",
        "    _prevLock();",
        "    renderWalletPortfolio('');",
        "};"
    ])
    if "PORTFÓLIO MULTICHAIN QUANTUM XDR" not in js:
        js += portfolio_js
        with open(js_path, "w", encoding="utf-8") as f:
            f.write(js)
    print("✅ Portfólio Multichain (BRL, $QXDR, USDT, BTC, ETH, SOL) integrado à carteira!")

def write_clean_readme():
    fence = "`" * 3
    lines = [
        "# QUANTUM XDR ($QXDR)",
        "",
        "Plataforma de defesa cibernética autônoma para uso residencial, familiar e corporativo, construída em Python com interface desktop nativa. O **QUANTUM XDR** reúne monitoramento de integridade de arquivos, detecção de intrusão em rede, resposta automatizada no firewall, proteção familiar e carteira Web3 de autocustódia em um único painel.",
        "",
        "---",
        "",
        "## Principais Módulos",
        "",
        "* **Monitor de Integridade de Arquivos (FIM SHA-512):** Calcula e vigia hashes criptográficos de arquivos e diretórios críticos do sistema, alertando imediatamente sobre modificações não autorizadas ou padrões de malware.",
        "* **Detector de Rede & Intrusão:** Inspeciona conexões ativas, portas expostas, dispositivos conectados na rede local (LAN/Wi-Fi) e tentativas de força bruta.",
        "* **Motor SOAR Híbrido (Windows & Linux):** Correlaciona eventos suspeitos e aplica regras de bloqueio diretamente no firewall nativo (`netsh advfirewall` no Windows e `ufw` no Linux), além de oferecer modo de quarentena instantânea.",
        "* **Escudo Familiar, Infantil & Redes Sociais:**",
        "  * Filtro DNS para bloqueio de domínios maliciosos, trackers e páginas nocivas na rede doméstica.",
        "  * Auditoria de processos em memória (`psutil`) contra keyloggers e *infostealers* que miram sessões de Discord, Steam e navegadores.",
        "  * Guarda Anti-Clipboard (`Ctrl+C`) contra malwares que alteram endereços de carteira ou injetam links de phishing.",
        "* **Quantum Vault ($QXDR / Multichain):** Carteira offline de autocustódia com derivação determinística de 12 palavras, criptografia local com `PBKDF2-HMAC-SHA512` (600.000 iterações) e visualização de ativos (`BRL`, `$QXDR`, `USDT`, `BTC`, `ETH`, `SOL`).",
        "* **Auditoria Forense & Alertas:** Registro cronológico de incidentes em JSON e disparo opcional de notificações via Discord, WhatsApp ou E-mail.",
        "",
        "---",
        "",
        "## Como Executar Localmente",
        "",
        "1. **Clone o repositório:**",
        f"   {fence}bash",
        "   git clone https://github.com",
        "   cd aegiscore-defense",
        f"   {fence}",
        "",
        "2. **Crie e ative o ambiente virtual:**",
        "   * **Windows (PowerShell):**",
        f"     {fence}powershell",
        "     python -m venv venv",
        "     .\\venv\\Scripts\\activate",
        f"     {fence}",
        "   * **Linux / macOS:**",
        f"     {fence}bash",
        "     python3 -m venv venv",
        "     source venv/bin/activate",
        f"     {fence}",
        "",
        "3. **Instale as dependências e inicie o sistema:**",
        f"   {fence}bash",
        "   pip install -r requirements.txt",
        "   python app.py",
        f"   {fence}",
        "",
        "> **Nota sobre Firewall:** Para que o motor SOAR aplique regras reais no firewall do Windows (`netsh`) ou Linux (`ufw`), execute o terminal com privilégios de Administrador ou `sudo`. Em modo de usuário padrão, o sistema opera com contenção lógica e registro forense sem interromper a execução.",
        "",
        "---",
        "",
        "## Privacidade e Segurança",
        "",
        "* **Processamento Local:** Toda a telemetria de hardware, hashes de arquivos, logs forenses e chaves da carteira permanecem exclusivamente na máquina do usuário.",
        "* **Autocustódia:** A frase semente de 12 palavras nunca é transmitida para servidores externos.",
        "",
        "---",
        "",
        "## Licença",
        "",
        "Distribuído sob a licença **MIT**. Consulte o arquivo `LICENSE` para mais detalhes.",
        "",
        "Desenvolvido por **Izael (Zael85)**."
    ]
    with open("README.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("✅ README.md atualizado com documentação limpa e autoral!")

if __name__ == "__main__":
    backup_readme()
    update_css_rounded()
    update_html_and_js()
    write_clean_readme()
    print("\n🎉 TUDO PRONTO PARA O GITHUB! Rode 'python app.py' para conferir o visual final.")

