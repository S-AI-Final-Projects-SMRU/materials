__all__ = ["Car", "Truck"]


class Car:
    """Car() takes no arguments.

    The start(), drive(), and stop() methods each print one
    fixed line, return None, and do not modify the instance.
    """

    def start(self):
        print("The car is starting")

    def drive(self):
        print("The car is driving")

    def stop(self):
        print("The car is stopping")


class Truck:
    def start(self):
        print("The truck is starting")

    def drive(self):
        print("The truck is driving")

    def stop(self):
        print("The truck is stopping")
