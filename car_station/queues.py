from abc import ABC, abstractmethod


class QueueFullException(Exception):
    pass


class QueueEmptyException(Exception):
    pass


class Queue(ABC):
    @abstractmethod
    def enqueue(self, item):
        ...

    @abstractmethod
    def dequeue(self):
        ...

    @abstractmethod
    def size(self):
        ...

    def isEmpty(self):
        return self.size() == 0

    def isFull(self):
        return False


class CircularQueue(Queue):
    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError("Capacity must be positive")

        self._capacity = capacity
        self._items = [None] * capacity
        self._head = 0
        self._tail = 0
        self._size = 0

    def enqueue(self, item):
        if self.isFull():
            raise QueueFullException("Circular queue is full")

        self._items[self._tail] = item
        self._tail = (self._tail + 1) % self._capacity
        self._size += 1

    def dequeue(self):
        if self.isEmpty():
            raise QueueEmptyException("Queue is empty")

        item = self._items[self._head]
        self._items[self._head] = None
        self._head = (self._head + 1) % self._capacity
        self._size -= 1

        return item

    def size(self):
        return self._size

    def isFull(self):
        return self._size == self._capacity


class Node:
    def __init__(self, value):
        self.value = value
        self.next = None


class LinkedQueue(Queue):
    def __init__(self):
        self._head = None
        self._tail = None
        self._size = 0

    def enqueue(self, item):
        node = Node(item)

        if self._tail is None:
            self._head = node
        else:
            self._tail.next = node

        self._tail = node
        self._size += 1

    def dequeue(self):
        if self._head is None:
            raise QueueEmptyException("Queue is empty")

        node = self._head
        self._head = node.next
        self._size -= 1

        if self._head is None:
            self._tail = None

        return node.value

    def size(self):
        return self._size


class TwoStackQueue(Queue):
    def __init__(self):
        self._incoming = []
        self._outgoing = []

    def enqueue(self, item):
        self._incoming.append(item)

    def dequeue(self):
        if self.isEmpty():
            raise QueueEmptyException("Queue is empty")

        if not self._outgoing:
            while self._incoming:
                self._outgoing.append(self._incoming.pop())

        return self._outgoing.pop()

    def size(self):
        return len(self._incoming) + len(self._outgoing)
