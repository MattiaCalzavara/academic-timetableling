
class Room:

    def __init__(self, number: str, capacity: int , room_type: str = ""):
        self.__number = number
        self.__capacity = capacity
        self.__room_type = room_type

    def number(self):
        return self.__number

    def cap(self):
        return self.__capacity

    def type(self):
        return self.__room_type

    def __str__(self):
        return str(self.__number)

    def __eq__(self, other):
        if isinstance(other, Room):
            return self.__number == other.number() and self.__capacity == other.cap() and self.__room_type == other.type()
        return False

    def __hash__(self):
        return hash((self.__number, self.__capacity, self.__room_type))