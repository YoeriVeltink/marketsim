from marketsim.trader import Trader
from marketsim.order import Order, OrderSide

class Marketmaker(Trader):
    def __init__(self, name, spread, position_limit, default_mid, size):
        super().__init__(name)
        self.spread = spread
        self.position_limit = position_limit
        self.default_mid = default_mid
        self.size = size

    def run(self, orderbook_state: tuple[list[tuple[int,int]], list[tuple[int,int]]]) -> list[Order]:
        orders = []
        bids = orderbook_state[0]
        asks = orderbook_state[1]

        mid = self.default_mid
        if bids and asks:
            mid = (bids[0][0]+asks[0][0])//2
        elif asks:
            mid = asks[0][0]-self.spread//2
        elif bids:
            mid = bids[0][0]+self.spread//2
        

        max_buy = self.position_limit - self.position
        max_sell = self.position + self.position_limit
        orders.append(Order(OrderSide.BUY, min(max_buy, self.size), mid-self.spread//2, self.name))
        orders.append(Order(OrderSide.SELL, min(max_sell, self.size), mid+self.spread//2, self.name))
        return orders
    