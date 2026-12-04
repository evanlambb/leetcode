class Solution:
    def findClosestElements(self, arr: List[int], k: int, x: int) -> List[int]:
        
        h = []

        for a in arr:
            diff = abs(a - x)

            if len(h) == k:
                worst, point = h[0]
                worst *= -1
                if diff < worst or diff == worst and a < point:
                    heapq.heappop(h)
                    heapq.heappush(h, (diff * -1, a))
            else:
                heapq.heappush(h, (diff * -1, a))

        a = []

        for score, p in h:
            a.append(p)

        return sorted(a)