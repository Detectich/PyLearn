"""python -m practice.run_checks [--offline] [--output reports/practice]."""

import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Сетевые выборки только собрать, не выполнять",
    )
    parser.add_argument("--output", type=Path, default=Path("reports/practice"))
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    log = []
    failures = []

    def run(arguments, expected=0, env=None):
        result = subprocess.run(
            [sys.executable, "-m", "pytest", *arguments],
            cwd=root,
            capture_output=True,
            text=True,
            env=env,
        )
        content = result.stdout + result.stderr
        log.append("$ python -m pytest " + " ".join(arguments) + "\n" + content)
        (output / "commands.txt").write_text("\n".join(log))
        if result.returncode != expected:
            failures.append((arguments, result.returncode))
        print(
            f"exit={result.returncode} expected={expected}: " + " ".join(arguments),
            flush=True,
        )
        return content

    for command in [
        ["--co", "-q"],
        ["--fixtures", "-q"],
        ["--markers"],
        ["--setup-plan", "-q"],
    ]:
        run(command)
    run(["-q", "-k", "auth", *(["--co"] if args.offline else [])])
    stop = run(["-q", "practice/test_stop.py", "-x"], expected=1)
    assert "1 failed" in stop and "RuntimeError" not in stop
    run(["-q", "practice/test_marks.py"])
    run(
        ["-q", "practice/test_marks.py"],
        env={**os.environ, "RUN_OPTIONAL_PRACTICE": "1"},
    )
    run(["-q", "practice/test_retry.py"])
    run(
        [
            "-q",
            "practice/test_soft_assertions.py",
            "--alluredir=" + str(output / "soft-results"),
        ],
        expected=1,
    )
    for expression in ["smoke", "smoke or api", "not slow", "ui or db", "not api"]:
        run(
            [
                "-q",
                "-m",
                expression,
                "tests",
                "practice/test_marks.py",
                *(["--co"] if args.offline else []),
            ]
        )
    with tempfile.TemporaryDirectory() as directory:
        temporary = Path(directory)
        config = temporary / "pytest.ini"
        config.write_text("[pytest]\n")
        test = temporary / "test_unknown.py"
        test.write_text(
            "import pytest\n@pytest.mark.lesson_unknown\ndef test_mark():\n    assert True\n"
        )
        before = run(["-q", "-c", str(config), str(test)])
        assert "PytestUnknownMarkWarning" in before
        config.write_text(
            "[pytest]\nmarkers =\n    lesson_unknown: registered example\n"
        )
        after = run(["-q", "-c", str(config), str(test), "--strict-markers"])
        assert "PytestUnknownMarkWarning" not in after
    if failures:
        print("Unexpected outcomes:", failures)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
