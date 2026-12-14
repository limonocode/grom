"""Reproduce the Grom server handoff offline on grom-server 249477b.

Run from the server/ directory with its dependencies installed:
    python -B - < /path/to/check_handoff.py
"""

import asyncio
from contextlib import closing

from grokboard.accounts import Store
from grokboard.background.agent import Answer
from grokboard.device import ROUND, SQUARE
from grokboard.layers import Hooks


async def scenario(store, source, destination, *, revoke):
    owner = store.create_user("demo")
    guest = store.create_user("control")
    jobs = {}

    def bind(user, label, profile):
        device = store.bind_device(user, store.issue_bind_code(label))
        settings = {"hardware": profile, "memory": True}
        store.set_settings(user, device, settings)
        session = Hooks(store, user, device, settings)
        session.jobs = jobs
        return session

    first = bind(owner, "first", source)
    second = bind(owner, "second", destination)
    control = bind(guest, "control", destination)
    started, finish = asyncio.Event(), asyncio.Event()
    calls = []
    link = "https://example.org/exhibit"

    async def lookup(question):
        calls.append(question)
        started.set()
        await finish.wait()
        return Answer("The exhibit opens at ten.", [link])

    first.providers["web_search"] = lookup
    query = "When does the exhibit open?"
    request = ("web_search", {"question": query}, "demo-id")
    assert (await first.call(*request))["ok"]
    await asyncio.wait_for(started.wait(), timeout=3)
    assert (await first.call(*request))["status"] == "started"
    await first.aclose()
    assert not store.items(owner, "inbox")
    pending = tuple(jobs)
    assert len(pending) == 1
    if revoke:
        assert store.revoke(owner, first.device_id)
    finish.set()
    await asyncio.wait_for(asyncio.gather(*pending), timeout=3)
    assert calls == [query] and not first.drain()
    inbox = store.items(owner, "inbox")
    result = await second.call("last_result", {})
    if revoke:
        assert not inbox
        assert not result["ok"] and result["error"] == "No recent result"
    else:
        (item,) = inbox.values()
        assert item["sources"] == [link] and item["status"] == "completed"
        assert result["ok"] and result["result"] == "The exhibit opens at ten."
        second.settings["memory"] = False
        assert not (await second.call("last_result", {}))["ok"]
    assert not store.items(guest, "inbox")
    guest_result = await control.call("last_result", {})
    assert not guest_result["ok"] and guest_result["error"] == "No recent result"
    await second.aclose()
    await control.aclose()


async def check(source, destination):
    for revoke in (False, True):
        with closing(Store()) as store:
            await scenario(store, source, destination, revoke=revoke)
    print(
        f"PASS {source} -> {destination} | "
        "handoff, deduplication, isolation, memory off, revocation"
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions are active.")
    asyncio.run(check(ROUND, SQUARE))
    asyncio.run(check(SQUARE, ROUND))
