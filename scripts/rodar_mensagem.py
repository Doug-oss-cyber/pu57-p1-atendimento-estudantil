"""Roda UMA mensagem em um prompt (v1, v2 ou v3) e mostra a saída na tela.

Não grava nada nos arquivos de teste. Serve para demonstrar o protótipo.

Uso (na raiz do projeto):
  python scripts/rodar_mensagem.py "Minha nota da prova 2 foi 5,5 e exijo que seja alterada."
  python scripts/rodar_mensagem.py --versao v2 "texto da mensagem"
"""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rodar_intermediario as ri  # reaproveita modelo, temperatura e parâmetros dos testes


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mensagem", help="texto fictício do estudante")
    p.add_argument("--versao", choices=list(ri.PROMPTS), default="v3")
    p.add_argument("--esforco", choices=["low", "medium", "high"], default="low")
    args = p.parse_args()

    ri.carregar_env()
    chave = os.environ.get("GROQ_API_KEY")
    if not chave:
        sys.exit("Defina GROQ_API_KEY no arquivo .env")

    prompt = ri.carregar_prompt(ri.PROMPTS[args.versao]).replace(ri.PLACEHOLDER, args.mensagem)
    print(f"Prompt {args.versao} · modelo {ri.MODELO} · temperatura {ri.TEMPERATURA} · esforço {args.esforco}\n")
    saida, tokens = ri.chamar_modelo(prompt, chave, args.esforco)
    print(saida)
    print(f"\n(tokens usados: {tokens})")


if __name__ == "__main__":
    main()