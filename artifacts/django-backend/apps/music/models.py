from django.db import models


# Create your models here.

class Album(models.Model):
    spotify_id = models.CharField(max_length=255, unique=True)
    title = models.CharField(max_length=255)
    artist = models.CharField(max_length=255)
    cover = models.URLField()
    release_date = models.CharField(max_length=50)
    type = models.CharField(max_length=50)  # album / single

    def __str__(self):
        return self.title
  