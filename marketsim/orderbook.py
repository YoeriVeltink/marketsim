from dataclasses import dataclass
from typing import Optional
from marketsim.order import Order, OrderSide, OrderType
from sortedcontainers import SortedDict
from collections import deque
from collections import defaultdict

@dataclass(frozen=True)
class Trade:
    taker: str
    maker: str
    taker_side: OrderSide
    size: int
    price: int

class OrderBook:
    def __init__(self):
        self.bids: SortedDict[int, deque[Order]] = SortedDict() #maps prices to orders
        self.asks: SortedDict[int, deque[Order]] = SortedDict()

    def pop_ask_order(self) -> None:
        if not self.asks:
            return
        _, best_asks = self.asks.peekitem(index=0)
        best_asks.popleft()
        if not best_asks:
            self.asks.popitem(index=0)

    def pop_bid_order(self) -> None:
        if not self.bids:
            return
        _, best_bids = self.bids.peekitem(index=-1)
        best_bids.popleft()
        if not best_bids:
            self.bids.popitem(index=0)

    def get_best_ask_order(self) -> Optional[Order]:
        if not self.asks:
            return None
        _, best_asks = self.asks.peekitem(index=0)
        return best_asks[0] if best_asks else None
    
    def get_best_bid_order(self) -> Optional[Order]:
        if not self.bids:
            return None
        _, best_bids = self.bids.peekitem(index=-1)
        return best_bids[0] if best_bids else None
    
    def _insert(self, order: Order) -> None:
        if order.side == OrderSide.BUY:
            existing_orders_at_price = self.bids.get(order.price)
            if existing_orders_at_price is None:
                self.bids[order.price] = deque([order])
            else:
                existing_orders_at_price.append(order)
        else: #SELL
            existing_orders_at_price = self.asks.get(order.price)
            if existing_orders_at_price is None:
                self.asks[order.price] = deque([order])
            else:
                existing_orders_at_price.append(order)

    def summarize(self) -> tuple[tuple[tuple[int,int]],tuple[tuple[int,int]]]:
        bids = [(price, sum(o.size for o in orders)) for price, orders in reversed(self.bids.items())]
        asks = [(price, sum(o.size for o in orders)) for price, orders in self.asks.items()]
        return tuple(bids), tuple(asks)
    
    #maps trader.id to all trader's outstanding orders
    def outstanding_orders_per_id(self) -> dict[str, tuple[Order]]:
        id_to_orders = defaultdict(list)
        for _, orders in reversed(self.bids.items()):
            for o in orders:
                id_to_orders[o.owner].append(o)

        for _, orders in self.asks.items():
            for o in orders:
                id_to_orders[o.owner].append(o)

        for id in id_to_orders.keys():
            id_to_orders[id] = tuple(id_to_orders[id]) #might not be necessary, traders don't want to tamper with their own view
        
        return id_to_orders

    
    #Returns a list of filled (partial) orders as Trade
    #Taker gets the maker price
    def place_order(self, order: Order) -> list[Trade]:
        filled: list[Trade] = list()

        #Try to match first
        if order.side == OrderSide.BUY:
            best_ask = self.get_best_ask_order()                

            while best_ask is not None and order.size > 0 and best_ask.price <= order.price:
                if order.size < best_ask.size:
                    fill = Trade(taker=order.owner, 
                                 maker=best_ask.owner, 
                                 taker_side=order.side,
                                 size=order.size, 
                                 price=best_ask.price)
                    order.size = 0
                    best_ask.size -= fill.size
                elif order.size == best_ask.size:
                    fill = Trade(taker=order.owner, 
                                 maker=best_ask.owner, 
                                 taker_side=order.side,
                                 size=order.size, 
                                 price=best_ask.price)
                    order.size = 0
                    self.pop_ask_order()
                else:
                    fill = Trade(taker=order.owner, 
                                 maker=best_ask.owner, 
                                 taker_side=order.side,
                                 size=best_ask.size, #Note this one's different
                                 price=best_ask.price)
                    order.size -= best_ask.size
                    self.pop_ask_order()
                
                filled.append(fill)
                best_ask = self.get_best_ask_order()

        else: #OrderSide is SELL
            best_bid = self.get_best_bid_order()

            while best_bid is not None and order.size > 0 and best_bid.price >= order.price:
                if order.size < best_bid.size:
                    fill = Trade(taker=order.owner,
                                maker=best_bid.owner,
                                taker_side=order.side,
                                size=order.size,
                                price=best_bid.price)
                    order.size = 0
                    best_bid.size -= fill.size
                elif order.size == best_bid.size:
                    fill = Trade(taker=order.owner,
                                maker=best_bid.owner,
                                taker_side=order.side,
                                size=order.size,
                                price=best_bid.price)
                    order.size = 0
                    self.pop_bid_order()
                else:
                    fill = Trade(taker=order.owner,
                                maker=best_bid.owner,
                                taker_side=order.side,
                                size=best_bid.size,
                                price=best_bid.price)
                    order.size -= best_bid.size
                    self.pop_bid_order()

                filled.append(fill)
                best_bid = self.get_best_bid_order()
    

        if order.type==OrderType.LIMIT and order.size > 0:
            self._insert(order)

        return filled