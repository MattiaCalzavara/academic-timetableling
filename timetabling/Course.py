import Room
class Course :

    def __init__(self, name: str, tot_hours: int, spread_days: int):
        self.name = name
        self.tot_hours = tot_hours
        self.spread_days = spread_days
        self.room_constraint = None
        self.room_type = ""

    def get_name(self):
        return self.name

    def  periods(self):
        return int(self.tot_hours)

    def spread_in(self):
        return self.spread_days
#non usato non necessario
    def set_room_constraint(self, room_constraint:Room):
        self.room_constraint = room_constraint

# non usato non necessario
    def get_room_constraint(self):
        return self.room_constraint

    def set_room_type(self, room_type: str):
        self.room_type = room_type

    def get_room_type(self):
        return self.room_type

    def __hash__(self):
        return hash((self.name, self.tot_hours))

    def __eq__(self, other):
        if isinstance(other, Course):
            return self.name == other.name and self.tot_hours == other.tot_hours
        return False

    def __str__(self):
        return self.name