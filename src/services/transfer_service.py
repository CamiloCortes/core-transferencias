from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, Dict

from fastapi import HTTPException

from src.repositories import transfer_repository
from src.utils.logger import log_event


def _format_destination_name(nombre: str, apellido: str) -> str:
    first_name = (nombre or "").split()[0] if nombre else ""
    last_initial = (apellido or "")[:1]
    return f"{first_name} {last_initial}." if last_initial else first_name


async def execute_transfer(
    user_id_origen: str,
    telefono_destino: str,
    monto: Decimal,
    descripcion: Optional[str],
    trace_id: Optional[str] = None,
) -> Dict:
    cuenta_origen = await transfer_repository.find_account_by_user_id(user_id_origen)
    if not cuenta_origen:
        log_event(
            "warning",
            "Cuenta origen no encontrada",
            traceId=trace_id,
            operation="transfer.execute",
            status="ERROR",
            httpStatus=404,
            errorCode="ACCOUNT_NOT_FOUND",
        )
        raise HTTPException(
            status_code=404,
            detail={"errorCode": "ACCOUNT_NOT_FOUND", "message": "Cuenta origen no encontrada"},
        )

    if cuenta_origen.get("usuario_estado") != "ACTIVO":
        log_event(
            "warning",
            "Usuario origen inactivo",
            traceId=trace_id,
            operation="transfer.execute",
            status="ERROR",
            httpStatus=403,
            errorCode="USER_INACTIVE",
        )
        raise HTTPException(
            status_code=403,
            detail={"errorCode": "USER_INACTIVE", "message": "Usuario origen inactivo"},
        )

    if cuenta_origen.get("cuenta_estado") != "ACTIVA":
        log_event(
            "warning",
            "Cuenta origen inactiva",
            traceId=trace_id,
            operation="transfer.execute",
            status="ERROR",
            httpStatus=403,
            errorCode="ACCOUNT_INACTIVE",
        )
        raise HTTPException(
            status_code=403,
            detail={"errorCode": "ACCOUNT_INACTIVE", "message": "Cuenta origen inactiva"},
        )

    cuenta_destino = await transfer_repository.find_account_by_phone(telefono_destino)
    if not cuenta_destino:
        log_event(
            "warning",
            "Teléfono destino no encontrado",
            traceId=trace_id,
            operation="transfer.execute",
            status="ERROR",
            httpStatus=404,
            errorCode="PHONE_NOT_FOUND",
        )
        raise HTTPException(
            status_code=404,
            detail={"errorCode": "PHONE_NOT_FOUND", "message": "Teléfono destino no encontrado"},
        )

    if cuenta_destino.get("usuario_estado") != "ACTIVO":
        log_event(
            "warning",
            "Usuario destino inactivo",
            traceId=trace_id,
            operation="transfer.execute",
            status="ERROR",
            httpStatus=403,
            errorCode="USER_INACTIVE",
        )
        raise HTTPException(
            status_code=403,
            detail={"errorCode": "USER_INACTIVE", "message": "Usuario destino inactivo"},
        )

    if cuenta_destino.get("cuenta_estado") != "ACTIVA":
        log_event(
            "warning",
            "Cuenta destino inactiva",
            traceId=trace_id,
            operation="transfer.execute",
            status="ERROR",
            httpStatus=403,
            errorCode="ACCOUNT_INACTIVE",
        )
        raise HTTPException(
            status_code=403,
            detail={"errorCode": "ACCOUNT_INACTIVE", "message": "Cuenta destino inactiva"},
        )

    if str(cuenta_origen.get("usuario_id")) == str(cuenta_destino.get("usuario_id")):
        log_event(
            "warning",
            "Transferencia al mismo usuario no permitida",
            traceId=trace_id,
            operation="transfer.execute",
            status="ERROR",
            httpStatus=400,
            errorCode="SAME_USER_TRANSFER",
        )
        raise HTTPException(
            status_code=400,
            detail={"errorCode": "SAME_USER_TRANSFER", "message": "No puede transferirse a sí mismo"},
        )

    try:
        transferencia_id = await transfer_repository.execute_transfer(
            str(cuenta_origen["id"]),
            str(cuenta_destino["id"]),
            monto,
            trace_id or "",
            descripcion,
        )
    except ValueError as e:
        error_code = str(e).strip()
        if error_code == "SALDO_INSUFICIENTE":
            mapped = {
                "errorCode": "INSUFFICIENT_BALANCE",
                "message": "Saldo insuficiente",
                "status_code": 400,
            }
        elif error_code in {"CUENTA_ORIGEN_INACTIVA", "CUENTA_DESTINO_INACTIVA"}:
            mapped = {
                "errorCode": "ACCOUNT_INACTIVE",
                "message": "Cuenta inactiva",
                "status_code": 403,
            }
        else:
            mapped = {
                "errorCode": "TRANSFER_ERROR",
                "message": "Error en la transferencia",
                "status_code": 500,
            }

        log_event(
            "warning" if mapped["status_code"] < 500 else "error",
            f"Error en la transferencia: {error_code}",
            traceId=trace_id,
            operation="transfer.execute",
            status="ERROR",
            httpStatus=mapped["status_code"],
            errorCode=mapped["errorCode"],
        )
        raise HTTPException(
            status_code=mapped["status_code"],
            detail={"errorCode": mapped["errorCode"], "message": mapped["message"]},
        )

    response = {
        "transferenciaId": transferencia_id,
        "monto": monto,
        "cuentaOrigen": cuenta_origen["numero_cuenta_enmascarado"],
        "cuentaDestino": cuenta_destino["numero_cuenta_enmascarado"],
        "nombreDestino": _format_destination_name(
            cuenta_destino.get("nombre"),
            cuenta_destino.get("apellido"),
        ),
        "fechaTransaccion": datetime.now(timezone.utc).isoformat(),
        "estado": "EXITOSA",
    }

    log_event(
        "info",
        "Transferencia ejecutada exitosamente",
        traceId=trace_id,
        operation="transfer.execute",
        status="SUCCESS",
        httpStatus=200,
        errorCode="",
    )

    return response
