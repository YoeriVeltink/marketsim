from abc import ABC, abstractmethod
import uuid
from marketsim.order import Order

class Trader(ABC):
    def __init__(self, name:str):
        self.name = name
        self.position = 0
        self.pnl = 0
        self.mid_price_history = []

    @abstractmethod
    def run(self, orderbook_state: tuple[list[tuple[int,int]], list[tuple[int,int]]]) -> list[Order]:
        pass