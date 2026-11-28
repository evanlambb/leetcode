class Solution:
    def minDistance(self, word1: str, word2: str) -> int:

        matrix = [[float("inf")] * (len(word2) + 1) for _ in range(len(word1) + 1)]
        i = 0
        for r in range(len(matrix) -1, -1, -1):
            matrix[r][len(matrix[0]) - 1] = i
            i += 1

        i = 0
        for c in range(len(matrix[0]) -1, -1, -1):
            matrix[len(matrix) - 1][c] = i
            i += 1

        for r in range(len(word1) - 1, -1, -1):
            for c in range(len(word2) -1, -1, -1):
                if word1[r] == word2[c]:
                    matrix[r][c] = matrix[r+1][c+1]
                else:
                    matrix[r][c] = min(matrix[r+1][c+1], matrix[r+1][c], matrix[r][c+1]) + 1

        return matrix[0][0]