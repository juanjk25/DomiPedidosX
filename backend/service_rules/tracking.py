import hashlib
import secrets
from datetime import timedelta

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from orders.models import Pedido
from .models import SesionRastreo


DURACION_RASTREO_HORAS = 4


def generar_hash_token(token):
    """Convierte el token de rastreo en un hash para guardarlo en la base de datos."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def crear_sesion_rastreo(pedido):
    """Crea una sesión temporal de rastreo para un pedido En Camino."""
    if pedido.estado_pedido != Pedido.Estado.EN_CAMINO:
        raise ValidationError(
            {"estado_pedido": "El rastreo solo se puede iniciar En Camino."}
        )

    ahora = timezone.now()
    token = secrets.token_urlsafe(32)

    SesionRastreo.objects.update_or_create(
        pedido=pedido,
        defaults={
            "token_hash": generar_hash_token(token),
            "iniciada_en": ahora,
            "expira_en": ahora + timedelta(hours=DURACION_RASTREO_HORAS),
            "cerrada_en": None,
            "latitud": None,
            "longitud": None,
            "ubicacion_actualizada_en": None,
        },
    )

    # El token sin hash se entrega una sola vez para compartirlo con el cliente.
    return token


def buscar_sesion_activa(token):
    """Busca una sesión vigente usando el token que recibió el cliente."""
    if not token:
        return None

    return (
        SesionRastreo.objects.select_related("pedido", "pedido__repartidor")
        .filter(
            token_hash=generar_hash_token(token),
            pedido__estado_pedido=Pedido.Estado.EN_CAMINO,
            cerrada_en__isnull=True,
            expira_en__gt=timezone.now(),
        )
        .first()
    )


@transaction.atomic
def registrar_ubicacion(pedido, latitud, longitud):
    """Guarda la posición GPS del repartidor y la copia en la sesión activa."""
    if pedido.estado_pedido != Pedido.Estado.EN_CAMINO:
        raise ValidationError(
            {"estado_pedido": "Solo se registra GPS cuando el pedido está En Camino."}
        )

    try:
        sesion = pedido.sesion_rastreo
    except SesionRastreo.DoesNotExist:
        raise ValidationError(
            {"rastreo": "El pedido todavía no tiene una sesión de rastreo."}
        )

    ahora = timezone.now()
    if sesion.cerrada_en is not None or sesion.expira_en <= ahora:
        raise ValidationError({"rastreo": "La sesión de rastreo venció o fue cerrada."})

    sesion.latitud = latitud
    sesion.longitud = longitud
    sesion.ubicacion_actualizada_en = ahora
    sesion.save(
        update_fields=["latitud", "longitud", "ubicacion_actualizada_en"]
    )

    repartidor = pedido.repartidor
    if repartidor is not None:
        repartidor.latitud = latitud
        repartidor.longitud = longitud
        repartidor.ultima_actualizacion_gps = ahora
        repartidor.save(
            update_fields=[
                "latitud",
                "longitud",
                "ultima_actualizacion_gps",
            ]
        )


def cerrar_sesion_rastreo(pedido):
    """Cierra el rastreo cuando el pedido deja de estar En Camino."""
    ahora = timezone.now()
    SesionRastreo.objects.filter(
        pedido=pedido,
        cerrada_en__isnull=True,
    ).update(cerrada_en=ahora)