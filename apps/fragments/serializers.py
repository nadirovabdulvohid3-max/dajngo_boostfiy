from rest_framework import serializers
from .models import FragmentCache


class FragmentCacheSerializer(serializers.ModelSerializer):

  class Meta:
    model = FragmentCache
    fields = "__all__"