import Global_var as gv
class Professor:
    def __init__(self, name: str):
        self._name = name  # Nome del professore
        self.availability = self.create_availability_matrix()

    def create_availability_matrix(self):
        # Creiamo una matrice 5x7 (5 giorni, 7 orari) inizializzata a 1 (disponibità)
        return [[1 for _ in range(gv.Lav_h)] for _ in range(gv.Lav_d)]

    def set_availability(self, day: int, time: int, value: int):
        """
        Imposta la disponibilità di un professore per un giorno e un orario specifico."""

        if 0 <= day < gv.Lav_d and 0 <= time < gv.Lav_h:
            self.availability[day][time] = value
        else:
            raise ValueError("Giorno o orario non validi. Giorno deve essere tra 1 e 5, orario tra 1 e 7.")

    def avail(self, day: int, time: int) -> int:
        """
        Restituisce la disponibilità del professore per un giorno e un orario specifico.

        """

        if 0 <= day < gv.Lav_d and 0 <= time < gv.Lav_h:
            return self.availability[day ][time ]
        else:
            raise ValueError("Giorno o orario non validi. Giorno deve nei bound")

    def name(self):
        return self._name

    def __str__(self):
        return self._name

    def __eq__(self, other):
        if isinstance(other, Professor):
            return self._name == other._name and self.availability == other.availability
        return False

    def __hash__(self):
        return hash((self._name, tuple(map(tuple, self.availability))))