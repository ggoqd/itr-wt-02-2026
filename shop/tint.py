"""Код колеровки."""


class Tint:
    """Код колеровки: система (RAL, NCS или custom) и код цвета."""

    systems = ("RAL", "NCS", "custom")

    def __init__(self, system, code):
        self.system = system
        self.code = code

    @property
    def system(self):
        return self._system

    @system.setter
    def system(self, value):
        if value not in self.systems:
            raise ValueError("unknown tint system")
        self._system = value

    @property
    def code(self):
        return self._code

    @code.setter
    def code(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("tint code must not be empty")
        self._code = value.strip()

    def __str__(self):
        return f"{self._system} {self._code}"
