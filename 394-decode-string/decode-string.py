class Solution:
    def decodeString(self, s: str) -> str:
        stack = []
        ans = ''
        i = 0
        while i < len(s):
            if s[i] == '[':
                # Push the [ onto the stack?  
                stack.append('[')
                i += 1
            elif s[i] == ']':
                sub = ""
                while stack[-1] != '[':
                    sub = stack.pop() + sub
                stack.pop()  # remove '['
                repeat = stack.pop()
                stack.append(sub * repeat)
                i += 1

            elif s[i].isdigit():
                # collect all of the digits and push onto the stack
                num = int(s[i]) 
                i += 1
                while i < len(s) and s[i].isdigit():
                    num *= 10
                    num += int(s[i])
                    i += 1
                stack.append(num) # we append the num onto the stack
            else:
                # we are on a character. 
                sub = s[i]
                i += 1
                while i < len(s) and not s[i].isdigit() and s[i] not in ["[", "]"]:
                    sub += s[i]
                    i += 1
                stack.append(sub) # we append the num onto the stack


        #print(stack)
        return ''.join(stack)
            