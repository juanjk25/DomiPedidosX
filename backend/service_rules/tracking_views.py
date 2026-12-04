from django.shortcuts import get_object_or_404
from rest_framework import permissions, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.models import Pedido
from orders.permissions import IsStaffRole, role_of

from .tracking import buscar_sesion_activa, registrar_ubicacion


class UbicacionGPSSerializer(serializers.Serializer):
    """Valida las coordenadas que envía el repartidor."""

    latitud = serializers.DecimalField(
        max_digits=9,
        decimal_places=6,
        min_value=-90,
        max_value=90,
    )
    longitud = serializers.DecimalField(
        max_digits=9,
        decimal_places=6,
        min_value=-180,
        max_value=180,
    )


class RastreoPedidoView(APIView):
    """Devuelve la última ubicación de un pedido usando el token del enlace."""

    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get(self, request, token):
        sesion = buscar_sesion_activa(token)

        if sesion is None:
            return Response(
                {"detail": "El enlace de rastreo no existe o venció."},
                status=status.HTTP_404_NOT_FOUND,
            )

        pedido = sesion.pedido

        return Response(
            {
                "id_pedido": pedido.id_pedido,
                "estado_pedido": pedido.estado_pedido,
                "latitud": (
                    str(sesion.latitud) if sesion.latitud is not None else None
                ),
                "longitud": (
                    str(sesion.longitud) if sesion.longitud is not None else None
                ),
                "ubicacion_actualizada_en": sesion.ubicacion_actualizada_en,
                "tiempo_estimado_entrega": pedido.tiempo_estimado_entrega,
            },
            status=status.HTTP_200_OK,
        )


class CourierLocationUpdateView(APIView):
    """Permite al repartidor asignado actualizar la ubicación GPS del pedido."""

    permission_classes = [IsStaffRole]

    def patch(self, request, pk):
        rol = role_of(request.user)

        if rol not in {"courier", "admin"}:
            return Response(
                {"detail": "Solo el repartidor asignado puede enviar la ubicación."},
                status=status.HTTP_403_FORBIDDEN,
            )

        pedido = get_object_or_404(Pedido, pk=pk)

        if rol == "courier":
            repartidor = pedido.repartidor
            if (
                repartidor is None
                or repartidor.usuario_id != request.user.id
            ):
                return Response(
                    {"detail": "El pedido no está asignado a este repartidor."},
                    status=status.HTTP_403_FORBIDDEN,
                )

        serializer = UbicacionGPSSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        registrar_ubicacion(
            pedido,
            serializer.validated_data["latitud"],
            serializer.validated_data["longitud"],
        )

        return Response(
            {
                "id_pedido": pedido.id_pedido,
                "detail": "Ubicación actualizada.",
            },
            status=status.HTTP_200_OK,
        )