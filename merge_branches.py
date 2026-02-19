#!/usr/bin/env python3
"""
Script para realizar merge de múltiplas branches listadas num ficheiro.

Uso:
    python merge_branches.py <branch_destino>

O script lê o ficheiro 'branches2merge.txt' (uma branch por linha),
faz checkout na branch destino e realiza o merge de cada branch.
Caso haja conflito, o merge é cancelado. O resultado é registado
no ficheiro 'resultado.log'.
"""

import subprocess
import sys
import os
from datetime import datetime


def run_git(*args):
    """Executa um comando git e retorna (returncode, stdout, stderr)."""
    result = subprocess.run(
        ["git"] + list(args),
        capture_output=True,
        text=True,
    )
    return result.returncode, result.stdout.strip(), result.stderr.strip()


def main():
    if len(sys.argv) != 2:
        print(f"Uso: python {os.path.basename(__file__)} <branch_destino>")
        sys.exit(1)

    branch_destino = sys.argv[1]
    ficheiro_branches = "branches2merge.txt"
    ficheiro_log = "resultado.log"

    # Verificar se o ficheiro de branches existe
    if not os.path.isfile(ficheiro_branches):
        print(f"Erro: ficheiro '{ficheiro_branches}' não encontrado.")
        sys.exit(1)

    # Ler branches do ficheiro
    with open(ficheiro_branches, "r") as f:
        branches = [linha.strip() for linha in f if linha.strip()]

    if not branches:
        print(f"Erro: ficheiro '{ficheiro_branches}' está vazio.")
        sys.exit(1)

    # Fazer checkout na branch destino
    rc, out, err = run_git("checkout", branch_destino)
    if rc != 0:
        print(f"Erro ao fazer checkout na branch '{branch_destino}': {err}")
        sys.exit(1)

    log_lines = []
    log_lines.append(f"Execução iniciada em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    log_lines.append(f"Branch destino: {branch_destino}")
    log_lines.append(f"Branches a processar: {len(branches)}")
    log_lines.append("-" * 60)

    sucesso = []
    conflito = []

    for branch in branches:
        log_lines.append(f"\nA processar branch: {branch}")

        # Tentar fazer merge com --no-ff e mensagem personalizada
        mensagem = f"Merge com a branch {branch}"
        rc, out, err = run_git(
            "merge", branch, "--no-ff", "-m", mensagem
        )

        if rc == 0:
            log_lines.append(f"  SUCESSO: merge realizado com sucesso.")
            sucesso.append(branch)
        else:
            log_lines.append(f"  CONFLITO: merge com conflitos detectados. A cancelar merge.")
            # Cancelar o merge com conflito
            run_git("merge", "--abort")
            conflito.append(branch)

    # Resumo
    log_lines.append("\n" + "=" * 60)
    log_lines.append("RESUMO DA EXECUÇÃO")
    log_lines.append("=" * 60)

    log_lines.append(f"\nMerges com sucesso ({len(sucesso)}):")
    if sucesso:
        for b in sucesso:
            log_lines.append(f"  - {b}")
    else:
        log_lines.append("  Nenhum")

    log_lines.append(f"\nMerges com conflito - não realizados ({len(conflito)}):")
    if conflito:
        for b in conflito:
            log_lines.append(f"  - {b}")
    else:
        log_lines.append("  Nenhum")

    log_lines.append(f"\nExecução finalizada em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Escrever ficheiro de log
    log_content = "\n".join(log_lines) + "\n"
    with open(ficheiro_log, "w") as f:
        f.write(log_content)

    # Mostrar resumo no terminal
    print(log_content)
    print(f"Log guardado em: {ficheiro_log}")


if __name__ == "__main__":
    main()
