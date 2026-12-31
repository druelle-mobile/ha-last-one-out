"""Run the scenarios, each in its own process.

python tests/run.py                 all of them
python tests/run.py restart         only those with "restart" in their name
python tests/run.py --jobs 4        fewer at the same time (slow computer)
"""

import argparse
import asyncio
import logging
import os
import subprocess
import sys
import tempfile
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from homeassistant.const import __version__

import scenarios
from house import BLUEPRINT_FILE, House

# Started first, so that they do not hold up the end.
SLOW = ["test_real_one_minute_delay", "test_reload_caused_by_another_automation"]


async def run_one(name: str, blueprint: Path) -> bool:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as config_dir:
        house = House(Path(config_dir), blueprint)
        try:
            await getattr(scenarios, name)(house)
            assert not house.disarm_calls, "the alarm was disarmed"
        except Exception:  # noqa: BLE001 - any error is a failed scenario
            traceback.print_exc()
            return False
        finally:
            await house.stop()
    return True


def run_in_process(name: str, blueprint: Path) -> bool:
    command = [sys.executable, __file__, "--one", name, "--blueprint", str(blueprint)]
    result = subprocess.run(
        command, check=False, capture_output=True, text=True, errors="replace"
    )
    passed = result.returncode == 0
    print("PASS" if passed else "FAIL", name, flush=True)
    if not passed:
        print(result.stdout + result.stderr, flush=True)
    return passed


def main() -> int:
    parser = argparse.ArgumentParser(description="Test the blueprint.")
    parser.add_argument("filter", nargs="?", default="")
    parser.add_argument("--jobs", type=int, default=min(8, os.cpu_count() or 1))
    parser.add_argument("--blueprint", type=Path, default=BLUEPRINT_FILE)
    parser.add_argument("--one", help=argparse.SUPPRESS)
    args = parser.parse_args()

    if args.one:
        logging.basicConfig(level=logging.ERROR)
        # The default loop on Windows does not suit Home Assistant's DNS library.
        with asyncio.Runner(loop_factory=asyncio.SelectorEventLoop) as runner:
            passed = runner.run(run_one(args.one, args.blueprint.resolve()))
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(0 if passed else 1)  # do not wait for Home Assistant's threads

    names = [n for n in dir(scenarios) if n.startswith("test_") and args.filter in n]
    if not names:
        print(f"No scenario matches {args.filter!r}")
        return 1
    names.sort(key=lambda name: name not in SLOW)

    print(f"Home Assistant {__version__}, {len(names)} scenarios")
    with ThreadPoolExecutor(args.jobs) as pool:
        results = list(pool.map(lambda n: run_in_process(n, args.blueprint), names))
    print(f"{sum(results)} of {len(results)} passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
