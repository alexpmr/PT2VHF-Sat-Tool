"""v1.10.1: satélites cadastrados à mão (nome, TLE e frequências), para lançamentos recentes que ainda não estão na
CelesTrak nem no SatNOGS (pedido do operador, 12/12/2026).

Os cadastros ficam em ``manual_satellites.json`` na pasta de dados do programa. Cada um vira uma órbita do catálogo
(categoria ``manual``) e, se tiver frequências, um transmissor no mesmo formato do SatNOGS, usado pelo Doppler/CAT.
Quando a CelesTrak passa a publicar o mesmo NORAD com um TLE mais novo, o oficial é usado e o cadastro fica só como
apelido de busca, até o operador apagá-lo.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .catalog import tle_catalog_number, tle_to_omm

FILE_NAME = "manual_satellites.json"
CATEGORY = "manual"
MODES = ("FM", "USB", "LSB", "CW", "AFSK", "BPSK", "FSK", "GMSK")
OLD_TLE_DAYS = 14


def tle_checksum(line: str) -> int:
    """Soma de verificação do TLE: dígitos somam o valor, '-' soma 1, o resto 0; módulo 10."""
    total = 0
    for ch in line[:68]:
        if ch.isdigit():
            total += int(ch)
        elif ch == "-":
            total += 1
    return total % 10


def parse_manual_tle(text: str, name: str = "") -> dict:
    """TLE colado (2 ou 3 linhas) → dict com name, line1, line2 e norad. Erros em ValueError, em português."""
    lines = [l.rstrip() for l in str(text or "").replace("\r", "\n").split("\n") if l.strip()]
    title = ""
    if len(lines) == 3 and not lines[0].lstrip().startswith("1 "):
        title = lines[0].strip()
        if title.startswith("0 "):
            title = title[2:].strip()
        lines = lines[1:]
    if len(lines) != 2:
        raise ValueError("Cole as duas linhas do TLE (a linha do nome é opcional).")
    one, two = (l.strip() for l in lines)
    if not (one.startswith("1 ") and two.startswith("2 ")):
        raise ValueError("A primeira linha do TLE começa com \"1 \" e a segunda com \"2 \".")
    if len(one) < 69 or len(two) < 69:
        raise ValueError("Cada linha do TLE tem 69 caracteres; confira se a linha não foi cortada.")
    one, two = one[:69], two[:69]
    for number, line in (("1", one), ("2", two)):
        if not line[68].isdigit() or tle_checksum(line) != int(line[68]):
            raise ValueError("Soma de verificação errada na linha {} do TLE.".format(number))
    if one[2:7] != two[2:7]:
        raise ValueError("As duas linhas do TLE têm números de catálogo diferentes.")
    norad = tle_catalog_number(one[2:7])
    if norad is None:
        raise ValueError("Número de catálogo inválido no TLE.")
    row = tle_to_omm({"NORAD_CAT_ID": norad, "OBJECT_NAME": "x", "TLE_LINE1": one, "TLE_LINE2": two})
    if not 0 < row["MEAN_MOTION"] < 20:
        raise ValueError("Movimento médio fora do normal no TLE.")
    final = (name or "").strip() or title
    if not final:
        raise ValueError("Informe o nome do satélite.")
    return {"name": final[:40], "line1": one, "line2": two, "norad": str(norad)}


def _mhz(value, label: str):
    text = str(value or "").strip().replace(",", ".")
    if not text:
        return None
    try:
        mhz = Decimal(text)
    except InvalidOperation:
        raise ValueError("{} inválida: use MHz, ex.: 145.925".format(label)) from None
    if not Decimal("1") <= mhz <= Decimal("30000"):
        raise ValueError("{} fora da faixa (1 a 30000 MHz).".format(label))
    return str(mhz.normalize())


def make_record(name: str, tle_text: str, downlink="", uplink="", mode="FM", ctcss="") -> dict:
    record = parse_manual_tle(tle_text, name)
    record["downlink_mhz"] = _mhz(downlink, "Descida")
    record["uplink_mhz"] = _mhz(uplink, "Subida")
    if record["uplink_mhz"] and not record["downlink_mhz"]:
        raise ValueError("Informe a descida junto com a subida.")
    mode = str(mode or "FM").strip().upper()
    record["mode"] = mode if mode in MODES else "FM"
    tone = str(ctcss or "").strip().replace(",", ".")
    if tone:
        try:
            value = Decimal(tone)
        except InvalidOperation:
            raise ValueError("CTCSS inválido: use Hz, ex.: 67.0") from None
        if not Decimal("60") <= value <= Decimal("260"):
            raise ValueError("CTCSS fora da faixa (60 a 260 Hz).")
        tone = str(value)
    record["ctcss"] = tone
    return record


def orbit_row(record: dict) -> dict:
    row = tle_to_omm({"NORAD_CAT_ID": int(record["norad"]), "OBJECT_NAME": record["name"],
                      "TLE_LINE1": record["line1"], "TLE_LINE2": record["line2"]})
    row["CATEGORIES"] = [CATEGORY]
    row["MANUAL"] = True
    return row


def epoch_age_days(record: dict, now: datetime | None = None) -> float:
    epoch = datetime.strptime(orbit_row(record)["EPOCH"], "%Y-%m-%dT%H:%M:%S.%f").replace(tzinfo=timezone.utc)
    return ((now or datetime.now(timezone.utc)) - epoch).total_seconds() / 86400


def transmitters(record: dict) -> list[dict]:
    """Frequências manuais no formato dos transmissores do SatNOGS (Hz inteiros)."""
    if not record.get("downlink_mhz"):
        return []
    hz = lambda mhz: int(Decimal(mhz) * 1_000_000)
    up = record.get("uplink_mhz")
    description = "Manual · " + record.get("mode", "FM")
    if record.get("ctcss"):
        description += " · CTCSS " + record["ctcss"] + " Hz"
    return [{"uuid": "manual-" + str(record["norad"]), "description": description,
             "mode": record.get("mode", "FM"), "type": "Transceiver" if up else "Transmitter",
             "status": "active", "alive": True, "downlink_low": hz(record["downlink_mhz"]),
             "uplink_low": hz(up) if up else None, "invert": False, "manual": True}]


def load(data_dir: Path) -> list[dict]:
    file = Path(data_dir) / FILE_NAME
    try:
        data = json.loads(file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return [r for r in data if isinstance(r, dict) and r.get("norad") and r.get("line1") and r.get("line2")] \
        if isinstance(data, list) else []


def save(data_dir: Path, records: list[dict]) -> None:
    folder = Path(data_dir)
    folder.mkdir(parents=True, exist_ok=True)
    tmp = folder / (FILE_NAME + ".tmp")
    tmp.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(folder / FILE_NAME)


def upsert(data_dir: Path, record: dict) -> list[dict]:
    records = [r for r in load(data_dir) if str(r["norad"]) != str(record["norad"])]
    record = dict(record, added=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    records.append(record)
    save(data_dir, records)
    return records


def remove(data_dir: Path, norad) -> list[dict]:
    records = [r for r in load(data_dir) if str(r["norad"]) != str(norad)]
    save(data_dir, records)
    return records


def manual_transmitters(data_dir: Path, norad) -> list[dict]:
    for record in load(data_dir):
        if str(record["norad"]) == str(norad):
            return transmitters(record)
    return []


def merge_into(objects: list[dict], records: list[dict]) -> list[dict]:
    """Soma os cadastros manuais ao catálogo baixado. TLE oficial mais novo vence; o nome manual vira apelido."""
    output = {str(o.get("NORAD_CAT_ID")): o for o in objects if isinstance(o, dict) and o.get("NORAD_CAT_ID")}
    for record in records:
        try:
            manual = orbit_row(record)
        except (KeyError, ValueError):
            continue
        ident = str(manual["NORAD_CAT_ID"])
        official = output.get(ident)
        if official and not official.get("MANUAL"):
            categories = sorted(set(official.get("CATEGORIES", ["amateur"])) | {CATEGORY})
            if str(official.get("EPOCH", "")) > manual["EPOCH"]:
                names = [n for n in dict.fromkeys(list(official.get("ALT_NAMES", [])) + [record["name"]])
                         if n and n != official.get("OBJECT_NAME")]
                output[ident] = dict(official, CATEGORIES=categories, ALT_NAMES=names, MANUAL_SUPERSEDED=True)
                continue
            names = [n for n in dict.fromkeys([official.get("OBJECT_NAME")] + list(official.get("ALT_NAMES", [])))
                     if n and n != record["name"]]
            manual = dict(manual, CATEGORIES=categories, ALT_NAMES=names)
        output[ident] = manual
    return list(output.values())
