#queue operations
#circular queue
def createQueue(size):
    front= -1
    rear= -1
    size= size
    queue= [None]*size #implemented as a fixed size array
    return queue,front,rear, size

def isEmpty(front):
    if front == -1:
        return True
    else:
         return False

def isFull(front, rear, size):
    if (rear+1)% size ==front:
        return True
    else:
        return False

def enqueue(front, rear, queue, item, size):
    if isFull(front, rear, size):
        #notify that queue is full
        print("Queue full. Cannot add item.")
    else:
        rear= (rear+1)%size
        queue[rear]= item
        if front== -1: #first item to be queued in the circular queue
            front=0
    return  front, rear, queue

def dequeue(front, rear, queue, size):
    if isEmpty(front):
        #notify that queue is empty
        print("Queue empty, cannot delete values.")
        item= None
    else:
        item= queue[front]
        #check if the queue is empty
        if front== rear:
            front= -1
            rear= -1
        else:
            front= (front+1)%size
    return  item, front, rear