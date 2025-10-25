from marketsim.trader import Trader
from marketsim.order import Order, OrderSide, OrderType
from marketsim.engine import TraderStateSnapshot

def sum_outstanding_bids(outstanding_orders: tuple[Order]) -> int:
    sum = 0
    for o in outstanding_orders:
        if o.side == OrderSide.BUY:
            sum += o.size
    return sum

def sum_outstanding_asks(outstanding_orders: tuple[Order]) -> int:
    sum = 0
    for o in outstanding_orders:
        if o.side == OrderSide.SELL:
            sum += o.size
    return sum

class Marketmaker(Trader):
    def __init__(self, name, spread, position_limit, default_mid, size, starting_balance):
        super().__init__(name, starting_balance)
        self.spread = spread
        self.position_limit = position_limit
        self.default_mid = default_mid
        self.size = size

    def run(self, 
            orderbook_state: tuple[list[tuple[int,int]], list[tuple[int,int]]],
            outstanding_orders: tuple[Order],
            trader_state: TraderStateSnapshot) -> list[Order]:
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
        
        max_buy = self.position_limit - trader_state.position - sum_outstanding_bids(outstanding_orders)
        max_sell = trader_state.position + self.position_limit - sum_outstanding_asks(outstanding_orders)
        orders.append(Order(OrderSide.BUY, min(max_buy, self.size), mid-self.spread//2, self.id, OrderType.LIMIT))
        orders.append(Order(OrderSide.SELL, min(max_sell, self.size), mid+self.spread//2, self.id, OrderType.LIMIT))
        return orders