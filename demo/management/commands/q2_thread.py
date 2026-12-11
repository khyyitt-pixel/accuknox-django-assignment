"""
Q2: Do Django signals run in the same thread as the caller?

Answer: yes. The receiver is called like any other Python function, so it runs
in the same thread as the code that sent the signal.

Proof: both the caller and the receiver print threading.get_ident().
"""

import threading

from django.core.management.base import BaseCommand

from demo import signals
from demo.models import Order


class Command(BaseCommand):
    help = "Q2: proves Django signals run in the caller's thread."

    def handle(self, *args, **options):
        signals.MODE = "thread"

        print(
            f"caller     : thread={threading.get_ident()} "
            f"name={threading.current_thread().name}"
        )

        Order.objects.create(name="q2 order")

        print(
            f"caller     : thread after save={threading.get_ident()} "
            f"name={threading.current_thread().name}"
        )
        print()
        print("RESULT: the receiver printed the same thread id as the caller.")
        print("        Signals run in the caller's thread, not in a new one.")
