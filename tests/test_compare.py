import hashlib

import pytest
from xm4_optimizer.nvdm.parser import serialize_nvdm_partition

from xm4gui.engine import compare
from xm4gui.engine.events import Reporter


def image(items):
    return serialize_nvdm_partition(items).ljust(compare.TOTAL_SIZE, b"\xff")


def test_compare_reads_headset_and_returns_names(tmp_path, monkeypatch):
    reference = tmp_path / "before.bin"
    baseline = image([("config", "keep", b"A"), ("config", "edit", b"B"), ("BT", "remove", b"C")])
    reference.write_bytes(baseline)
    reference.with_suffix(".bin.sha256").write_text(hashlib.sha256(baseline).hexdigest())
    current = image([("config", "keep", b"A"), ("config", "edit", b"private-test-value"),
                     ("config", "new", b"D")])
    calls = []
    def read(mac, report):
        calls.append(mac)
        return current
    monkeypatch.setattr(compare, "read_nvdm", read)
    result = compare.compare_backup("headset", reference, Reporter())
    assert calls == ["headset"]
    assert result.unchanged == 1
    assert result.changed == [("config", "edit")]
    assert result.removed == [("BT", "remove")]
    assert result.added == [("config", "new")]
    assert "private-test-value" not in repr(result)
    assert reference.read_bytes() == baseline


@pytest.mark.parametrize("bad_sidecar", [True, False])
def test_bad_reference_fails_before_connect(tmp_path, monkeypatch, bad_sidecar):
    reference = tmp_path / "bad.bin"
    reference.write_bytes(image([("config", "eq", b"A")]) if bad_sidecar else b"firmware")
    if bad_sidecar:
        reference.with_suffix(".bin.sha256").write_text("0" * 64)
    monkeypatch.setattr(compare, "read_nvdm", lambda *args: pytest.fail("unexpected Bluetooth read"))
    with pytest.raises(ValueError):
        compare.compare_backup("headset", reference, Reporter())
