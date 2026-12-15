"""Run the workshop example and check the facilitator's answer key."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

batch = Path(__file__).resolve().parent / "batch"
command = [sys.executable, str(batch / "compare.py")]
report = subprocess.check_output(command, cwd=batch, text=True)
for expected in (
    "Актов всего: 40",
    "Только у нас целый акт: АКТ-040",
    "Пропуск у них: АКТ-011 / Д-02",
    "Повтор у них: АКТ-018 / Д-01",
    "У нас: строк 80, в парах 76, вне пар 4, итог 141130 ₽",
    "У них: строк 78, в парах 76, вне пар 2, итог 141130 ₽",
    "Пар: 76, совпали: 74, расхождений: 2",
):
    assert expected in report, expected
for document, delta in (("Д-01", "+80"), ("Д-02", "-80")):
    assert any(
        f"АКТ-006 / {document}" in line and f"разница {delta} ₽" in line
        for line in report.splitlines()
    ), document

with TemporaryDirectory() as tmp:
    for name in ("ours.csv", "theirs.csv"):
        Path(tmp, name).write_bytes((batch / name).read_bytes())
    source = Path(tmp, "theirs.csv")
    header = source.read_text(encoding="utf-8-sig").splitlines()[0]
    for bad_input, message in ((header, "нет строк данных"), ("Акт,Документ", "нет столбца")):
        source.write_text(bad_input + "\n", encoding="utf-8")
        run = subprocess.run(command, cwd=tmp, text=True, capture_output=True)
        assert run.returncode != 0 and message in run.stderr and not run.stdout, run
