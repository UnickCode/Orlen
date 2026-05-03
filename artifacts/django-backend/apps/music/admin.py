from django.contrib import admin
from django.urls import path
from django.shortcuts import render
from django.http import JsonResponse

from .models import Feature, Artist, Album, Track
from .spotify import get_spotify_client


def _sp(request):
    return get_spotify_client(request)


# ── Model admins ───────────────────────────────────────────────────────────────

@admin.register(Feature)
class FeatureAdmin(admin.ModelAdmin):
    list_display = ('name', 'details')
    search_fields = ('name',)


@admin.register(Artist)
class ArtistAdmin(admin.ModelAdmin):
    list_display = ('name', 'genres', 'followers', 'popularity', 'added_at')
    search_fields = ('name', 'genres')
    readonly_fields = ('spotify_id', 'spotify_url', 'added_at')
    list_filter = ('added_at',)


@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ('title', 'artist', 'type', 'release_date', 'added_at')
    search_fields = ('title', 'artist')
    readonly_fields = ('spotify_id', 'spotify_url', 'added_at')
    list_filter = ('type', 'added_at')


@admin.register(Track)
class TrackAdmin(admin.ModelAdmin):
    list_display = ('name', 'artist', 'album', 'popularity', 'added_at')
    search_fields = ('name', 'artist', 'album')
    readonly_fields = ('spotify_id', 'spotify_url', 'duration_ms', 'added_at')
    list_filter = ('added_at',)


# ── Custom Spotify import views ────────────────────────────────────────────────

import re


def _parse_spotify_url(text):
    """
    Given a Spotify share URL, URI, or bare ID, return (kind, spotify_id).
    Returns (None, None) if not recognised.

    Supported formats:
      https://open.spotify.com/track/4iV5W9uYEdYUVa79Axb7Rh
      https://open.spotify.com/album/4iV5W9uYEdYUVa79Axb7Rh?si=...
      https://open.spotify.com/artist/4iV5W9uYEdYUVa79Axb7Rh
      spotify:track:4iV5W9uYEdYUVa79Axb7Rh
      4iV5W9uYEdYUVa79Axb7Rh   (bare 22-char ID — type must be chosen by user)
    """
    text = text.strip()

    # Full URL: open.spotify.com/{type}/{id}
    m = re.search(r'open\.spotify\.com/(track|album|artist)/([A-Za-z0-9]+)', text)
    if m:
        return m.group(1), m.group(2)

    # Spotify URI: spotify:{type}:{id}
    m = re.match(r'spotify:(track|album|artist):([A-Za-z0-9]+)', text)
    if m:
        return m.group(1), m.group(2)

    # Bare 22-char alphanumeric ID — return id only, kind unknown
    if re.match(r'^[A-Za-z0-9]{22}$', text):
        return 'unknown', text

    return None, None


def spotify_import_view(request):
    sp = _sp(request)
    url_input = request.GET.get('url', '').strip()
    kind_override = request.GET.get('type', 'track')   # used when ID is bare
    preview = None
    error = None

    if url_input and sp:
        kind, spotify_id = _parse_spotify_url(url_input)

        if kind == 'unknown':
            kind = kind_override  # fall back to the selected type

        if not kind or not spotify_id:
            error = 'Could not parse that input. Paste a full Spotify link (e.g. https://open.spotify.com/track/…)'
        else:
            try:
                if kind == 'track':
                    data = sp.track(spotify_id)
                    images = data.get('album', {}).get('images', [])
                    preview = {
                        'kind': 'track',
                        'id': spotify_id,
                        'name': data['name'],
                        'sub': ', '.join(a['name'] for a in data.get('artists', [])),
                        'meta': data.get('album', {}).get('name', ''),
                        'image': images[0]['url'] if images else '',
                        'popularity': data.get('popularity', 0),
                    }
                elif kind == 'album':
                    data = sp.album(spotify_id)
                    images = data.get('images', [])
                    preview = {
                        'kind': 'album',
                        'id': spotify_id,
                        'name': data['name'],
                        'sub': ', '.join(a['name'] for a in data.get('artists', [])),
                        'meta': f"{data.get('release_date', '')[:4]} · {data.get('album_type', '')}",
                        'image': images[0]['url'] if images else '',
                        'popularity': 0,
                    }
                elif kind == 'artist':
                    data = sp.artist(spotify_id)
                    images = data.get('images', [])
                    preview = {
                        'kind': 'artist',
                        'id': spotify_id,
                        'name': data['name'],
                        'sub': f"{data.get('followers', {}).get('total', 0):,} followers",
                        'meta': ', '.join(data.get('genres', [])[:3]),
                        'image': images[0]['url'] if images else '',
                        'popularity': data.get('popularity', 0),
                    }
                else:
                    error = f'Unknown Spotify type: {kind}'
            except Exception as e:
                error = str(e)

    context = {
        **admin.site.each_context(request),
        'title': 'Import from Spotify',
        'url_input': url_input,
        'kind_override': kind_override,
        'preview': preview,
        'error': error,
        'not_connected': sp is None,
    }
    return render(request, 'admin/music/spotify_import.html', context)


def spotify_import_save(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)

    kind = request.POST.get('kind')
    spotify_id = request.POST.get('spotify_id')

    if not kind or not spotify_id:
        return JsonResponse({'error': 'Missing kind or spotify_id'}, status=400)

    sp = _sp(request)
    if not sp:
        return JsonResponse({'error': 'Not connected to Spotify. Visit /spotify/login/ first.'}, status=401)

    try:
        if kind == 'track':
            data = sp.track(spotify_id)
            artists = ', '.join(a['name'] for a in data.get('artists', []))
            images = data.get('album', {}).get('images', [])
            obj, created = Track.objects.update_or_create(
                spotify_id=spotify_id,
                defaults=dict(
                    name=data['name'],
                    artist=artists,
                    album=data.get('album', {}).get('name', ''),
                    cover=images[0]['url'] if images else '',
                    duration_ms=data.get('duration_ms', 0),
                    preview_url=data.get('preview_url') or '',
                    popularity=data.get('popularity', 0),
                    spotify_url=data.get('external_urls', {}).get('spotify', ''),
                    release_date=data.get('album', {}).get('release_date', ''),
                ),
            )
            label = f"{obj.name} — {obj.artist}"

        elif kind == 'album':
            data = sp.album(spotify_id)
            artists = ', '.join(a['name'] for a in data.get('artists', []))
            images = data.get('images', [])
            obj, created = Album.objects.update_or_create(
                spotify_id=spotify_id,
                defaults=dict(
                    title=data['name'],
                    artist=artists,
                    cover=images[0]['url'] if images else '',
                    release_date=data.get('release_date', ''),
                    type=data.get('album_type', ''),
                    spotify_url=data.get('external_urls', {}).get('spotify', ''),
                ),
            )
            label = f"{obj.title} — {obj.artist}"

        elif kind == 'artist':
            data = sp.artist(spotify_id)
            images = data.get('images', [])
            obj, created = Artist.objects.update_or_create(
                spotify_id=spotify_id,
                defaults=dict(
                    name=data['name'],
                    image=images[0]['url'] if images else '',
                    genres=', '.join(data.get('genres', [])),
                    followers=data.get('followers', {}).get('total', 0),
                    popularity=data.get('popularity', 0),
                    spotify_url=data.get('external_urls', {}).get('spotify', ''),
                ),
            )
            label = obj.name

        else:
            return JsonResponse({'error': 'Unknown kind'}, status=400)

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({
        'ok': True,
        'created': created,
        'message': f'{"Added" if created else "Updated"}: {label}',
    })


# ── Inject custom URLs into the default admin site ─────────────────────────────

_orig_get_urls = admin.site.__class__.get_urls


def _patched_get_urls(self):
    custom = [
        path('music/spotify-import/', self.admin_view(spotify_import_view), name='music_spotify_import'),
        path('music/spotify-import/save/', self.admin_view(spotify_import_save), name='music_spotify_import_save'),
    ]
    return custom + _orig_get_urls(self)


admin.site.__class__.get_urls = _patched_get_urls
