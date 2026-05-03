from django.contrib import admin
from .models import Feature, Album


@admin.register(Feature)
class FeatureAdmin(admin.ModelAdmin):
    list_display = ['name', 'details']
    search_fields = ['name']


@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ['title', 'artist', 'type', 'release_date']
    search_fields = ['title', 'artist']
    list_filter = ['type']
