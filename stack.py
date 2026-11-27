#stack operations
def createStack(maxsize):
    stack= [None]*maxsize
    top = -1
    maxsize= maxsize
    return top, stack, maxsize

def isFull(top, maxsize):
    if top == maxsize-1:
        return True
    else:
        return False
    
def isEmpty(top):
    if top == -1:
        return True
    else:
        return False
    
def push(item, stack, top, maxsize):
    if isFull(top, maxsize):
        print("Stack is full. Item cannot be added")
    else:
        top= top+1
        stack[top] = item
    return top, stack

def pop(stack, top):
    if isEmpty(top):
        print("Stack empty. Cannot pop value.")
        item= None
    else:
        item= stack[top]
        top = top -1
    return item, stack, top

