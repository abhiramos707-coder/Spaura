import base64
import requests

from urllib.parse import urlencode

from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect


# ==========================
# Landing Page
# ==========================

def home(request):
    return render(request, "home.html")


# ==========================
# Spotify Login
# ==========================

def spotify_login(request):
    scope = (
        "user-read-private "
        "user-read-email "
        "playlist-modify-public "
        "playlist-modify-private "
        "user-read-recently-played"
        
    )

    params = {
        "client_id": settings.SPOTIFY_CLIENT_ID,
        "response_type": "code",
        "redirect_uri": settings.SPOTIFY_REDIRECT_URI,
        "scope": scope,
    }

    auth_url = (
        "https://accounts.spotify.com/authorize?"
        + urlencode(params)
    )

    return redirect(auth_url)


# ==========================
# Spotify Callback
# ==========================

def spotify_callback(request):
    code = request.GET.get("code")

    if not code:
        return HttpResponse("Authorization failed.")

    token_url = "https://accounts.spotify.com/api/token"

    credentials = (
        f"{settings.SPOTIFY_CLIENT_ID}:"
        f"{settings.SPOTIFY_CLIENT_SECRET}"
    )

    credentials_b64 = base64.b64encode(
        credentials.encode()
    ).decode()

    headers = {
        "Authorization": f"Basic {credentials_b64}",
        "Content-Type": "application/x-www-form-urlencoded",
    }

    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": settings.SPOTIFY_REDIRECT_URI,
    }

    response = requests.post(
        token_url,
        headers=headers,
        data=data,
    )

    if response.status_code != 200:
        return HttpResponse(response.text)

    token_info = response.json()

    access_token = token_info.get("access_token")

    if not access_token:
        return HttpResponse("Failed to obtain access token.")

    request.session["access_token"] = access_token

    return redirect("dashboard")


# ==========================
# Dashboard
# ==========================

def dashboard(request):

    access_token = request.session.get("access_token")

    if not access_token:
        return redirect("spotify_login")

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    # ------------------------
    # User Profile
    # ------------------------

    profile_response = requests.get(
        "https://api.spotify.com/v1/me",
        headers=headers,
    )

    if profile_response.status_code != 200:
        return HttpResponse("Failed to fetch Spotify profile.")

    profile = profile_response.json()

    # ------------------------
    # Recently Played
    # ------------------------

    recent_tracks = []

    recent_response = requests.get(
        "https://api.spotify.com/v1/me/player/recently-played?limit=4",
        headers=headers,
    )

    if recent_response.status_code == 200:

        recent_data = recent_response.json()

        for item in recent_data.get("items", []):

            track = item["track"]

            images = track.get("album", {}).get("images", [])

            recent_tracks.append({
                "name": track.get("name"),
                "artist": ", ".join(
                    artist["name"]
                    for artist in track.get("artists", [])
                ),
                "image": images[0]["url"] if images else None,
            })

    # ------------------------
    # Top Genres
    # ------------------------

    top_genres = []

    top_artists_response = requests.get(
        "https://api.spotify.com/v1/me/top/artists?limit=20&time_range=medium_term",
        headers=headers,
    )

    if top_artists_response.status_code == 200:

        top_artists_data = top_artists_response.json()

        genre_counts = {}

        for artist in top_artists_data.get("items", []):

            for genre in artist.get("genres", []):

                genre_counts[genre] = (
                    genre_counts.get(genre, 0) + 1
                )

        sorted_genres = sorted(
            genre_counts.items(),
            key=lambda item: item[1],
            reverse=True,
        )

        top_genres = [
            genre
            for genre, count in sorted_genres[:5]
        ]

    # ------------------------
    # Context
    # ------------------------

    context = {

        "name": profile.get("display_name"),

        "email": profile.get("email"),

        "country": profile.get("country"),

        "profile_image": (
            profile["images"][0]["url"]
            if profile.get("images")
            else None
        ),

        "recent_tracks": recent_tracks,

        "top_genres": top_genres,
    }

    return render(
        request,
        "dashboard.html",
        context,
    )
# ==========================
# Weather
# ==========================

def weather(request):

    latitude = request.GET.get("latitude")
    longitude = request.GET.get("longitude")

    if not latitude or not longitude:
        return JsonResponse(
            {
                "error": "Location coordinates are required."
            },
            status=400
        )

    try:

        response = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "temperature_2m,"
                    "apparent_temperature,"
                    "weather_code,"
                    "wind_speed_10m,"
                    "is_day"
                ),
                "timezone": "auto",
            },
            timeout=10,
        )

        response.raise_for_status()

        weather_data = response.json()

        return JsonResponse(weather_data)

    except requests.RequestException as error:

        return JsonResponse(
            {
                "error": "Unable to fetch weather data.",
                "details": str(error)
            },
            status=502
        )