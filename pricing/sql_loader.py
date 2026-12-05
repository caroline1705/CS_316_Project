from pathlib import Path


def load_queries(filepath):
    queries = {}
    name = None
    lines = []

    for line in Path(filepath).read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("-- name:"):
            if name is not None:
                queries[name] = "\n".join(lines).strip()

            name = line.split(":", 1)[1].strip()
            lines = []
        else:
            lines.append(line)

    if name is not None:
        queries[name] = "\n".join(lines).strip()

    return queries