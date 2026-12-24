"""Ejecuta una conversación simulada sin servicios externos."""
from pathlib import Path

from agent import Agent


def run():
    agent = Agent()
    user = "demo"
    results = agent.search(user, "El mapa del viento")
    for n, item in enumerate(results, 1):
        print(n, *(item[k] for k in ("title", "author", "edition", "year", "language", "format", "bytes")))
    number = input("Elige una edición (1–3): ").strip()
    if number not in {"1", "2", "3"}:
        raise SystemExit("Selección inválida")
    ticket = agent.request(user, results[int(number) - 1]["ref"])
    data = agent.receive(user, ticket, "POST")
    path = Path(f"muestra-{number}.epub")
    with path.open("xb") as file:
        file.write(data)
    print("Muestra guardada en", path)


if __name__ == "__main__":
    run()
