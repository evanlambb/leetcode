class Node:
    def __init__(self, key = -1, val = -1):
        self.val = val
        self.key = key
        self.next = None
        self.prev = None
class LRUCache:

    def __init__(self, capacity: int):
        self.cap = capacity
        self.start = Node()
        self.end = Node()
        self.start.val = 888
        self.end.val = 999

        self.start.next = self.end
        self.end.prev = self.start
        self.count = 0
        self.map = dict()

    def get(self, key: int) -> int:
        if key in self.map:
            n = self.map[key]
            n.prev.next = n.next
            n.next.prev = n.prev

            self.start.next.prev = n
            n.prev = self.start
            n.next = self.start.next
            self.start.next = n
            return self.map[key].val
        else:
            return -1


    def put(self, key: int, value: int) -> None:
        n = self.start
        # while n:
        #     print(f"{n.val} -> ", end="")
        #     n = n.next
        # print()
        if key not in self.map:
            # this is the fresh add case
            n = Node(key, value)
# Start <-> End
            # adding to the front of the linked list
            n.prev = self.start
            self.start.next.prev = n
            n.next = self.start.next
            self.start.next = n
            self.count += 1

            # add to the map
            self.map[key] = n

            if self.count > self.cap:
                # print("Cache is full")
                # we need to remove the LRU 
                lru = self.end.prev
                
                self.end.prev = lru.prev
                lru.prev.next = self.end

                # remove from the dict
                self.map.pop(lru.key)
                self.count -= 1
        else: 
            # we already have it in our map
            n = self.map[key]
            n.val = value
            n.prev.next = n.next
            n.next.prev = n.prev

            self.start.next.prev = n
            n.prev = self.start
            n.next = self.start.next
            self.start.next = n



# Your LRUCache object will be instantiated and called as such:
# obj = LRUCache(capacity)
# param_1 = obj.get(key)
# obj.put(key,value)