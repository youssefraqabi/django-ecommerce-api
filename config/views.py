from django.db import connection, DatabaseError
from django.http import JsonResponse
from django.views.decorators.http import require_GET


@require_GET
def health_check(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()

    except DatabaseError:
        return JsonResponse(
            {"status": "unhealthy"},
            status=503,
        )

    return JsonResponse(
        {"status": "healthy"},
        status=200,
    )