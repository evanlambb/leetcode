class Solution:
    def checkIfPrerequisite(self, numCourses: int, prerequisites: list[list[int]], queries: list[list[int]]) -> list[bool]:
        requires = defaultdict(set)

        for start, end in prerequisites:
            requires[end].add(start)

        seen = set()

        def dfs(i):
            if i in seen:
                return
            elif i not in seen:
                seen.add(i)
                add = set()
                for child in requires[i]:
                    dfs(child)
                    add |= requires[child]
                requires[i] |= add 


        for i in range(numCourses):
            dfs(i)
        
        ans = []
        for s, e in queries:
            ans.append (True if s in requires[e] else False)

        return ans
                