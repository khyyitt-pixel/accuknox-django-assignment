# AccuKnox Django Trainee Assignment

Four questions, answered in a small Django project. Every answer is a management
command, so it can be reproduced in one line.

- Django 5.2.20, Python 3.10, SQLite.
- The outputs below are copied from a real run of this project on 11 December 2026.

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
```

## Q1 - Are Django signals executed synchronously or asynchronously by default?

**Synchronously.** `signal.send()` is a normal Python function call, so the
caller blocks until every receiver has finished. Nothing is queued to a worker
or a thread.

Reproduce with:

```bash
python manage.py q1_sync
```

The receiver sleeps for 3 seconds. The caller prints the time before the save,
then measures how long `save()` took:

```
caller     : start 11:38:50
   [receiver] start  11:38:50  thread=140115521499584
   [receiver] end    11:38:53  thread=140115521499584
caller     : end   11:38:53
caller     : save() returned after 3.00 seconds

RESULT: the caller waited 3.00s for a 3s receiver.
        Django signals are synchronous by default.
```

The caller's `end` line and its 3.00 second elapsed time only happen after the
receiver's `end` line, so the caller was blocked by the receiver.

## Q2 - Do Django signals run in the same thread as the caller?

**Yes.** The receiver is called directly by the code that sends the signal, so
it runs in the caller's thread.

Reproduce with:

```bash
python manage.py q2_thread
```

```
caller     : thread=140336480670144 name=MainThread
   [receiver] start  11:38:53  thread=140336480670144
   [receiver] end    11:38:53  thread=140336480670144
caller     : thread after save=140336480670144 name=MainThread

RESULT: the receiver printed the same thread id as the caller.
        Signals run in the caller's thread, not in a new one.
```

The caller and the receiver print the same `threading.get_ident()` value and the
same thread name, so no second thread was used.

## Q3 - By default, do Django signals run in the same database transaction as the caller?

**Yes.** Django does not open a transaction for a signal. The receiver runs
inside whatever transaction the caller already has open, so a rollback in the
caller also undoes the receiver's database writes.

Reproduce with:

```bash
python manage.py q3_transaction
```

The command saves an `Order` inside `transaction.atomic()`, the receiver writes a
`SignalLog` row, and then the caller raises an error on purpose to roll the block
back. Step 2 repeats the same save outside `transaction.atomic()` as a control.

```
start      : orders=0 signal_logs=0

step 1     : save inside transaction.atomic(), then roll back on purpose
   [receiver] in_atomic_block = True
   [receiver] sees the caller's Order row = True
   [receiver] wrote a SignalLog row from inside the signal
caller     : saved the order, now raising an error to roll back
caller     : caught the error, the atomic block rolled back
after 1    : orders=0 signal_logs=0

step 2     : the same save outside transaction.atomic()
   [receiver] in_atomic_block = False
   [receiver] sees the caller's Order row = True
   [receiver] wrote a SignalLog row from inside the signal
after 2    : orders=1 signal_logs=1

RESULT: in step 1 the receiver's SignalLog row was rolled back together
        with the caller's Order row, and in step 2 both rows stay.
        So the receiver runs inside the caller's transaction.
```

In step 1 both rows are gone after the rollback, which could not happen if the
receiver had its own transaction. In step 2 both rows stay, which shows the
receiver really does write its row.

## Q4 - A `Rectangle` class initialized with `length:int` and `width:int`, iterable, yielding `{'length': <value>}` then `{'width': <value>}`

The class is in `demo/rectangle.py`:

```python
class Rectangle:
    """A rectangle you can loop over: first the length, then the width."""

    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {"length": self.length}
        yield {"width": self.width}
```

Reproduce with:

```bash
python manage.py q4_rectangle
```

```
rectangle        : length=10 width=5
list(rectangle)  : [{'length': 10}, {'width': 5}]
for item in rectangle:
   {'length': 10}
   {'width': 5}
```

`__iter__` is a generator, so `for item in rectangle` and `list(rectangle)` both
produce exactly two dictionaries, length first and then width.

## Project layout

```
accuknox-django-assignment/
├── manage.py
├── requirements.txt
├── accuknox_project/          # settings and root URL config
├── demo/
│   ├── apps.py                # ready() connects the receivers
│   ├── signals.py             # the receivers used by Q1, Q2 and Q3
│   ├── models.py              # Order and SignalLog
│   ├── rectangle.py           # Q4
│   └── management/commands/
│       ├── q1_sync.py
│       ├── q2_thread.py
│       ├── q3_transaction.py
│       └── q4_rectangle.py
└── README.md
```

## How the signals are connected

`demo/apps.py` imports `demo/signals.py` in `ready()`. That is the standard way
to connect receivers: `ready()` runs once when Django loads the app, so the
receivers are attached before any request or command runs.

Each command sets `signals.MODE` before it saves, and every receiver checks that
value. Only the receiver the proof needs runs, so the commands do not interfere
with each other.

## What these proofs do not cover

- They show the default behaviour. `asyncio`, a background worker, or calling
  `receiver()` yourself from another thread would change the answer.
- Q3 shows that the receiver shares the caller's transaction. It does not mean
  every signal has a transaction: a plain `save()` outside `atomic()` commits
  immediately, so there is nothing to roll back.
