# HU-D9a - Spike de transmisión de geolocalización

**Estado:** propuesta pendiente de validación por el equipo  
**Historia relacionada:** HU-D9  
**Objetivo:** comparar alternativas para recibir la ubicación del repartidor y mostrarla al cliente durante la entrega.

## Alternativas

| Alternativa | Ventaja | Desventaja |
|---|---|---|
| Polling | Fácil de implementar y depurar. | El cliente debe consultar repetidamente; puede mostrar la ubicación con retraso y genera solicitudes aunque no haya cambios. |
| WebSocket | Permite comunicación bidireccional continua. | Requiere mantener conexiones abiertas y agregar configuración y manejo de reconexiones. |
| HTTP para recibir coordenadas + SSE para transmitirlas | Separa el envío del repartidor de la actualización al cliente y aprovecha el flujo SSE que ya existe en el proyecto. | Requiere un endpoint protegido para recibir coordenadas y otro flujo para distribuirlas. |

## Recomendación propuesta

Probar un enfoque mixto: el repartidor envía sus coordenadas al backend mediante solicitudes HTTPS; el backend transmite las actualizaciones al cliente mediante Server-Sent Events (SSE).

La propuesta reutiliza el mecanismo SSE que ya existe para el seguimiento de pedidos. La ruta de seguimiento actual no transmite GPS: el endpoint de ubicación del repartidor tendría que definirse e implementarse como parte de HU-D9.

Esta recomendación debe ser revisada y acordada por el equipo antes de considerarla definitiva.

## Seguridad por definir

- Solo el repartidor asignado puede enviar la ubicación del pedido.
- Solo el cliente dueño del pedido y el personal autorizado pueden consultar su seguimiento.
- La ubicación deja de transmitirse al entregar o cancelar el pedido.
- El acceso al seguimiento debe tener autorización y vigencia limitada.

## Prototipo mínimo pendiente

Para completar el spike se debe demostrar, en un entorno de prueba, que:

1. Un cliente autorizado envía una coordenada de prueba.
2. El backend valida y registra latitud y longitud.
3. El cliente autorizado recibe la actualización.
4. La transmisión se detiene al finalizar el pedido.

**No incluir coordenadas personales reales en la demostración.**

## Decisiones del equipo

- Alternativa acordada: pendiente.
- Intervalo de actualización: pendiente.
- Vigencia del acceso de seguimiento: pendiente.
- Resultado del prototipo: pendiente.