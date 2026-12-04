class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        s1_counts = [0]*26
        if len(s2) < len(s1):
            return False

        for c in s1:
            s1_counts[ord(c) - ord("a")] += 1

        s2_counts = [0]*26
        # print(s1_counts)
        i = 0
        while i < len(s1):
            s2_counts[ord(s2[i]) - ord("a")] += 1
            i += 1

        # sliding window is set up and populated
        if s1_counts == s2_counts:
            return True

        l, r= 0, len(s1) - 1
        while r < len(s2) - 1:
            r += 1
            s2_counts[ord(s2[r]) - ord("a")] += 1
            s2_counts[ord(s2[l]) - ord("a")] -= 1
            l += 1
            # print(s2_counts)
            if s1_counts == s2_counts:
                return True

        return False