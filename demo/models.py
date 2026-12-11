from django.db import models


class Order(models.Model):
    """A tiny model, only here so the signal demos have something to save."""

    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class SignalLog(models.Model):
    """Rows the receiver writes in the Q3 proof."""

    order_id = models.IntegerField()
    message = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message
