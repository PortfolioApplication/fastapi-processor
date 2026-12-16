from pydantic import BaseModel

from portfolio_backend.core.exceptions import ValidationException


def reject_null_values(payload: BaseModel, required_fields: tuple[str, ...]) -> None:
    for field in required_fields:
        if field in payload.model_fields_set and getattr(payload, field) is None:
            raise ValidationException(f"{field} cannot be null")
