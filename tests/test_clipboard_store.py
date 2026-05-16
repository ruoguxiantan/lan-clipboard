import pytest

from lan_clipboard.clipboard_store import ClipboardStore


@pytest.mark.asyncio
async def test_store_starts_empty():
    store = ClipboardStore()

    snapshot = await store.snapshot()

    assert snapshot.text == ""
    assert snapshot.revision == 0


@pytest.mark.asyncio
async def test_set_text_updates_text_and_revision():
    store = ClipboardStore()

    snapshot = await store.set_text("hello")

    assert snapshot.text == "hello"
    assert snapshot.revision == 1


@pytest.mark.asyncio
async def test_clear_empties_text_and_increments_revision():
    store = ClipboardStore()
    await store.set_text("hello")

    snapshot = await store.clear()

    assert snapshot.text == ""
    assert snapshot.revision == 2

