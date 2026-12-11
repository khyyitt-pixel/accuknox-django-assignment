"""
Q1: By default, are Django signals executed synchronously or asynchronously?

Answer: synchronously. `signal.send()` is a normal function call, so the
caller blocks until every receiver returns.

Proof: the receiver sleeps for 3 seconds. The caller prints a timestamp before
the save and measures how long the save took. If signals were asynchronous the
save would return in a few milliseconds.
"""

import time

from django.core.management.base import BaseCommand

from demo import signals
from demo.models import Order

SLEEP_SECONDS = 3


class Command(BaseCommand):
    help = "Q1: proves Django signals run synchronously."

    def handle(self, *args, **options):
        # Make the receiver slow, for this run only.
        signals.MODE = "sync"
        signals.SLEEP_SECONDS = SLEEP_SECONDS

        print(f"caller     : start {time.strftime('%H:%M:%S')}")
        start = time.perf_counter()

        Order.objects.create(name="q1 order")

        elapsed = time.perf_counter() - start
        print(f"caller     : end   {time.strftime('%H:%M:%S')}")
        print(f"caller     : save() returned after {elapsed:.2f} seconds")
        print()

        if elapsed >= SLEEP_SECONDS:
            print(f"RESULT: the caller waited {elapsed:.2f}s for a {SLEEP_SECONDS}s receiver.")
            print("        Django signals are synchronous by default.")
        else:
            print("RESULT: the caller did not wait.")
            print("        Django signals would be asynchronous.")
