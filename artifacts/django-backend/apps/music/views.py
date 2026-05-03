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
    return redirect('spotify_profile')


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
    """Search Spotify for tracks, artists, or albums."""
    query = request.GET.get('q', '').strip()
    search_type = request.GET.get('type', 'track')

    if not query:
        return JsonResponse({'error': 'Missing search query ?q='}, status=400)

    sp = get_spotify_client(request)
    if not sp:
        # Fall back to client credentials for public search
        sp = get_client_credentials_client()

    results = sp.search(q=query, type=search_type, limit=20)
    return JsonResponse(results)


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
