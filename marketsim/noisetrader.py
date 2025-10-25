from marketsim.trader import Trader
from marketsim.order import Order, OrderSide, OrderType
from marketsim.engine import TraderStateSnapshot
from numpy import random

class NoiseTrader(Trader):
    def __init__(self, name, starting_balance, size, seed):
        super().__init__(name, starting_balance)
        self.size = size
        self.rng = random.default_rng(seed=seed)

    def run(self, 
            orderbook_state: tuple[list[tuple[int,int]], list[tuple[int,int]]],
            outstanding_orders: tuple[Order],
            trader_state: TraderStateSnapshot) -> list[Order]:
        orders = []
        bids = orderbook_state[0]
        asks = orderbook_state[1]

        best_bid = None
        best_ask = None
        if bids:
            best_bid = bids[0][0]
        if asks:
            best_ask = asks[0][0]
        
        print(best_ask, best_bid)

        if self.rng.binomial(n=1, p=0.5): #Bernoulli -> True/False
            if best_ask is not None:
                orders.append(Order(OrderSide.BUY, self.size, best_ask, self.id, OrderType.IOC))
                print("Gonna try to buy")
        else:
            if best_bid is not None:
                orders.append(Order(OrderSide.SELL, self.size, best_bid, self.id, OrderType.IOC))
                print("Gonna try to sell")

        return orders