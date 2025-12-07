from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Movie, Like
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def movie_list(request):
    movies = Movie.objects.all()
    user_likes = []

    if request.user.is_authenticated:
        user_likes = Like.objects.filter(user=request.user).values_list('movie_id', flat=True)

    return render(request, "movies/list.html", {
        "movies": movies,
        "user_likes": user_likes
    })

@login_required
def toggle_like(request, movie_id):
    movie = Movie.objects.get(id=movie_id)
    like, created = Like.objects.get_or_create(user=request.user, movie=movie)

    if not created:
        like.delete()

    return redirect("movie_list")


@login_required
def recommended_movies(request):
    liked_movies = Movie.objects.filter(like__user=request.user)

    if not liked_movies.exists():
        return render(request, "movies/recommended.html", {"movies": []})

    all_movies = Movie.objects.all()
    descriptions = [m.description for m in all_movies]

    vectorizer = TfididfVectorizer(stop_words='english')
    matrix = vectorizer.fit_transform(descriptions)
    similarity = cosine_similarity(matrix)

    liked_indices = [list(all_movies).index(m) for m in liked_movies]
    scores = sum(similarity[i] for i in liked_indices)

    recommended = []
    for idx, score in enumerate(scores):
        if all_movies[idx] not in liked_movies:
            recommended.append((all_movies[idx], score))

    recommended = sorted(recommended, key=lambda x: x[1], reverse=True)[:10]

    return render(request, "movies/recommended.html", {
        "movies": [r[0] for r in recommended]
    })
