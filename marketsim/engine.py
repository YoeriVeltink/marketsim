from marketsim.orderbook import OrderBook, Trade
from marketsim.order import Order, OrderSide
from marketsim.trader import Trader, TraderStateSnapshot
from dataclasses import dataclass

#For internal record keeping of a trader
class TraderState: 
    def __init__(self, trader: Trader):
        self.position = 0
        self.balance = trader.starting_balance

    def _increment_position(self, increment: int):
        self.position += increment

    def _increment_balance(self, increment: int):
        self.balance += increment


class Engine:
    def __init__(self, traders: list[Trader]):
        self.time = 0
        self.orderbook = OrderBook()
        self.traders = traders
        self.id_to_trader_state: dict[str, TraderState] = {t.id: TraderState(t) for t in traders}

        #data
        self.mid_history = []

    def simulate(self, steps: int) -> list[int]:
        while self.time < steps:
            state = self.orderbook.summarize()
            
            if state[0] and state[1]: #at least one bid and ask exist
                self.mid_history.append((state[0][0][0]+state[1][0][0])//2)
            else:
                self.mid_history.append(None)
            print(state)
            # print(self.orderbook.outstanding_orders_per_id())
            

            orders = []
            for trader in self.traders:
                snapshot = TraderStateSnapshot(
                    position = self.id_to_trader_state[trader.id].position,
                    balance = self.id_to_trader_state[trader.id].balance
                )


                orders += trader.run(state,
                                     self.orderbook.outstanding_orders_per_id()[trader.id],
                                     snapshot) #For now traders don't receive history
                
                print(trader.name, snapshot)

            filled = []
            for order in orders:
                filled += self.orderbook.place_order(order)

            for trade in filled:
                taker_state = self.id_to_trader_state[trade.taker]
                maker_state = self.id_to_trader_state[trade.maker]
                if trade.taker_side == OrderSide.BUY:
                    taker_state._increment_position(trade.size)
                    taker_state._increment_balance(-trade.price*trade.size)
                    maker_state._increment_position(-trade.size)
                    maker_state._increment_balance(trade.price*trade.size)
                else:
                    taker_state._increment_position(-trade.size)
                    taker_state._increment_balance(trade.price*trade.size)
                    maker_state._increment_position(trade.size)
                    maker_state._increment_balance(-trade.price*trade.size)

            
            


            self.time += 1
          
        return self.mid_history