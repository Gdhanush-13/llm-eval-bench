"""Mock heavy external deps so unit tests run without full install."""
import sys
from unittest.mock import MagicMock

_HEAVY = [
    "anthropic",
    "langfuse",
    "asyncpg",
    "sqlalchemy", "sqlalchemy.ext", "sqlalchemy.ext.asyncio", "sqlalchemy.orm",
    "openai",
]

for _mod in _HEAVY:
    if _mod not in sys.modules:
        sys.modules[_mod] = MagicMock()

import openai  # noqa: E402
openai.AsyncOpenAI = MagicMock
