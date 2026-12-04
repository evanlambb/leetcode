class Solution:
    def threeSum(self, nums: list[int]) -> list[list[int]]:
        nums = sorted(nums)
        
        ans = []

        for i in range(len(nums)):
            if i > 0 and nums[i] == nums[i-1]:
                continue
            # print(i)
            target = -1 * nums[i]

            j = i + 1
            k = len(nums) - 1

            while j < k:
                # print(f"j : {j}, k: {k}")
                sum2 = nums[j] + nums[k]
                if sum2 == target:
                    # here we have a match! [i, j, k]
                    ans.append([nums[i], nums[j], nums[k]])
                    j += 1
                    while j < k and nums[j-1] == nums[j]:
                        j += 1
                elif sum2 > target:
                    k -= 1
                elif sum2 < target:
                    j += 1
        return ans