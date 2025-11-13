import os
from multiprocessing import Process, Manager
from typing import Dict, List


def _search_chunk(files: List[str], keywords: List[str], shared_dict):
    local = {k: [] for k in keywords}
    for path in files:
        try:
            with open(path, "r", encoding="utf-8") as f:
                txt = f.read().lower()
            for k in keywords:
                if k.lower() in txt:
                    local[k].append(os.path.basename(path))
        except Exception:
            pass

    for k, lst in local.items():
        shared_dict[k].extend(lst)


def search(files: List[str], keywords: List[str], num_procs: int = 4) -> Dict[str, List[str]]:
    files = list(files)
    if not files:
        return {k: [] for k in keywords}

    num_procs = max(1, min(num_procs, len(files)))
    chunk = max(1, len(files) // num_procs)

    with Manager() as m:
        shared = m.dict({k: m.list() for k in keywords})
        procs: List[Process] = []

        for i in range(num_procs):
            part = files[i * chunk : (i + 1) * chunk]
            if not part:
                continue
            p = Process(target=_search_chunk, args=(part, keywords, shared))
            procs.append(p)
            p.start()

        for p in procs:
            p.join()

        return {k: list(shared[k]) for k in keywords}
