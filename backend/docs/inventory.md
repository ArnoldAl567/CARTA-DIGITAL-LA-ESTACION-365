# Organización del backend de Inventario

Inventario está dividido en tres responsabilidades. Las rutas y las respuestas
JSON existentes se conservan, de modo que el frontend utiliza las mismas URLs.

| Ubicación | Responsabilidad |
| --- | --- |
| `app/Http/Controllers/Inventory/` | Recibir solicitudes validadas, obtener el usuario de la sesión y delegar la operación. |
| `app/Http/Requests/Inventory/` | Reglas de entrada, autorización, mensajes de validación y normalización de campos. |
| `app/Services/Inventory/` | Consultas, operaciones y transacciones de cada recurso. |
| `app/Services/InventoryLedger.php` | Cálculo de costos, actualización de existencias, uso de insumos y lotes, reversión de compras y consumo de pedidos. |

Esta separación utiliza los [Form Requests de Laravel](https://laravel.com/php/docs/validation#form-request-validation).

## Cómo localizar una operación

| Recurso | Controlador | Validación principal | Servicio |
| --- | --- | --- | --- |
| Vista general | `OverviewController` | `InventoryOverviewRequest` | `InventoryOverview` |
| Unidades | `UnitController` | `SaveUnitRequest` | `InventoryUnits` |
| Proveedores | `SupplierController` | `SaveSupplierRequest` | `InventorySuppliers` |
| Insumos | `ItemController` | `SaveItemRequest` | `InventoryItems` |
| Categorías | `CategoryController` | `SaveCategoryRequest` | `InventoryCategories` |
| Compras y anulaciones | `PurchaseController` | `StorePurchaseRequest`, `CancelPurchaseRequest` | `InventoryPurchases` |
| Movimientos | `MovementController` | `RecordMovementRequest` | `InventoryMovements` |
| Recetas | `RecipeController` | `SaveRecipeRequest` | `InventoryRecipes` |
| Lotes | `BatchController` | `ProduceBatchRequest` | `InventoryBatches` |
| Planificación diaria | `DailyPlanController` | `SaveDailyPlanRequest`, `ListDailyAvailabilityRequest` | `InventoryDailyPlans`, `DailyProduction` |
| Consumo por pedido | `ConsumptionController` | Identificador del pedido en la ruta | `InventoryLedger` |

La configuración actual mantiene desactivada la disponibilidad diaria. Sus rutas
conservan la respuesta 404 cuando está deshabilitada, antes de validar el contenido
de la solicitud.

Las URLs de maestros siguen siendo `/local-api/inventory/master/units`,
`/suppliers` y `/items`, pero cada una tiene su propio controlador y validación.
Crear y editar siguen utilizando el mismo endpoint, con `id` opcional para editar.

## Validación de entrada y reglas de negocio

Los Form Requests comprueban tipos, límites, listas, claves existentes, unicidad y
formatos como el contacto de nueve dígitos. Las categorías y los motivos de
anulación se normalizan antes de validar. Los controladores pasan únicamente los
campos validados a los servicios; el actor se obtiene de la sesión, no del cuerpo.

`SaveInventoryRecordRequest` reutiliza las reglas de identificador y nombre entre
unidades, proveedores e insumos. Para una edición, el identificador que se excluye
de las reglas de unicidad se convierte primero a un entero seguro. El campo `id`
no forma parte de los datos enviados a la actualización de la fila.

Las reglas que dependen del estado del inventario permanecen dentro de los servicios
y sus transacciones. Por ejemplo:

- Una compra no puede anularse si sus insumos tienen salidas posteriores.
- La unidad de un insumo referenciado no puede cambiar.
- Una categoría con insumos no puede eliminarse.
- Una receta con porciones existentes conserva las restricciones de cambio de modo.
- El rendimiento de un lote y la versión de un plan deben coincidir con los datos actuales.
- Los movimientos manuales siguen limitados a salidas y al flujo existente de merma de lotes.

Estas comprobaciones se ejecutan bajo el bloqueo de `InventoryLedger`, donde se
coordinan las escrituras. Trasladarlas únicamente a la validación HTTP dejaría un
intervalo entre comprobar el estado y modificarlo.

## Integridad de las operaciones

Las compras, los movimientos y la producción conservan su `request_id` para que un
reintento no duplique registros. Las escrituras y sus auditorías mantienen la misma
transacción. Si falta un insumo durante la producción, se revierten también los
descuentos de componentes anteriores y el lote que se estaba creando.

Los importes siguen expresados en céntimos y las cantidades de insumos en milésimas.
Los redondeos y la reversión al costo original de una compra permanecen en
`InventoryLedger`; no deben repetirse en los controladores o Form Requests.

## Pruebas

Las pruebas funcionales existentes están en `tests/Feature/RestaurantOperationsTest.php`.
`tests/Feature/InventoryRequestsTest.php` añade casos de entrada inválida, permisos,
unicidad durante la edición, campos persistidos, operaciones de servicios sin una
petición HTTP, reintentos y reversión completa de una producción fallida.

Desde `backend/`, con la instancia local del proyecto iniciada:

```powershell
$env:XDEBUG_MODE='off'
$env:DB_HOST='127.0.0.1'
$env:DB_PORT='55436'
$env:DB_DATABASE='estacion_operaciones_test'
$env:DB_URL=''
php -d xdebug.mode=off vendor/phpunit/phpunit/phpunit --no-progress
```

`phpunit.xml` utiliza la base `estacion_operaciones_test`. Las pruebas de integración
emplean `RefreshDatabase`; deben ejecutarse en esa base local de pruebas.
