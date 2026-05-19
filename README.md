# Core Transferencias

Servicio FastAPI para el Core de transferencias del sistema financiero.

## Descripción

`core-transferencias` expone un endpoint seguro para ejecutar transferencias entre cuentas. El servicio valida sesión, verifica que el usuario origen y destino estén activos, comprueba que el teléfono destino exista, y ejecuta la operación de forma atómica mediante un stored procedure en PostgreSQL.

## Estructura principal

- `src/main.py` - aplicación FastAPI y configuración del ciclo de vida
- `src/routers/transfers.py` - endpoint HTTP protegido por sesión
- `src/services/transfer_service.py` - lógica de negocio y validaciones
- `src/repositories/transfer_repository.py` - acceso a PostgreSQL y ejecución del stored procedure
- `src/schemas/transfer_schemas.py` - modelos Pydantic para request/response
- `src/middlewares/session_middleware.py` - validación de sesión en Redis
- `src/config/database.py` - inicialización del pool asyncpg
- `src/config/redis.py` - cliente Redis asíncrono
- `src/utils/logger.py` - logging estructurado JSON

## Dependencias

Las dependencias principales están en `requirements.txt`.

- `fastapi`
- `uvicorn`
- `asyncpg`
- `redis`
- `python-dotenv`
- `pydantic`
- `python-json-logger`
- `bcrypt`

## Variables de entorno

El proyecto carga variables desde `.env` usando `python-dotenv`.

### Variables necesarias

```env
PORT=8003

POSTGRES_HOST=localhost
POSTGRES_PORT=5433
POSTGRES_DB=dbPruebaBackend
POSTGRES_USER=ADMBKN
POSTGRES_PASSWORD=${POSTGRES_PASSWORD}

REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=${REDIS_PASSWORD}

SESSION_ENCRYPTION_KEY=${SESSION_ENCRYPTION_KEY}
```

### Notas de seguridad

- No subas `.env` con valores secretos al repositorio.
- Usa `core-transferencias/.env.backup` como copia de configuración de ejemplo.
- Inserta los valores sensibles del lado del entorno (PowerShell, terminal, CI/CD, contenedor, etc.).

## Instalación

1. Crea un entorno virtual:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Instala dependencias:

```powershell
pip install -r requirements.txt
```

3. Configura las variables de entorno sensibles:

```powershell
$env:POSTGRES_PASSWORD = "tu_password"
$env:REDIS_PASSWORD = "tu_password_redis"
$env:SESSION_ENCRYPTION_KEY = "tu_clave_secreta"
```

4. Copia o adapta `core-transferencias/.env.backup` a `.env` si necesitas valores locales.

## Ejecución

```powershell
python -m uvicorn src.main:app --reload --port 8003
```

La API se expondrá en `http://127.0.0.1:8003`.

## API

### POST /core3/transfers

Ejecuta una transferencia entre cuentas.

- Request body: `TransferRequest`
- Response: `TransferResponse`
- Headers:
  - `x-session-id`: identificador de sesión
  - `x-trace-id`: identificador de trazabilidad opcional

### TransferRequest

```json
{
  "userIdOrigen": "uuid-del-usuario-origen",
  "telefonoDestino": "3001234567",
  "monto": 50000.00,
  "descripcion": "Pago de almuerzo"
}
```

### TransferResponse

```json
{
  "transferenciaId": "uuid-transferencia",
  "monto": 50000.00,
  "cuentaOrigen": "****0001",
  "cuentaDestino": "****0002",
  "nombreDestino": "Juan P.",
  "fechaTransaccion": "2026-05-19T12:00:00+00:00",
  "estado": "EXITOSA"
}
```

## Comportamiento clave

- `userIdOrigen` se valida contra la sesión del header para evitar suplantación.
- `telefonoDestino` se valida como `\d{10}`.
- El monto debe ser mayor a cero.
- La cuenta origen y destino deben existir y estar activas.
- Se evita la transferencia a sí mismo (`SAME_USER_TRANSFER`).
- La transacción se ejecuta en una sola operación atómica a través del stored procedure `ejecutar_transferencia`.
- Si el stored procedure lanza excepciones como `SALDO_INSUFICIENTE`, el servicio las traduce a errores HTTP apropiados.

## Documentación y pruebas

- Swagger UI: `http://127.0.0.1:8003/docs`
- Redoc: `http://127.0.0.1:8003/redoc`

## Recomendaciones

- Mantén `SESSION_ENCRYPTION_KEY` sincronizado con el Auth Service.
- No guardes secretos en el repositorio.
- Usa `.env.backup` para conservar la configuración de ejemplo no sensible.
