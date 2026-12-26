"""Safe domain failures shared by the school module's transports."""


class SchoolError(Exception):
    def __init__(self, code: str, status: int = 403):
        self.code = code
        self.status = status
        super().__init__(code)
