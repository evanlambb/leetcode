"""
# Definition for a QuadTree node.
class Node:
    def __init__(self, val, isLeaf, topLeft, topRight, bottomLeft, bottomRight):
        self.val = val
        self.isLeaf = isLeaf
        self.topLeft = topLeft
        self.topRight = topRight
        self.bottomLeft = bottomLeft
        self.bottomRight = bottomRight
"""

class Solution:
    def construct(self, grid: List[List[int]]) -> 'Node':
        
        def construct_rec(node, row: int, col: int, horiz: int, vert: int): # (row, col) is top left of the grid for this node
            check = grid[row][col]
            for r in range(row, row + vert):
                for c in range(col, col + horiz):
                    if grid[r][c] != check:
                        check = -1
            # It is a leaf node
            if check != -1:
                node.isLeaf = True
                node.val = True if check == 1 else False
                return node
            
            # otherwise, we need to recurse
            tr = Node(False, False, None, None, None, None)
            bl = Node(False, False, None, None, None, None)
            br = Node(False, False, None, None, None, None)
            tl = Node(False, False, None, None, None, None)

            node.topLeft = construct_rec(tl, row, col, horiz // 2, vert // 2)
            node.topRight = construct_rec(tr, row, col + horiz // 2, horiz // 2, vert // 2)
            node.bottomLeft = construct_rec(bl, row + vert // 2, col, horiz // 2, vert // 2)
            node.bottomRight = construct_rec(br, row + vert // 2, col + horiz // 2, horiz // 2, vert // 2)

            return node
        
        n = Node(False, False, None, None, None, None)
        return construct_rec(n, 0, 0, len(grid[0]), len(grid))



            
