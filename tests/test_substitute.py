"""Regression tests for multiline substitutions using the configured PythonSed."""

import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock

from seance.discord_bot import SeanceClient as DiscordClient
from seance.fluxer_bot import SeanceClient as FluxerClient


CASES = (
    ("!s/old/new/", "old\nsecond", "new\nsecond"),
    ("!s/old/new/", "old\n\nsecond", "new\n\nsecond"),
    ("!s/old/new/", "old\nsecond\n", "new\nsecond\n"),
    ("!s/old/new/", "  old  \n  second  ", "  new  \n  second  "),
    ("!s/old/new/", "old", "new"),
    ("!s/old/new", "old\nsecond", "new\nsecond"),
    (r"!s/old/new\nextra/", "old\nsecond", "new\nextra\nsecond"),
    (r"!s/old/new\n/", "old", "new\n"),
    ("!s/old/new/", "no match\n\n", "no match\n\n"),
)


class SubstituteCommandTests(unittest.IsolatedAsyncioTestCase):
    async def test_discord_substitution(self):
        for command, content, expected in CASES:
            with self.subTest(command=command, content=content):
                target = SimpleNamespace(content=content, edit=AsyncMock())
                message = SimpleNamespace(
                    content=command,
                    reference=SimpleNamespace(resolved=target),
                    delete=AsyncMock(),
                )
                await DiscordClient.handle_substitute_command(None, message)
                target.edit.assert_awaited_once_with(content=expected)
                message.delete.assert_awaited_once_with()

    async def test_fluxer_substitution(self):
        for command, content, expected in CASES:
            with self.subTest(command=command, content=content):
                target = SimpleNamespace(content=content, edit=AsyncMock())
                client = SimpleNamespace(_get_edit_target=AsyncMock(return_value=target))
                message = SimpleNamespace(content=command, delete=AsyncMock())
                await FluxerClient.handle_substitute_command(client, message)
                target.edit.assert_awaited_once_with(content=expected)
                message.delete.assert_awaited_once_with()
