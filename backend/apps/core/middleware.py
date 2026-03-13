"""Middleware for SQL Server Row-Level Security SESSION_CONTEXT."""
from django.db import connection


class RLSSessionContextMiddleware:
    """
    Sets SQL Server SESSION_CONTEXT with user's agency_id for
    Row-Level Security predicates. Only runs when the database
    engine is mssql.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if hasattr(request, "user") and request.user.is_authenticated:
            if "mssql" in connection.settings_dict.get("ENGINE", ""):
                agency_id = getattr(request.user, "agency_id", None)
                role = getattr(request.user, "role", "")
                if agency_id:
                    try:
                        with connection.cursor() as cursor:
                            cursor.execute(
                                "EXEC sp_set_session_context @key=N'agency_id', @value=%s",
                                [str(agency_id)],
                            )
                            cursor.execute(
                                "EXEC sp_set_session_context @key=N'user_role', @value=%s",
                                [role],
                            )
                    except Exception:
                        pass
        return self.get_response(request)
