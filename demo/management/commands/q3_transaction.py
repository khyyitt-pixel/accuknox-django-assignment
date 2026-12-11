"""
Q3: By default, do Django signals run in the same database transaction as the
caller?

Answer: yes. Django does not open a transaction for a signal: the receiver runs
inside whatever transaction the caller already has open.

Proof, step 1: we save an Order inside transaction.atomic(), the receiver writes
a SignalLog row, and then we raise an error so the whole block rolls back.
If the receiver ran in its own transaction, its SignalLog row would survive.
Both rows disappear, so the receiver shared the caller's transaction.

Proof, step 2: the same save outside transaction.atomic() keeps both rows, which
shows the receiver really does write its row.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from demo import signals
from demo.models import Order, SignalLog


class Command(BaseCommand):
    help = "Q3: proves Django signals run inside the caller's transaction."

    def handle(self, *args, **options):
        signals.MODE = "transaction"

        # Start from empty tables so the counts are easy to read.
        Order.objects.all().delete()
        SignalLog.objects.all().delete()
        print(
            f"start      : orders={Order.objects.count()} "
            f"signal_logs={SignalLog.objects.count()}"
        )
        print()

        print("step 1     : save inside transaction.atomic(), then roll back on purpose")
        try:
            with transaction.atomic():
                Order.objects.create(name="q3 order inside atomic")
                print("caller     : saved the order, now raising an error to roll back")
                raise RuntimeError("deliberate rollback")
        except RuntimeError:
            print("caller     : caught the error, the atomic block rolled back")
        print(
            f"after 1    : orders={Order.objects.count()} "
            f"signal_logs={SignalLog.objects.count()}"
        )
        print()

        print("step 2     : the same save outside transaction.atomic()")
        Order.objects.create(name="q3 order outside atomic")
        print(
            f"after 2    : orders={Order.objects.count()} "
            f"signal_logs={SignalLog.objects.count()}"
        )
        print()
        print("RESULT: in step 1 the receiver's SignalLog row was rolled back together")
        print("        with the caller's Order row, and in step 2 both rows stay.")
        print("        So the receiver runs inside the caller's transaction.")
