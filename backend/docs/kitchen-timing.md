# Regla de demoras de Cocina y Dashboard

`KitchenTimings` es la fuente de los límites configurables de Cocina. El endpoint
de pedidos entrega esa configuración en `kitchenTiming` y el Dashboard consulta
`KitchenTimings::countDelayedOrders()` para su indicador `attention.delayed`.

| Estado de la comanda de Cocina | Inicio de su cronómetro |
| --- | --- |
| `pending` | `orders.created_at` |
| `preparing` | `production_tickets.started_at` |
| `ready` | `production_tickets.ready_at` |

Pendientes y listos utilizan sus propios minutos de la configuración. Preparando
utiliza la estimación guardada en la comanda, con el tiempo general como respaldo
para las comandas antiguas que no tengan estimación. Se considera demorado
al alcanzar ese límite (`tiempo transcurrido >= minutos × 60`). Si un estado tiene
la alerta desactivada, queda fuera del indicador. Desactivar únicamente su sonido
mantiene la alerta visual y el conteo.

Los pedidos entregados o cancelados quedan excluidos. También se excluyen los que
no tienen una comanda de Cocina o no tienen registrada la hora de inicio de su
estado actual. Una preparación sin hora conocida no utiliza como sustituto la
antigüedad total del pedido.

La consulta cuenta pedidos mediante `WHERE EXISTS`, sin cargar todas las comandas
en memoria y sin sumar un mismo pedido varias veces. Las fechas se comparan en UTC,
igual que las horas que el endpoint serializa para el navegador.

`KitchenTimings::read()` entrega minutos numéricos y banderas booleanas. Esto evita
interpretaciones diferentes entre PHP y JavaScript cuando una solicitud válida
contiene valores como `"7"` o `"0"`.

En el frontend, `kitchenStateTime` utiliza los mismos límites recibidos del servidor
y las horas de la comanda para actualizar el cronómetro. La alerta del Dashboard
describe el tiempo configurado del estado y no contiene un umbral fijo de 20 minutos.
Ambas pantallas incorporan los cambios en sus siguientes actualizaciones de datos.
Los minutos de una preparación ya iniciada permanecen congelados; las opciones de
alerta visual y sonido siguen siendo configurables para cada estado.

## Tiempo por plato y cantidad

En **Menú → Platos y bebidas → Editar → Tiempo de preparación** se configura:

- `preparation_minutes`: minutos base (1–240). `null` usa el respaldo global.
- `preparation_capacity`: platos que pueden prepararse juntos (1–200).
- `preparation_extra_minutes`: minutos por grupo adicional (0–240).

`PreparationEstimate` agrupa las cantidades por clave del catálogo y calcula:

```text
minutos del plato = base + (ceil(cantidad / capacidad) - 1) × adicional
minutos de la comanda = máximo de los minutos de sus platos
```

Ejemplo: base 12, capacidad 2, adicional 4: 1–2 platos requieren 12 minutos;
3–4 requieren 16; 5–6 requieren 20. Los platos se consideran preparados en
paralelo. Esta primera versión no modela la carga de otras comandas ni la
capacidad compartida de equipos entre platos diferentes.

Para el menú del día, se consideran tanto el fondo como la entrada. Las variantes
con el mismo fondo o entrada comparten su cantidad, incluso con distinto tipo de
menú. Los productos sin configuración o eliminados usan el tiempo general de
respaldo. Desactivar la disponibilidad no borra la configuración de preparación.

Ambas acciones de inicio (`ProductionTickets::advance` y `bulkStatus`) guardan
`production_tickets.preparation_minutes` junto con `started_at` dentro de la
transacción del cambio de estado. El endpoint lo expone como `preparationMinutes`.
Cambiar después el catálogo o el respaldo global no modifica ese valor; los pedidos
todavía pendientes se calculan al comenzar su preparación. Al pasar a listos se
utiliza el límite global de entrega, aunque se conserva la estimación histórica.

La consulta del Dashboard compara la hora de inicio más los minutos guardados
contra la hora actual. El navegador usa los mismos minutos para el cronómetro,
el color y la alerta sonora, que continúa siendo una por comanda y estado.

La migración `2026_12_01_000003_add_dish_preparation_times.php` añade los campos sin
alterar el catálogo ni las comandas existentes. Debe aplicarse en cada instalación
del backend antes de publicar esta versión. La configuración está disponible en
el editor del sistema Laravel; el editor público legado de Neon queda separado.

Las pruebas de `DashboardKitchenTimingTest.php` verifican límites personalizados,
cambios de configuración, igualdad exacta con el límite, relojes por estado, estados
sin hora, alertas desactivadas, sonido y pedidos cerrados. Las pruebas del frontend
comprueban esos límites por estado y el texto de la alerta del Dashboard.
`PreparationTimeTest.php` cubre cantidades, capacidad, menús mixtos, respaldos,
validación del catálogo, ambos caminos de inicio, persistencia del cálculo y
coincidencia exacta con el límite del Dashboard.
