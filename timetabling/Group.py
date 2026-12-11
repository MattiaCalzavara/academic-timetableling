from Course import Course

class Group:
    def __init__(self, id: str, size: int = 1):
        self.__id = id
        self.__size = size
        self.__names = set()

    def add_course(self, course: Course):
        self.__names.add(course)

    def set_size(self, size: int):
        self.__size = size

    def get_id(self):
        return self.__id

    def size(self):
        return self.__size

    def get_courses(self):
        return self.__names

    def __str__(self):
        return str(self.__id)

