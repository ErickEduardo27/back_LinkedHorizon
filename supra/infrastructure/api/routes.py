from django.urls import path
from supra.infrastructure.api.controllers.contrato_controller import ContratoController

urlpatterns = [
    path("contratos/", ContratoController.as_view(), name="contratos"),
]