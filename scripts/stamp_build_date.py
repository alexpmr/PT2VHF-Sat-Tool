"""Grava em sat_tool/_build_date.py o dia em que esta versão está sendo gerada (horário de Brasília).

O programa mostra a data entre parênteses ao lado da versão. Rodar antes do PyInstaller.
Uso: python scripts/stamp_build_date.py [AAAA-MM-DD]
"""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

BRASILIA = timezone(timedelta(hours=-3))  # sem horário de verão desde 2019
TARGET = Path(__file__).resolve().parents[1] / "sat_tool" / "_build_date.py"


def main(argv: list[str]) -> int:
    date = argv[1] if len(argv) > 1 else datetime.now(BRASILIA).strftime("%Y-%m-%d")
    datetime.strptime(date, "%Y-%m-%d")  # valida
    TARGET.write_text(f'BUILD_DATE = "{date}"\n', encoding="utf-8")
    print(f"BUILD_DATE = {date} -> {TARGET}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
