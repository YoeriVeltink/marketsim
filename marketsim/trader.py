from abc import ABC, abstractmethod
import uuid
from marketsim.order import Order

class Trader(ABC):
    def __init__(self, name:str):
        self.name = name
        self.position = 0
        self.balance = 0
        self.mid_price_history = []
        self.id = uuid.uuid4()

    def _increment_position(self, increment: int):
        self.position += increment

    def _increment_balance(self, increment: int):
        self.balance += increment

    @abstractmethod
    def run(self, 
            orderbook_state: tuple[list[tuple[int,int]], list[tuple[int,int]]], 
            outstanding_orders: tuple[Order]) -> list[Order]:
        pass