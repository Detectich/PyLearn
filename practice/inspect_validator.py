"""Настоящий breakpoint через bdb, только на синтетическом пароле."""

import bdb
import inspect

from models.base_models import TestUser


class ValidatorDebugger(bdb.Bdb):
    def user_line(self, frame):
        if frame.f_code.co_name == "check_password_repeat":
            print("Breakpoint: check_password_repeat")
            print("info.data keys:", sorted(frame.f_locals["info"].data))
            print("current field:", frame.f_locals["info"].field_name)
            self.set_continue()


if __name__ == "__main__":
    debugger = ValidatorDebugger()
    function = TestUser.check_password_repeat.__func__
    lines, first = inspect.getsourcelines(function)
    breakpoint_line = first + next(
        i for i, line in enumerate(lines) if 'if "password"' in line
    )
    debugger.set_break(inspect.getsourcefile(function), breakpoint_line)
    debugger.runcall(
        TestUser,
        email="qa@example.com",
        fullName="QA",
        password="Synthetic1",
        passwordRepeat="Synthetic1",
    )
