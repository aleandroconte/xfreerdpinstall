#!/usr/bin/env python3
"""
install_xfreerdp.py
Installa xfreerdp su Kali Linux se non è già presente.
  1. Controlla se xfreerdp è già installato
  2. apt update
  3. apt install freerdp2-x11 -y
"""

import os
import sys
import subprocess
import getpass

# ───────────────────────────────────────────────────────────────────────────────

BOLD   = "\033[1m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
CYAN   = "\033[96m"
RESET  = "\033[0m"

def banner():
    print(f"""
{CYAN}{BOLD}╔══════════════════════════════════════════╗
║       xfreerdp Installer - Kali          ║
║   controlla · aggiorna · installa        ║
╚══════════════════════════════════════════╝{RESET}
""")

def log(msg: str):
    print(f"{GREEN}[+]{RESET} {msg}")

def warn(msg: str):
    print(f"{YELLOW}[!]{RESET} {msg}")

def err(msg: str):
    print(f"{RED}[-]{RESET} {msg}")

def section(title: str):
    print(f"\n{BOLD}{CYAN}── {title} {'─' * (40 - len(title))}{RESET}")

# ─── ESECUZIONE COMANDI ────────────────────────────────────────────────────────

def run_sudo(cmd: str, password: str, check=True) -> subprocess.CompletedProcess:
    """Esegue un comando con sudo -S, output in tempo reale."""
    print(f"  {YELLOW}${RESET} sudo {cmd}")
    process = subprocess.Popen(
        f"sudo -S {cmd}", shell=True, text=True,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        env=os.environ.copy()
    )
    process.stdin.write(password + "\n")
    process.stdin.flush()
    process.stdin.close()

    for line in process.stdout:
        print(f"    {line}", end="")
    process.wait()

    if check and process.returncode != 0:
        err(f"Comando fallito (exit {process.returncode}): {cmd}")
        sys.exit(process.returncode)
    return subprocess.CompletedProcess(cmd, process.returncode)

# ─── INPUT UTENTE ──────────────────────────────────────────────────────────────

def ask_sudo_password() -> str:
    print(f"\n{BOLD}Password sudo{RESET}")
    while True:
        password = getpass.getpass("  Inserisci la password sudo: ")
        result = subprocess.run(
            "sudo -S true",
            input=password + "\n",
            shell=True, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        if result.returncode == 0:
            log("Password sudo verificata.")
            return password
        warn("Password errata, riprova.")

# ─── STEP 1: Controlla se già installato ──────────────────────────────────────

def check_already_installed() -> bool:
    section("STEP 1 — Verifica installazione esistente")
    result = subprocess.run(
        ["which", "xfreerdp"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    if result.returncode == 0:
        path = result.stdout.strip()
        log(f"xfreerdp è già installato: {path}")

        # Mostra anche la versione
        ver = subprocess.run(
            ["xfreerdp", "--version"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
        )
        if ver.stdout.strip():
            log(f"Versione: {ver.stdout.strip().splitlines()[0]}")

        return True

    log("xfreerdp non trovato. Procedo con l'installazione.")
    return False

# ─── STEP 2: apt update ───────────────────────────────────────────────────────

def step_apt_update(password: str):
    section("STEP 2 — Aggiornamento lista pacchetti (apt update)")
    log("Aggiorno i repository...")
    run_sudo("apt update", password)
    log("Lista pacchetti aggiornata.")

# ─── STEP 3: apt install freerdp2-x11 ────────────────────────────────────────

def step_install(password: str):
    section("STEP 3 — Installazione freerdp2-x11")
    log("Il pacchetto 'freerdp2-x11' fornisce il comando xfreerdp...")
    run_sudo("apt install freerdp2-x11 -y", password)
    log("Installazione completata.")

    # Verifica finale
    result = subprocess.run(["which", "xfreerdp"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode == 0:
        log(f"xfreerdp disponibile in: {result.stdout.strip()}")
    else:
        warn("xfreerdp non trovato nel PATH dopo l'installazione. "
             "Prova ad aprire un nuovo terminale o verifica con: apt list --installed | grep freerdp")

# ─── RIEPILOGO ────────────────────────────────────────────────────────────────

def summary(already_installed: bool):
    section("RIEPILOGO")
    if already_installed:
        print(f"\n  {GREEN}✔{RESET} xfreerdp era già installato, nessuna azione necessaria.\n")
    else:
        print(f"""
  {GREEN}✔{RESET} apt update eseguito
  {GREEN}✔{RESET} freerdp2-x11 installato
  {GREEN}✔{RESET} xfreerdp disponibile

  {YELLOW}Esempio di utilizzo:{RESET}
    xfreerdp /v:<IP> /u:<utente> /p:<password> /dynamic-resolution
""")

# ─── MAIN ─────────────────────────────────────────────────────────────────────

def main():
    banner()

    already_installed = check_already_installed()

    if already_installed:
        summary(already_installed)
        sys.exit(0)

    password = ask_sudo_password()
    step_apt_update(password)
    step_install(password)
    summary(already_installed)

if __name__ == "__main__":
    main()
