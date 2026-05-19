import asyncpg
from typing import Optional, Dict

from src.config.database import get_db_pool


def _mask_account(numero_cuenta: str) -> str:
    if len(numero_cuenta) <= 4:
        return numero_cuenta
    return "****" + numero_cuenta[-4:]


async def find_account_by_user_id(user_id: str) -> Optional[Dict]:
    pool = get_db_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT c.id,
                   c.numero_cuenta,
                   c.saldo,
                   c.estado AS cuenta_estado,
                   u.id AS usuario_id,
                   u.nombre,
                   u.apellido,
                   u.numero_celular,
                   u.estado AS usuario_estado
            FROM cuentas c
            JOIN usuarios u ON c.usuario_id = u.id
            WHERE u.id = $1
            """,
            user_id,
        )
        if not row:
            return None

        account = dict(row)
        account["numero_cuenta_enmascarado"] = _mask_account(account["numero_cuenta"])
        return account


async def find_account_by_phone(telefono: str) -> Optional[Dict]:
    pool = get_db_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT c.id,
                   c.numero_cuenta,
                   c.estado AS cuenta_estado,
                   u.id AS usuario_id,
                   u.nombre,
                   u.apellido,
                   u.numero_celular,
                   u.estado AS usuario_estado
            FROM cuentas c
            JOIN usuarios u ON c.usuario_id = u.id
            WHERE u.numero_celular = $1
            """,
            telefono,
        )
        if not row:
            return None

        account = dict(row)
        account["numero_cuenta_enmascarado"] = _mask_account(account["numero_cuenta"])
        return account


async def execute_transfer(
    cuenta_origen_id: str,
    cuenta_destino_id: str,
    monto,
    trace_id: str,
    descripcion: Optional[str],
) -> str:
    pool = get_db_pool()
    async with pool.acquire() as conn:
        try:
            transferencia_id = await conn.fetchval(
                "SELECT ejecutar_transferencia($1, $2, $3, $4, $5)",
                cuenta_origen_id,
                cuenta_destino_id,
                monto,
                trace_id,
                descripcion,
            )
            return str(transferencia_id)
        except asyncpg.RaiseError as e:
            error_code = str(e).strip()
            raise ValueError(error_code)
