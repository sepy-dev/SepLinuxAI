"""Built-in dangerous command patterns."""

DEFAULT_BLOCKED_PATTERNS: tuple[str, ...] = (
    r"rm\s+-rf",
    r"rm\s+-r\s+/",
    r"mkfs\.",
    r"dd\s+if=",
    r">\s*/",
    r"chmod\s+777\s+/",
    r"\bshutdown\b",
    r"\breboot\b",
    r"init\s+0",
    r"userdel",
    r"passwd",
    r"visudo",
    r"fdisk",
    r"parted",
    r"wipefs",
)
