import os
import threading
from collections import defaultdict
from typing import Dict, List


def _search_chunk(files: List[str], keywords: List[str], out: Dict[str, List[str]], lock: threading.Lock):
    local = defaultdict(list)
    for path in files:
        try:
            with open(path, "r", encoding="utf-8") as f:
                txt = f.read().lower()
            for kw in keywords:
                if kw.lower() in txt:
                    local[kw].append(os.path.basename(path))
        except Exception as e:
            pass

    with lock:
        for k, v in local.items():
            out[k].extend(v)


def search(files: List[str], keywords: List[str], num_threads: int = 4) -> Dict[str, List[str]]:
    files = list(files)
    if not files:
        return {k: [] for k in keywords}

    num_threads = max(1, min(num_threads, len(files)))
    chunk = max(1, len(files) // num_threads)

    lock = threading.Lock()
    results: Dict[str, List[str]] = {k: [] for k in keywords}
    threads: List[threading.Thread] = []

    for i in range(num_threads):
        part = files[i * chunk : (i + 1) * chunk]
        if not part:
            continue
        t = threading.Thread(target=_search_chunk, args=(part, keywords, results, lock))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    return results
