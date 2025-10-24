from dataclasses import dataclass
from enum import Enum

class OrderSide(Enum):
    SELL = 0
    BUY = 1

@dataclass
class Order:
    side: OrderSide
    size: int #hundreds of asset
    price: int #cents (hundreds of currency)
    owner: str