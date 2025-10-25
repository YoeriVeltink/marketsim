from abc import ABC, abstractmethod
from dataclasses import dataclass
import uuid
from marketsim.order import Order

@dataclass(frozen=True)
class TraderStateSnapshot:
    position: int
    balance: float

class Trader(ABC):
    def __init__(self, name:str, starting_balance):
        self.name = name
        self.id = uuid.uuid4()
        self.starting_balance = starting_balance

    @abstractmethod
    def run(self, 
            orderbook_state: tuple[list[tuple[int,int]], list[tuple[int,int]]], 
            outstanding_orders: tuple[Order],
            trader_state: TraderStateSnapshot) -> list[Order]:
        pass