import os, glob

def clean_and_humanize_repo():
    print("Auditando e humanizando textos do repositorio QUANTUM XDR...")

    clean_readme = "\n".join([
        "# QUANTUM XDR (`$QXDR`)",
        "",
        "[![License: MIT](https://shields.io)](LICENSE)",
        "[![Version](https://shields.io)]()",
        "[![Platform](https://shields.io)]()",
        "[![Python](https://shields.io)]()",
        "",
        "Suíte desktop de monitoramento, resposta a incidentes e proteção doméstica/corporativa desenvolvida em **Python**, **Flask** e **pywebview**.",
        "",
        "O projeto reúne em uma única interface ferramentas de integridade de arquivos, inspeção de rede, bloqueio automatizado de firewall, proteção familiar/gamer e carteira local de autocustódia.",
        "",
        "---",
        "",
        "## O que o sistema faz na prática",
        "",
        "* **Integridade de Arquivos (FIM):** Calcula e compara hashes `SHA-512` dos arquivos críticos do projeto para detectar modificações não autorizadas.",
        "* **Detecção de Rede & Intrusão:** Monitora conexões ativas, portas abertas e dispositivos na rede local (`psutil` / sockets).",
        "* **Resposta Automatizada (SOAR Híbrido):** Executa bloqueios reais no firewall do sistema operacional (`netsh advfirewall` no Windows e `ufw` no Linux) e registra eventos em trilha forense.",
        "* **Escudo Familiar, Infantil & Gamer:**",
        "  * Filtro DNS local contra domínios nocivos e phishing.",
        "  * Auditoria de processos em execução contra keyloggers e *infostealers* (protegendo sessões de Steam, EA/Origin, Discord e navegadores).",
        "  * Guarda automática da área de transferência (`Ctrl+C`) contra malwares *clippers*.",
        "* **Quantum Vault (`$QXDR`):**",
        "  * Carteira local offline com derivação determinística de 12 palavras (`PBKDF2-HMAC-SHA512`, 600.000 iterações).",
        "  * Cotações em tempo real (`BTC`, `ETH`, `SOL`, `USDT`, `BRL`), envio, recebimento via QR Code, extrato assinado e verificador de URLs Web3.",
        "",
        "---",
        "",
        "## Como executar",
        "",
        "### Opção 1: Executável pronto (Windows)",
        "Baixe o arquivo **`Quantum_XDR.exe`** na aba [Releases](https://github.com) e execute diretamente.",
        "",
        "### Opção 2: Via código-fonte (Windows e Linux)",
        "```bash",
        "git clone https://github.com",
        "cd quantum-xdr",
        "python -m venv venv",
        "# Windows: .\\venv\\Scripts\\activate | Linux: source venv/bin/activate",
        "pip install -r requirements.txt",
        "python app.py",
        "```",
        "",
        "---",
        "",
        "## Estrutura do projeto",
        "",
        "* `app.py` — Servidor local Flask, APIs REST e janela desktop nativa (`pywebview`).",
        "* `core/fim/` — Motor de integridade de arquivos (`SHA-512`).",
        "* `core/intrusion_detector/` — Análise de conexões e tráfego de rede.",
        "* `core/soar/` — Motor de resposta e bloqueio no firewall (`netsh` / `ufw`).",
        "* `core/family_shield.py` — Proteção de processos, filtro DNS e guarda de área de transferência.",
        "* `core/quantum_vault.py` — Geração e recuperação criptográfica da carteira local.",
        "* `ui/` — Interface HTML, CSS (temas e vidro translúcido) e JavaScript.",
        "",
        "---",
        "",
        "## Autor & Licença",
        "",
        "Desenvolvido por **Izael Rodrigues ([Zael85](https://github.com))** sob a licença [MIT](LICENSE)."
    ])
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(clean_readme + "\n")

    for doc_file in glob.glob("docs/*.md"):
        with open(doc_file, "r", encoding="utf-8") as f:
            txt = f.read()
        txt = txt.replace("NexGuard XDR", "QUANTUM XDR").replace("nexguard-xdr", "quantum-xdr")
        txt = txt.replace("AegisCore", "QUANTUM XDR").replace("$NXG", "$QXDR").replace("v4.4.1", "v7.0")
        with open(doc_file, "w", encoding="utf-8") as f:
            f.write(txt)

    print("README.md e docs/ limpos e atualizados com sucesso!")

if __name__ == "__main__":
    clean_and_humanize_repo()
