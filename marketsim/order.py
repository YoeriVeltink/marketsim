from dataclasses import dataclass
from enum import Enum

class OrderSide(Enum):
    SELL = 0
    BUY = 1

class OrderType(Enum):
    IOC = 0
    LIMIT = 1

@dataclass
class Order:
    side: OrderSide
    size: int #hundreds of asset
    price: int #cents (hundreds of currency)
    owner: str
    type: OrderType