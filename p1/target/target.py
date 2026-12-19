import os
from dataclasses import dataclass
i:int = -1

@dataclass
class Calculator:
    "hello"
    def add(self, a, b):
        i = 0
        return a + b

    def subtract(self, a, b):
        def inner_subtract(a, b):
            return a - b
        return (a - b)

    def multiply(self, a, b):
        i = 0
        return a * b

    def divide(self, a, b):
        if b == 0:
            raise ValueError("Cannot divide by zero.")
        return a / b

    "bye"


def hello():
    def sub_hello():
        print("Hello from sub_hello!")
    print("Hello, World!")

async def async_hello():
    def sub_async_hello():
        print("Hello from sub_async_hello!")
    print("Hello from async function!")

def cool(elem):
    i = 0
    if (elem > i):
        print("Positive")
    elif (elem < 0):
        print("Negative")
    else:
        print("Zero")

import asyncio

class OuterClass:
    class InnerClass:
        def inner_method(self):
            print("This is an inner method.")

    def outer_method(self):
        print("This is an outer method.")