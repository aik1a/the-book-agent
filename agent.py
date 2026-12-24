"""Single-process demo. Identity must come from a trusted caller."""
from dataclasses import dataclass
from secrets import token_urlsafe
from threading import Lock
from time import monotonic

from sample import AUTHOR, EDITIONS, TITLE, epub


@dataclass
class Entry:
    owner: str
    deadline: float
    edition: int
    ticket: str | None = None


class Agent:
    def __init__(self, clock=monotonic):
        self.clock = clock
        self.lock = Lock()
        self.entries = {}
        self.tickets = {}

    def _purge(self):
        now = self.clock()
        for ref, entry in list(self.entries.items()):
            if now >= entry.deadline:
                self.entries.pop(ref)
                self.tickets.pop(entry.ticket, None)

    def _entry(self, user, ref):
        entry = self.entries.get(ref)
        if not user or not entry or entry.owner != user:
            raise PermissionError("Referencia no disponible")
        return entry

    def search(self, user, query, language="es", fmt="EPUB"):
        if not user:
            raise PermissionError
        if not isinstance(query, str) or not query.strip() or len(query) > 150:
            raise ValueError("Consulta inválida")
        if language != "es" or fmt != "EPUB":
            return []
        results = []
        with self.lock:
            self._purge()
            for i, (year, name, _) in enumerate(EDITIONS):
                if query.strip().casefold() not in f"{TITLE} {AUTHOR} {name}".casefold():
                    continue
                ref = token_urlsafe(24)
                self.entries[ref] = Entry(user, self.clock() + 600, i)
                results.append(dict(ref=ref, title=TITLE, author=AUTHOR, edition=name,
                                    year=year, language=language, format=fmt, bytes=len(epub(i))))
        return results

    def request(self, user, ref):
        with self.lock:
            self._purge()
            entry = self._entry(user, ref)
            if entry.ticket is None:
                entry.ticket = token_urlsafe(32)
                entry.deadline = self.clock() + 600
                self.tickets[entry.ticket] = ref
            return entry.ticket

    def receive(self, user, ticket, method):
        with self.lock:
            self._purge()
            ref = self.tickets.get(ticket)
            entry = self._entry(user, ref)
            if method in ("GET", "HEAD"):
                return None
            if method != "POST":
                raise ValueError("Método inválido")
            self.tickets.pop(ticket)
            self.entries.pop(ref)
        return epub(entry.edition)
