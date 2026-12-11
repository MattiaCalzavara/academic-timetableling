from Professor import Professor
from Course import Course
import Global_var as gv
class Section:


    def __init__(self,id:int, prof : Professor,course : Course,  is_lab:bool , capacity:int):
        self.__id = id
        self.__prof = prof
        self.__course = course
        self.__is_lab = is_lab
        self.__capacity = capacity

        self.__availability = []


    def id(self):
        return self.__id

    def prof(self):
        return self.__prof.name()

    def get_Oprof(self):
        return self.__prof

    def pi(self):
        return self.__course

    def periods(self):
        return self.__course.periods()
#non usato
    def lab(self):
        return self.__is_lab

    def cap(self):
        return self.__capacity

    def type(self):
       return self.__course.get_room_type()

    def room_constraint(self):
        return self.__course.get_room_constraint()

    def set_availability(self, day: int, time: int):

        if 0 <= day < gv.Lav_d and 0 <= time < gv.Lav_h :
            self.__availability.append((day, time))
        else:
            raise ValueError("Giorno, orario o valore non validi"   )

    def mandate(self):
        return self.__availability

    def __str__(self):
        return str(self.__id)

    def __eq__(self, other):
        if isinstance(other, Section):
            return self.__id == other.__id
        return False

    def __hash__(self):
        return hash(self.__id)

    # TODO: coprof, prof a contratto, corsi paralleli
