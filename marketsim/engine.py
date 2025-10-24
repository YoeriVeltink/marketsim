from marketsim.orderbook import OrderBook
from marketsim.order import Order
from marketsim.trader import Trader

class Engine:
    def __init__(self, traders: list[Trader]):
        self.time = 0
        self.orderbook = OrderBook()
        self.traders = traders

    def simulate(self, steps: int):
        while self.time < steps:
            state = self.orderbook.summarize()
            orders = []
            for trader in self.traders:
                orders += trader.run(state)

            for order in orders:
                self.orderbook.place_order(order, True)


            self.time += 1
            print(state)
    

        
