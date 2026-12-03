class Solution:
    def eventualSafeNodes(self, graph: list[list[int]]) -> list[int]:
        edges = defaultdict(set)
        ans = set()
        seen = set()

        for i in range(len(graph)):
            l = graph[i]
            if l == []:
                ans.add(i)
                seen.add(i)
            for j in range(len(l)):
                edges[i].add(l[j])

        def dfs(i):
            if i in ans:
                return True
            elif i in seen:
                return False
            else:
                seen.add(i)
                safe = True
                for child in edges[i]:
                    if not dfs(child):
                        safe = False
                if safe:
                    ans.add(i)
                return safe

        for i in range(len(graph)):
            dfs(i)

        return sorted(list(ans))