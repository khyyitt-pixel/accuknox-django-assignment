"""
The signal receivers used by the three proofs.

Each command sets MODE before it saves anything, so only the receiver that the
proof needs runs. That way one proof cannot change what another proof prints.
"""

import threading
import time

from django.db import connection
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Order, SignalLog

# "" (no proof running), "sync", "thread" or "transaction"
MODE = ""

# q1_sync sets this to a number of seconds.
SLEEP_SECONDS = 0


@receiver(post_save, sender=Order)
def slow_receiver(sender, instance, created, **kwargs):
    """Q1 and Q2: prints its thread id, and can sleep to show the caller waits."""
    if MODE not in ("sync", "thread") or not created:
        return

    thread_id = threading.get_ident()
    print(f"   [receiver] start  {time.strftime('%H:%M:%S')}  thread={thread_id}")
    if SLEEP_SECONDS:
        time.sleep(SLEEP_SECONDS)
    print(f"   [receiver] end    {time.strftime('%H:%M:%S')}  thread={thread_id}")


@receiver(post_save, sender=Order)
def transaction_receiver(sender, instance, created, **kwargs):
    """Q3: looks at the database from inside the signal."""
    if MODE != "transaction" or not created:
        return

    print(f"   [receiver] in_atomic_block = {connection.in_atomic_block}")
    print(
        "   [receiver] sees the caller's Order row = "
        f"{Order.objects.filter(pk=instance.pk).exists()}"
    )
    SignalLog.objects.create(order_id=instance.pk, message="written by the receiver")
    print("   [receiver] wrote a SignalLog row from inside the signal")
