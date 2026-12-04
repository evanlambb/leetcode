class Solution:
    def combinationSum(self, candidates: list[int], target: int) -> list[list[int]]:
        ans = []
        
        def dfs(i: int, s: int, comb: list[int]):
            if s > target or i >= len(candidates):
                return
            elif s == target:
                ans.append(comb.copy())
            else:
                for j in range(i, len(candidates)):

                    comb.append(candidates[j])
                    dfs(j, s + candidates[j], comb)
                    comb.pop()
                    
                dfs(j+1, s, comb)
                    # dont need to do comb.pop because we chose not to add anything here. 
        dfs(0,0,[])
        return ans