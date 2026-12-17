"""Custom iterator and iterable collection for traversing opportunity records."""

from typing import Any


class OpportunityIterator:
    """Custom iterator yielding opportunity items sequentially."""

    def __init__(self, opportunities: list[Any]) -> None:
        self._opportunities = opportunities
        self._index = 0

    def __iter__(self) -> "OpportunityIterator":
        return self

    def __next__(self) -> Any:
        if self._index >= len(self._opportunities):
            raise StopIteration
        opportunity = self._opportunities[self._index]
        self._index += 1
        return opportunity


class OpportunityCollection:
    """Iterable wrapper around a list of opportunities using OpportunityIterator."""

    def __init__(self, opportunities: list[Any]) -> None:
        self._opportunities = list(opportunities)

    def __iter__(self) -> OpportunityIterator:
        return OpportunityIterator(self._opportunities)

    def __len__(self) -> int:
        return len(self._opportunities)
