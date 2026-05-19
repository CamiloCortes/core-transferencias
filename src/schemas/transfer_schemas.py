from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class TransferRequest(BaseModel):
    user_id_origen: str = Field(..., alias="userIdOrigen")
    telefono_destino: str = Field(..., alias="telefonoDestino", pattern=r"^\d{10}$")
    monto: Decimal = Field(..., gt=0)
    descripcion: Optional[str] = Field(None, max_length=255)

    model_config = {"populate_by_name": True}


class TransferResponse(BaseModel):
    transferencia_id: str = Field(..., alias="transferenciaId")
    monto: Decimal
    cuenta_origen: str = Field(..., alias="cuentaOrigen")
    cuenta_destino: str = Field(..., alias="cuentaDestino")
    nombre_destino: str = Field(..., alias="nombreDestino")
    fecha_transaccion: str = Field(..., alias="fechaTransaccion")
    estado: str

    model_config = {"populate_by_name": True}
