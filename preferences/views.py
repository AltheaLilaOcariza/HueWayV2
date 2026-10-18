from django.shortcuts import render

# Create your views here.
def preview_languages(request):
    return render(request, "preferences/languages.html")