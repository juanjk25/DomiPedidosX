from datetime import timedelta
from math import asin, ceil, cos, radians, sin, sqrt

from django.core.exceptions import ObjectDoesNotExist
from django.utils import timezone

from orders.models import Pedido


MINUTOS_PREPARACION_POR_DEFECTO = 10
MINUTOS_REPARTO_POR_DEFECTO = 15
RADIO_TIERRA_KM = 6371

ESTADOS_ACTIVOS = (
    Pedido.Estado.PENDIENTE,
    Pedido.Estado.PREPARANDO,
)


def minutos_preparacion(pedido):
    """Suma el tiempo de preparación de los productos del pedido."""
    total = 0

    for detalle in pedido.detalles.all():
        minutos_producto = (
            detalle.producto.tiempo_preparacion
            or MINUTOS_PREPARACION_POR_DEFECTO
        )
        total += int(minutos_producto) * int(detalle.cantidad)

    return total


def _relacion_opcional(objeto, nombre):
    """Obtiene una relación si existe, sin fallar cuando es opcional."""
    if objeto is None:
        return None

    try:
        return getattr(objeto, nombre, None)
    except ObjectDoesNotExist:
        return None


def _minutos_reparto_configurados(pedido):
    """Obtiene los minutos de reparto configurados para la sede."""
    sede = _relacion_opcional(pedido, "sede")
    configuracion = _relacion_opcional(sede, "servicio")

    try:
        minutos = int(configuracion.minutos_reparto)
    except (AttributeError, TypeError, ValueError):
        return MINUTOS_REPARTO_POR_DEFECTO

    return minutos if minutos > 0 else MINUTOS_REPARTO_POR_DEFECTO


def _distancia_km(latitud_origen, longitud_origen, latitud_destino, longitud_destino):
    """Calcula la distancia geográfica entre dos coordenadas con Haversine."""
    latitud_origen = radians(float(latitud_origen))
    longitud_origen = radians(float(longitud_origen))
    latitud_destino = radians(float(latitud_destino))
    longitud_destino = radians(float(longitud_destino))

    diferencia_latitud = latitud_destino - latitud_origen
    diferencia_longitud = longitud_destino - longitud_origen

    valor = (
        sin(diferencia_latitud / 2) ** 2
        + cos(latitud_origen)
        * cos(latitud_destino)
        * sin(diferencia_longitud / 2) ** 2
    )

    # Limita el valor por posibles errores de redondeo de punto flotante.
    valor = min(1.0, max(0.0, valor))

    return 2 * RADIO_TIERRA_KM * asin(sqrt(valor))


def minutos_desplazamiento(pedido):
    """
    Estima el tiempo de viaje según la distancia a la zona de cobertura.

    El tiempo configurado en la sede se toma como referencia para recorrer
    el radio completo de la zona. Si faltan ubicación o zona, usa ese tiempo
    configurado como estimación general.
    """
    minutos_referencia = _minutos_reparto_configurados(pedido)

    ubicacion = _relacion_opcional(pedido, "ubicacion_entrega")
    zona = _relacion_opcional(pedido, "zona_cobertura")

    if ubicacion is None or zona is None:
        return minutos_referencia

    try:
        latitud_destino = ubicacion.latitud
        longitud_destino = ubicacion.longitud
        latitud_zona = zona.latitud
        longitud_zona = zona.longitud
        radio_km = float(zona.radio_km)
    except (AttributeError, TypeError, ValueError):
        return minutos_referencia

    if radio_km <= 0:
        return minutos_referencia

    try:
        distancia = _distancia_km(
            latitud_zona,
            longitud_zona,
            latitud_destino,
            longitud_destino,
        )
    except (TypeError, ValueError):
        return minutos_referencia

    if distancia <= 0:
        return 0

    minutos_estimados = ceil(minutos_referencia * distancia / radio_km)
    return max(1, minutos_estimados)


def recalcular_etas_sede(sede_id, momento=None):
    """Recalcula las ETA de pedidos activos en orden de llegada."""
    ahora = momento or timezone.now()

    pedidos = list(
        Pedido.objects.filter(
            sede_id=sede_id,
            estado_pedido__in=ESTADOS_ACTIVOS,
        )
        .select_related("sede__servicio", "zona_cobertura")
        .prefetch_related(
            "detalles__producto",
            "ubicacion_entrega",
        )
        .order_by("fecha_hora_pedido", "pk")
    )

    minutos_cola_cocina = 0

    for pedido in pedidos:
        preparacion = minutos_preparacion(pedido)
        desplazamiento = minutos_desplazamiento(pedido)

        minutos_hasta_entrega = (
            minutos_cola_cocina
            + preparacion
            + desplazamiento
        )

        eta = ahora + timedelta(minutes=minutos_hasta_entrega)

        if pedido.tiempo_estimado_entrega != eta:
            pedido.tiempo_estimado_entrega = eta
            pedido.save(update_fields=["tiempo_estimado_entrega"])

        # El siguiente pedido espera a que termine la preparación actual.
        minutos_cola_cocina += preparacion

    return pedidos