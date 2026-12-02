class Solution:
    def longestConsecutive(self, nums: list[int]) -> int:
        seen = dict()
        visited = set()
        mx = 0
        for num in nums:
            if num in visited:
                continue
            visited.add(num)
            if num + 1 in seen and num - 1 in seen:
                # this is the double merge case. 
                interval1 = seen[num -1]
                interval2 = seen[num+1]

                seen.pop(interval1[0])
                if interval1[1] in seen:
                    seen.pop(interval1[1])  
                seen.pop(interval2[0])
                if interval2[1] in seen:
                    seen.pop(interval2[1])

                new_interval = (min(interval1[0], interval2[0]), max(interval1[1], interval2[1]))
                mx = max(mx, new_interval[1] - new_interval[0] + 1)

                seen[new_interval[0]] = new_interval
                seen[new_interval[1]] = new_interval
            
            elif num + 1 in seen:
                # we are potentially expanding the lower bound
                interval = seen[num + 1]
                if interval[0] > num:
                    # here we get to expand our interval down
                    seen.pop(num + 1)

                    # insert the new bound, and update the old bound
                    seen[num] = (num, interval[1])

                    # update the upper bound entry to include the new number
                    seen[interval[1]] = (num, interval[1])
                    mx = max(mx, interval[1] - num + 1)

            elif num - 1 in seen:
                # we are potentially expanding the upper bound
                interval = seen[num -1]
                if interval[1] < num:
                    # here we get to expand our interval down
                    seen.pop(num - 1)

                    # insert the new bound, and update the old bound
                    seen[num] = (interval[0], num)

                    # update the lower bound entry to include the new number
                    seen[interval[0]] = (interval[0], num)
                    mx = max(mx, num - interval[0] + 1)

            else:
                # we are starting a totally new sequence
                seen[num] = (num, num)
                mx = max(mx, 1)


        return mx