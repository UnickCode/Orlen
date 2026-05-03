from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from .models import Feature, Album
from .spotify import get_auth_manager, get_spotify_client, get_client_credentials_client


def index(request):
    features = Feature.objects.all()
    return render(request, 'index.html', {'features': features})


# ──────────────────────────────────────────────
# Spotify OAuth
# ──────────────────────────────────────────────

def spotify_login(request):
    """Redirect the user to Spotify's login page."""
    next_url = request.GET.get('next', '')
    if next_url:
        request.session['spotify_next'] = next_url
    auth_manager = get_auth_manager(request)
    auth_url = auth_manager.get_authorize_url()
    return redirect(auth_url)


def spotify_callback(request):
    """Handle the redirect back from Spotify and store the token."""
    code = request.GET.get('code')
    error = request.GET.get('error')

    if error or not code:
        return JsonResponse({'error': error or 'No code returned'}, status=400)

    auth_manager = get_auth_manager(request)
    auth_manager.get_access_token(code)
    next_url = request.session.pop('spotify_next', None)
    return redirect(next_url if next_url else 'spotify_profile')


def spotify_logout(request):
    """Clear the Spotify token from the session."""
    request.session.pop('spotify_token', None)
    return redirect('index')


# ──────────────────────────────────────────────
# Spotify API views (require login)
# ──────────────────────────────────────────────

def spotify_profile(request):
    """Show the current user's Spotify profile."""
    sp = get_spotify_client(request)
    if not sp:
        return redirect('spotify_login')

    profile = sp.current_user()
    return render(request, 'music/spotify_profile.html', {'profile': profile})


@require_GET
def spotify_search(request):
    """Search Spotify for tracks, artists, and albums — rendered as HTML."""
    query = request.GET.get('q', '').strip()
    active_tab = request.GET.get('tab', 'tracks')

    # Search requires a user OAuth token — prompt login if missing
    sp = get_spotify_client(request)
    if not sp:
        return redirect(f'/spotify/login/?next=/spotify/search/?q={query}&tab={active_tab}')

    tracks, albums, artists = [], [], []
    error = None

    if query:
        try:
            raw = sp.search(q=query, type='track,album,artist', limit=20)
            tracks = raw.get('tracks', {}).get('items', [])
            albums = raw.get('albums', {}).get('items', [])
            artists = raw.get('artists', {}).get('items', [])

            for track in tracks:
                ms = track.get('duration_ms', 0)
                secs = ms // 1000
                track['duration_fmt'] = f"{secs // 60}:{secs % 60:02d}"
        except Exception as e:
            error = str(e)

    return render(request, 'music/spotify_search.html', {
        'query': query,
        'active_tab': active_tab,
        'tracks': tracks,
        'albums': albums,
        'artists': artists,
        'error': error,
    })


@require_GET
def spotify_top_tracks(request):
    """Get the current user's top tracks."""
    sp = get_spotify_client(request)
    if not sp:
        return JsonResponse({'error': 'Not authenticated with Spotify'}, status=401)

    time_range = request.GET.get('range', 'medium_term')  # short_term / medium_term / long_term
    top_tracks = sp.current_user_top_tracks(limit=20, time_range=time_range)
    return JsonResponse(top_tracks)


@require_GET
def spotify_recommendations(request):
    """Get track recommendations based on seed tracks."""
    sp = get_spotify_client(request)
    if not sp:
        return JsonResponse({'error': 'Not authenticated with Spotify'}, status=401)

    seed_tracks = request.GET.get('seed_tracks', '').split(',')
    seed_tracks = [t.strip() for t in seed_tracks if t.strip()][:5]

    if not seed_tracks:
        return JsonResponse({'error': 'Provide ?seed_tracks=id1,id2'}, status=400)

    recommendations = sp.recommendations(seed_tracks=seed_tracks, limit=20)
    return JsonResponse(recommendations)


@require_GET
def spotify_new_releases(request):
    """Get new album releases (no login required)."""
    sp = get_client_credentials_client()
    releases = sp.new_releases(limit=20)
    return JsonResponse(releases)
