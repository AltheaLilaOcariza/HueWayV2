from django.shortcuts import render

# Create your views here.
def scan_view(request):
    return render(request, 'recognition/scan.html')
