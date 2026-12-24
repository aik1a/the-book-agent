"""Non-interactive interface for local samples and approved metadata."""
import argparse
import json
import os
import subprocess

from pathlib import Path

from agent import Agent
from sample import TITLE
from transport import lookup


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("search").add_argument("query")
    commands.add_parser("show").add_argument("id")
    export = commands.add_parser("export")
    export.add_argument("id")
    export.add_argument("--output-dir", type=Path, default=Path.cwd())
    args = parser.parse_args()
    mode = os.environ.get("BOOK_MODE", "mock")
    if mode != "mock":
        if mode not in ("direct", "tor"):
            parser.error("BOOK_MODE inválido")
        if args.command == "export":
            parser.error("Exportación disponible solo para muestras locales")
        try:
            return lookup(mode, args.command, args.query if args.command == "search" else args.id)
        except (OSError, ValueError, subprocess.SubprocessError, RecursionError):
            parser.error("Catálogo no disponible o inválido. Sin reintentos.")
    agent = Agent()
    user = "local-demo"
    # Years uniquely identify these three fixtures across CLI invocations.
    # Never expose session references or tickets to the model.
    try:
        items = agent.search(user, getattr(args, "query", TITLE))
    except ValueError as exc:
        parser.error(str(exc))
    rows = []
    for item in items:
        ref = item.pop("ref")
        item["id"] = str(item["year"])
        if args.command == "search":
            rows.append(item)
        elif item["id"] == args.id:
            if args.command == "export":
                path = args.output_dir / f"muestra-{item['year']}.epub"
                data = agent.receive(user, agent.request(user, ref), "POST")
                try:
                    with path.open("xb") as out:
                        out.write(data)
                except OSError as exc:
                    parser.error(str(exc))
                item["path"] = str(path.absolute())
            return item
    if args.command != "search":
        parser.error("Edición desconocida")
    return rows


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=False))
