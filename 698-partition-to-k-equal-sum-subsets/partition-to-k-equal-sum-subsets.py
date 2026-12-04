class Solution:
    def canPartitionKSubsets(self, nums: list[int], k: int) -> bool:
        sets = [0] * k
        nums = sorted(nums, reverse=True)

        s = sum(nums)
        goal = s // k
        # Check if we can divide into subset
        if s % k != 0:
            return False
        # print(goal)
        def dfs(i):
            # print(f"sets: {sets}  i: {i}")
            if i >= len(nums):
                return True
            seen = set()
            for j in range(k):
                
                if sets[j] + nums[i] <= goal and sets[j] not in seen:
                    seen.add(sets[j])
                    sets[j] += nums[i]
    
                    if dfs(i+1):
                        return True
                    sets[j] -= nums[i]

            return False

        return dfs(0)