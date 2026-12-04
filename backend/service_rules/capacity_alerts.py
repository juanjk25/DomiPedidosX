from math import ceil
from datetime import timedelta

from django.utils import timezone

from orders.models import Notificacion, Pedido, PerfilPersonal, PerfilTrabajador

from .models import ConfiguracionServicio


def notificar_capacidad_sede(sede, pedido):
    """Avisa al personal de la sede cuando su capacidad llega al 80 %."""
    configuracion = ConfiguracionServicio.objects.filter(sede=sede).first()

    if not configuracion or not configuracion.max_pedidos_activos:
        return 0

    maximo = configuracion.max_pedidos_activos
    if maximo <= 0:
        return 0

    activos = Pedido.objects.filter(sede=sede).exclude(
        estado_pedido__in=[
            Pedido.Estado.ENTREGADO,
            Pedido.Estado.CANCELADO,
        ]
    ).count()

    umbral = max(1, ceil(maximo * 0.8))
    if activos < umbral:
        return 0

    usuarios = set(
        PerfilPersonal.objects.filter(
            sede=sede,
            rol__in=["operator", "kitchen", "courier"],
        ).values_list("usuario_id", flat=True)
    )
    usuarios.update(
        PerfilTrabajador.objects.filter(
            sede=sede,
            rol__in=["operador_sede", "cocina", "repartidor", "administrador"],
        ).values_list("usuario_id", flat=True)
    )

    ahora = timezone.now()
    limite_repeticion = ahora - timedelta(minutes=30)
    creadas = 0

    for usuario_id in usuarios:
        aviso_reciente = Notificacion.objects.filter(
            usuario_id=usuario_id,
            pedido__sede=sede,
            tipo="alerta_capacidad",
            leida=False,
            creada_en__gte=limite_repeticion,
        ).exists()

        if aviso_reciente:
            continue

        Notificacion.objects.create(
            usuario_id=usuario_id,
            pedido=pedido,
            tipo="alerta_capacidad",
            titulo="Capacidad de pedidos alta",
            mensaje=(
                f"La sede {sede.nombre_sede} tiene "
                f"{activos} de {maximo} pedidos activos."
            ),
        )
        creadas += 1

    return creadas