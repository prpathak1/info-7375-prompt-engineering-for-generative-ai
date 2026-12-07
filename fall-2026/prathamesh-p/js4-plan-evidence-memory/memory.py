"""memory.py: versioned shared memory with compare-and-swap under a lock (PLAN §7, D-8 + amendments A3, A4). Stdlib only.

File layout for a store at <dir>/<name>.json:
  <name>.json        current version: {"version": N, "facts": {...}}
  <name>.v<N>.json   immutable snapshot of every accepted version (never overwritten)
  <name>.json.lock   exclusive lock, created with O_CREAT|O_EXCL; never broken automatically

write(base_version, change):
  take the lock -> re-read the current version INSIDE the lock -> base != current: StaleWrite (nothing written)
  -> merge `change` into the facts (keyed by fact key) -> write the snapshot, then the current file (tmp + os.replace)
  -> release the lock.
Every fact in `change` needs source.file + source.sha256, and the hash must match the file on disk (MissingSource).
"""
import hashlib
import json
import os
import time
from pathlib import Path


class StaleWrite(Exception):
    pass


class MissingSource(Exception):
    pass


class LockBusy(Exception):
    pass


class Memory:
    def __init__(self, path, lock_timeout=5.0, root=None):
        self.path = Path(path)
        self.lock = Path(str(self.path) + ".lock")
        self.lock_timeout = lock_timeout
        self.root = Path(root) if root else None

    def _snap(self, n):
        return self.path.with_name(f"{self.path.stem}.v{n}{self.path.suffix}")

    def read(self):
        if not self.path.exists():
            return 0, {}
        d = json.loads(self.path.read_text(encoding="utf-8"))
        return d["version"], d["facts"]

    def read_version(self, n):
        d = json.loads(self._snap(n).read_text(encoding="utf-8"))
        return d["version"], d["facts"]

    def _resolve(self, f):
        p = Path(f)
        return p if p.is_absolute() or self.root is None else self.root / p

    def _check_sources(self, change):
        cache = {}
        for key, fact in change.items():
            src = fact.get("source") if isinstance(fact, dict) else None
            if not isinstance(src, dict) or not src.get("file") or not src.get("sha256"):
                raise MissingSource(f"{key}: every remembered fact needs source.file and source.sha256")
            p = self._resolve(src["file"])
            if p not in cache:
                if not p.exists():
                    raise MissingSource(f"{key}: source file {src['file']} does not exist")
                cache[p] = hashlib.sha256(p.read_bytes()).hexdigest()
            if cache[p] != src["sha256"]:
                raise MissingSource(f"{key}: source sha256 does not match {src['file']} on disk")

    def _acquire(self):
        deadline = time.monotonic() + self.lock_timeout
        while True:
            try:
                fd = os.open(self.lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, f"pid={os.getpid()} t={time.time()}".encode())
                os.close(fd)
                return
            except FileExistsError:
                if time.monotonic() >= deadline:
                    raise LockBusy(f"{self.lock} is held; not breaking it automatically")
                time.sleep(0.02)

    def write(self, base_version, change, _after_compare=None):
        self._check_sources(change)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._acquire()
        try:
            current, facts = self.read()
            if current != base_version:
                raise StaleWrite(f"{self.path.name}: base version {base_version} but current is {current}")
            if _after_compare:
                _after_compare()
            new = current + 1
            facts = dict(facts)
            facts.update(change)
            data = json.dumps({"version": new, "facts": facts}, indent=1, sort_keys=True, ensure_ascii=False)
            snap = self._snap(new)
            fd = os.open(snap, os.O_CREAT | os.O_EXCL | os.O_WRONLY)  # a snapshot is never overwritten
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(data)
            tmp = self.path.with_name(self.path.name + ".tmp")
            tmp.write_text(data, encoding="utf-8")
            os.replace(tmp, self.path)
            return new
        finally:
            os.unlink(self.lock)
