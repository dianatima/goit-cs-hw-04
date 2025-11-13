from pathlib import Path
import time
from typing import List, Dict

import threading_version as tv
import multiprocessing_version as mp


def list_txt_files(data_dir: Path) -> List[str]:
    return [str(p) for p in data_dir.glob("*.txt")]


def timed(fn, *args, **kwargs):
    t0 = time.time()
    res = fn(*args, **kwargs)
    return res, time.time() - t0


def pretty_print(title: str, results: Dict[str, List[str]], elapsed: float):
    print(f"\n{title}")
    for k, v in results.items():
        print(f"  {k}: {v}")
    print(f"{elapsed:.3f}s")


def main():
    BASE = Path(__file__).parent.resolve()
    DATA = BASE / "data"

    keywords = ["threading", "multiprocessing", "process"]

    files = list_txt_files(DATA)
    if not files:
        print("Папка 'data' порожня або немає .txt файлів.")
        return

    # threading
    t_results, t_time = timed(tv.search, files, keywords, 4)
    pretty_print(" Threading results:", t_results, t_time)

    # multiprocessing
    m_results, m_time = timed(mp.search, files, keywords, 4)
    pretty_print(" Multiprocessing results:", m_results, m_time)

    # підсумок
    print("\n Порівняння:")
    print(f"  Threading:      {t_time:.3f}s")
    print(f"  Multiprocessing:{m_time:.3f}s")
    if t_time < m_time:
        print(" Швидше: THREADING")
    elif m_time < t_time:
        print(" Швидше: MULTIPROCESSING")
    else:
        print(" Однаково")


if __name__ == "__main__":
    main()
