"""Compare committed NVDM values by (group, name) across two snapshots."""

from dataclasses import dataclass
import hashlib
from pathlib import Path

from xm4_optimizer.nvdm.parser import parse_nvdm_image

from .backup import TOTAL_SIZE, read_nvdm
from .events import Reporter


@dataclass(frozen=True)
class Comparison:
    reference: Path
    unchanged: int
    added: list[tuple[str, str]]
    removed: list[tuple[str, str]]
    changed: list[tuple[str, str]]


def _active_records(data: bytes):
    if len(data) != TOTAL_SIZE or data[:4] != b"NVDM":
        raise ValueError("Expected a 512 KiB WH-1000XM4 NVDM backup.")
    parsed = parse_nvdm_image(data, strict=True)
    if parsed.corrupted_items or not parsed.active_items:
        raise ValueError("Cannot verify the active records in this NVDM image.")
    return {key: (item.header.data_type, item.value) for key, item in parsed.active_items.items()}


def compare_backup(mac: str, reference: Path, report: Reporter) -> Comparison:
    with reference.open("rb") as file:
        data = file.read(TOTAL_SIZE + 1)
    sidecar = reference.with_name(reference.name + ".sha256")
    if sidecar.exists():
        fields = sidecar.read_text(encoding="utf-8").split()
        if not fields or fields[0].lower() != hashlib.sha256(data).hexdigest():
            raise ValueError("Backup file does not match its SHA-256 sidecar.")
    before = _active_records(data)
    report.check_cancel()
    current = _active_records(read_nvdm(mac, report))
    report.check_cancel()
    common = before.keys() & current.keys()
    changed = sorted(key for key in common if before[key] != current[key])
    return Comparison(reference, len(common) - len(changed), sorted(current.keys() - before.keys()),
                      sorted(before.keys() - current.keys()), changed)
