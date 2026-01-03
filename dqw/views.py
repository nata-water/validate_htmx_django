from django.shortcuts import render


# いったんシンプルに関数ビュー
def index(request):
    return render(request, "dqw/index.html")


# いったんシンプルに関数ビュー
def hello(request):
    return render(request, "dqw/hello.html", {"contents": "こんにちわん"})
