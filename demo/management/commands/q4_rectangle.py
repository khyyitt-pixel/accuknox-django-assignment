"""
Q4: A Rectangle class that is initialized with length:int and width:int,
is iterable, and yields {'length': <value>} then {'width': <value>}.
"""

from django.core.management.base import BaseCommand

from demo.rectangle import Rectangle


class Command(BaseCommand):
    help = "Q4: shows that Rectangle is iterable and yields length then width."

    def handle(self, *args, **options):
        rectangle = Rectangle(length=10, width=5)
        print(f"rectangle        : length={rectangle.length} width={rectangle.width}")
        print(f"list(rectangle)  : {list(rectangle)}")
        print("for item in rectangle:")
        for item in rectangle:
            print(f"   {item}")
