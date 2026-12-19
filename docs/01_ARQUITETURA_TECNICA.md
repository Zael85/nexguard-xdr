# 🏗️ 01. Arquitetura Técnica & Motores de Defesa

## 1. Visão Geral da Engenharia
O **NexGuard XDR** opera sob uma arquitetura modular desacoplada em Python, dividida em três camadas:
- **Camada de Sensores & Daemon 24/7 (`core/` + Thread Autônoma):** Coleta telemetria de hardware (temperatura da CPU, carga, RAM, I/O de rede, processos) e executa ciclos contínuos de auditoria em segundo plano.
- **Camada de Orquestração & API (`app.py`):** Servidor local REST de baixa latência (`127.0.0.1:5050`) que processa eventos, grava logs forenses imutáveis em JSON e aciona regras nativas de firewall.
- **Camada de Experiência & Comando (`ui/` + PyWebView):** Janela desktop nativa sem bordas (*frameless*), redimensionável, equipada com *Smart Cyber-Tooltips*, Osciloscópio Multi-Canal (3 ondas independentes) e áudio sintético.

## 2. Especificação dos Módulos
- **FIM Pós-Quântico (`core/fim/monitor.py`):** Verificação determinística via SHA-512 (512 bits) contra adulteração de arquivos críticos e cofres locais.
- **Bruteforce & Socket Shield (`core/intrusion_detector/detector.py`):** Inspeção em tempo real de conexões ativas (`ESTABLISHED`, `LISTEN`, `SYN_RECV`), identificação de PID e monitoramento de portas críticas (`22`, `23`, `445`, `3389`, `4444`, `5900`).
- **Motor SOAR & Quarentena (`core/soar/responder.py`):** Resposta automatizada multiplataforma via `netsh advfirewall` (Windows) ou `ufw` (Linux), com quarentena de host em 1 clique.
- **Carteira Nativa Pós-Quântica (`core/quantum_vault.py`):** Desenvolvida em **Python Puro** (zero dependências externas: `secrets`, `hashlib`, `hmac`, `os.urandom`), utilizando `PBKDF2-HMAC-SHA512` (600.000 iterações) e `HMAC-SHA512`.
- **Escudo Anti-Clipper & Shield Browser:** Monitoramento ao vivo da área de transferência (`ctypes` nativo) contra sequestro de endereços cripto e navegador embutido com bloqueio de anúncios e *phishing*.
