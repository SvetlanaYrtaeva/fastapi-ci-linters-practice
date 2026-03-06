from typing import Collection, Type, Literal
from types import TracebackType


class BlockErrors:
    def __init__(self, errors: Collection[Type[BaseException]]) -> None:
        self.errors = errors

    def __enter__(self) -> None:
        return None

    def __exit__(
            self,
            exc_type: type[BaseException] | None,
            exc_val: BaseException | None,
            exc_tb: TracebackType | None
    ) -> Literal[True] | None:
        if exc_type is None:
            return None

        if issubclass(exc_type, tuple(self.errors)):
            return True
        return None
