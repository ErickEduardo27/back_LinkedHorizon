


from django.db import connection
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import api_view

""" @api_view(['GET'])
def get_dashboard_tickets_totals_mes(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM fn_tickets_total_mes()")
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in rows] """

@api_view(['GET'])
def get_dashboard_tickets_totals_mes(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM fn_tickets_total_mes();")
        result = cursor.fetchone()

    data = {
        "total_mes": result[0],
        "total_mes_anterior": result[1],
        "variacion_percent": result[2],
    }
    return Response(data, status=status.HTTP_200_OK)