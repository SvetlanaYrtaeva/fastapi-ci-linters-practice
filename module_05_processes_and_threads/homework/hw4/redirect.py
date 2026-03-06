import sys
import traceback
from types import TracebackType
from typing import Type, IO, Optional


class Redirect:
    def __init__(self, stdout: Optional[IO] = None, stderr: Optional[IO] = None) -> None:
        self.stdout = stdout
        self.stderr = stderr
        self._old_stdout = None
        self._old_stderr = None

    def __enter__(self):
        self._old_stdout = sys.stdout
        self._old_stderr = sys.stderr

        if self.stdout is not None:
            sys.stdout = self.stdout
        if self.stderr is not None:
            sys.stderr = self.stderr

        return self

    def __exit__(
            self,
            exc_type: Type[BaseException] | None,
            exc_val: BaseException | None,
            exc_tb: TracebackType | None
    ) -> bool | None:
        if self.stderr:
            sys.stderr.write(traceback.format_exc())
            sys.stderr.flush()

        sys.stdout = self._old_stdout
        sys.stderr = self._old_stderr
        if self.stderr:
            return True
