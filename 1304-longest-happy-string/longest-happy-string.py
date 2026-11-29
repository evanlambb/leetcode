class Solution:
    def longestDiverseString(self, a: int, b: int, c: int) -> str:
        h = []
        prev1 = ""
        prev2 = ""
        if a != 0:
            heapq.heappush(h, (-1 * a, "a"))
        if b != 0:
            heapq.heappush(h, (-1 * b, "b"))
        if c != 0:
            heapq.heappush(h, (-1 * c, "c"))

        s = "" 

        while len(h) != 0:
            count1, c1 = heapq.heappop(h)
            count1 *= -1
            if not (prev2 == c1 and prev1 == c1):
                s += c1
                count1 -= 1
                prev2 = prev1 
                prev1 = c1
                if count1 != 0: 
                    heappush(h, (count1 * -1, c1))
                continue
            if len(h) > 0:
                # here, we already added 2 of the most frequent character. 
                count2, c2 = heapq.heappop(h)
                count2 *= -1
                s += c2
                count2 -= 1
                if count2 != 0:
                    heappush(h, (count2 * -1, c2))
                if count1 != 0:
                    heappush(h, (count1 * -1, c1))
                prev2 = prev1 
                prev1 = c2


            else:
                h = []


        return s