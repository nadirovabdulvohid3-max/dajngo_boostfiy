from django.db import models


class FragmentCache(models.Model):
  username = models.CharField(max_length=100, unique=True)
  max_quantity = models.IntegerField(default=0)
  reserve_ton = models.FloatField(default=0.0)
  updated_at = models.DateTimeField(auto_now=True)

  class Meta:
    db_table = "fragment_cache"

  def __str__(self):
    return self.username