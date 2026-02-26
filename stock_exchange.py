class Order:
    def __init__(self, order_id, side, price, quantity):
        self.id = order_id
        self.side = side
        self.price = price
        self.quantity = quantity
        self.next = None

class PriceNode:

    def __init__(self,price):
        self.price=price
        self.head=None
        self.tail=None
        self.left=None
        self.right=None
        self.height=1

    def add_order(self,order):
        if not self.head:
            self.head=self.tail=order
        else:
            self.tail.next=order
            self.tail=order
    def remove_head_order(self):
        if not self.head:
            return
        self.head=self.head.next
        if not self.head:
            self.tail=None

class AVLTree:

    def __init__(self):
        self.root=None

    def height(self,node):
        return  node.height if node else 0
    
    def update_height(self,node):
        return 1+max(self.height(node.left),self.height(node.right))
    
    def balance_factor(self,node):
        return self.height(node.left) - self.height(node.right)
    
    # right - rotation
    def rotate_right(self,y):

        x = y.left
        T2 = x.right

        x.right = y
        y.left = T2

        self.update_height(y)
        self.update_height(x)

        return x
    
    def rotate_left(self,x):

        y = x.right
        T2 = y.left

        y.left = x
        x.right = T2

        self.update_height(x)
        self.update_height(y)

        return y
    
    # Insert Price node

    def insert(self,node,price):

        if not node:
            return PriceNode(price)
        if price<node.price:
            node.left = self.insert(node.left,price)
        elif price>node.price:
            node.right = self.insert(node.right,price)
        else: 
            return node
        

        self.update_height(node)
        balance = self.balance_factor(node)

        if balance>1 and price<node.left.price:
            return self.rotate_right(node)
        if balance<-1 and price>node.right.price:
            return self.rotate_left(node)
        if balance>1 and price>node.left.price:
            node.left = self.rotate_left(node.left)
            return self.rotate_right(node)
        if balance<-1 and price<node.right.price:
            node.right = self.rotate_right(node.right)
            return self.rotate_left(node)
        return node
    
    def get_min(self,node):
        while node and node.left:
            node=node.left
        return node
    def get_max(self,node):

        while node and node.right:
            node = node.right
        return node
    
    def delete(self,node,price):

        if not node:
            return node
        
        if price< node.price:
            node.left = self.delete(node.left,price)

        elif price>node.price:
            node.right = self.delete(node.right,price)
        else:
            if not node.left:
                return node.right
            elif not node.right:
                return node.left
            
            temp = self.get_min(node.right)
            node.price = temp.price
            node.head = temp.head
            node.tail = temp.tail
            node.right = self.delete(node.right, temp.price)

        self.update_height(node)
        balance = self.balance_factor(node)

        if balance > 1:
            if self.balance_factor(node.left) >= 0:
                return self.rotate_right(node)
            else:
                node.left = self.rotate_left(node.left)
                return self.rotate_right(node)

        if balance < -1:
            if self.balance_factor(node.right) <= 0:
                return self.rotate_left(node)
            else:
                node.right = self.rotate_right(node.right)
                return self.rotate_left(node)

        return node
    
    def search(self, node, price):
        if not node or node.price == price:
            return node
        if price < node.price:
            return self.search(node.left, price)
        return self.search(node.right, price)
    

class MatchingEngine:
    def __init__(self):
        self.buy_tree = AVLTree()
        self.sell_tree = AVLTree()
        self.order_id = 0

    def place_order(self, side, price, quantity):
        self.order_id += 1
        order = Order(self.order_id, side, price, quantity)

        if side == "BUY":
            self.match_buy(order)
            if order.quantity > 0:
                self.buy_tree.root = self.buy_tree.insert(self.buy_tree.root, price)
                node = self.buy_tree.search(self.buy_tree.root, price)
                node.add_order(order)

        else:
            self.match_sell(order)
            if order.quantity > 0:
                self.sell_tree.root = self.sell_tree.insert(self.sell_tree.root, price)
                node = self.sell_tree.search(self.sell_tree.root, price)
                node.add_order(order)

    def match_buy(self, order):
        while order.quantity > 0:
            best_sell = self.sell_tree.get_min(self.sell_tree.root)
            if not best_sell or order.price < best_sell.price:
                break

            self.execute_trade(order, best_sell, self.sell_tree)

    def match_sell(self, order):
        while order.quantity > 0:
            best_buy = self.buy_tree.get_max(self.buy_tree.root)
            if not best_buy or order.price > best_buy.price:
                break

            self.execute_trade(order, best_buy, self.buy_tree)

    def execute_trade(self, incoming, price_node, tree):
        existing = price_node.head
        trade_qty = min(incoming.quantity, existing.quantity)

        print(f"TRADE: {trade_qty} @ {price_node.price}")

        incoming.quantity -= trade_qty
        existing.quantity -= trade_qty

        if existing.quantity == 0:
            price_node.remove_head_order()

        if not price_node.head:
            tree.root = tree.delete(tree.root, price_node.price)

    def print_book(self):
        print("\nBUY SIDE:")
        self.print_tree(self.buy_tree.root, reverse=True)

        print("\nSELL SIDE:")
        self.print_tree(self.sell_tree.root, reverse=False)

    def print_tree(self, node, reverse=False):
        if not node:
            return
        if reverse:
            self.print_tree(node.right, reverse)
        else:
            self.print_tree(node.left, reverse)

        orders = []
        current = node.head
        while current:
            orders.append(current.quantity)
            current = current.next

        print(f"Price {node.price} -> {orders}")

        if reverse:
            self.print_tree(node.left, reverse)
        else:
            self.print_tree(node.right, reverse)

engine = MatchingEngine()

engine.place_order("BUY", 100, 10)
engine.place_order("BUY", 101, 5)
engine.place_order("SELL", 99, 7)
engine.place_order("SELL", 101, 4)

engine.print_book()

    

