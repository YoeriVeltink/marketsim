from marketsim.orderbook import OrderBook, Trade
from marketsim.order import Order, OrderSide
from marketsim.trader import Trader

class Engine:
    def __init__(self, traders: list[Trader]):
        self.time = 0
        self.orderbook = OrderBook()
        self.traders = traders
        self.id_to_trader: dict[str, Trader] = {t.id: t for t in traders}

    def simulate(self, steps: int):
        while self.time < steps:
            state = self.orderbook.summarize()
            print(state)
            print(self.orderbook.outstanding_orders_per_id())
            orders = []
            for trader in self.traders:
                orders += trader.run(state,
                                     self.orderbook.outstanding_orders_per_id()[trader.id]) #For now traders don't receive history

            filled = []
            for order in orders:
                filled += self.orderbook.place_order(order)

            for trade in filled:
                taker = self.id_to_trader[trade.taker]
                maker = self.id_to_trader[trade.maker]
                if trade.taker_side == OrderSide.BUY:
                    taker._increment_position(trade.size)
                    taker._increment_balance(-trade.price*trade.size)
                    maker._increment_position(-trade.size)
                    maker._increment_balance(trade.price*trade.size)
                else:
                    taker._increment_position(-trade.size)
                    taker._increment_balance(trade.price*trade.size)
                    maker._increment_position(trade.size)
                    maker._increment_balance(-trade.price*trade.size)

            
            


            self.time += 1
          
