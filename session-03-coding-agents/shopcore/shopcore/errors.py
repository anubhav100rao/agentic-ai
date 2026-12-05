"""Domain errors. Raise these (never bare ValueError/RuntimeError) from shopcore code."""


class ShopError(Exception):
    """Base class for every error shopcore raises on purpose."""


class ValidationError(ShopError):
    pass


class CurrencyMismatch(ShopError):
    pass


class NotFound(ShopError):
    pass


class ConfigError(ShopError):
    pass


class InsufficientStock(ShopError):
    def __init__(self, sku: str, requested: int, available: int) -> None:
        super().__init__(f"{sku}: requested {requested}, available {available}")
        self.sku = sku
        self.requested = requested
        self.available = available


class InvalidTransition(ShopError):
    pass


class CouponRejected(ShopError):
    """reason is one of: unknown, expired, min_spend, already_used."""

    def __init__(self, code: str, reason: str) -> None:
        super().__init__(f"coupon {code} rejected: {reason}")
        self.code = code
        self.reason = reason


class PaymentDeclined(ShopError):
    pass


class GatewayTimeout(ShopError):
    pass
