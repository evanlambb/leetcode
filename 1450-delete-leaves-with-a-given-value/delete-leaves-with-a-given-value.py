# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
class Solution:
    def removeLeafNodes(self, root: TreeNode | None, target: int) -> TreeNode | None:
        
        def isLeaf(node):
            if not node:
                return False
            return True if node.left == None and node.right == None else False

        def dfs(node):
            if not node:
                return None
            node.left = dfs(node.left)
            node.right = dfs(node.right)

            if node.left and node.left.val == target and isLeaf(node.left):
                node.left = None
            if node.right and node.right.val == target and isLeaf(node.right):
                node.right = None

            return node


        r = dfs(root)
        if r and r.val == target and isLeaf(r):
            return None
        else: 
            return r