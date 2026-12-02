from django.http import HttpRequest, HttpResponse

flag: list[str] = []


def protected_view(request: HttpRequest) -> HttpResponse:
    flag.append(request.path)
    return HttpResponse("protected")
