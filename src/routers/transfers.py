from fastapi import APIRouter, Request, Depends, HTTPException

from src.schemas.transfer_schemas import TransferRequest, TransferResponse
from src.services import transfer_service
from src.middlewares.session_middleware import require_session
from src.utils.logger import log_event


router = APIRouter()


@router.post(
    "/transfers",
    response_model=TransferResponse,
    response_model_by_alias=True,
)
async def create_transfer(
    payload: TransferRequest,
    request: Request,
    session: dict = Depends(require_session),
):
    trace_id = request.state.trace_id

    session_user_id = str(session.get("userId") or session.get("user_id") or "")
    body_user_id = str(payload.user_id_origen)

    if not session_user_id or session_user_id != body_user_id:
        log_event(
            "warning",
            "Intento de transferencia con user_id mismatch",
            traceId=trace_id,
            operation="transfer.create",
            status="ERROR",
            httpStatus=403,
            errorCode="USER_MISMATCH",
        )
        raise HTTPException(
            status_code=403,
            detail={"errorCode": "USER_MISMATCH", "message": "El usuario no coincide con la sesión"},
        )

    result = await transfer_service.execute_transfer(
        user_id_origen=payload.user_id_origen,
        telefono_destino=payload.telefono_destino,
        monto=payload.monto,
        descripcion=payload.descripcion,
        trace_id=trace_id,
    )
    return result
