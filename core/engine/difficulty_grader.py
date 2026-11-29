import math

from core.models.types.difficulty import Difficulty

class DifficultyGrader:
    """Decides how hard a puzzle was, based on how many attempts
    (trials) the Solver needed to solve it.
    """

    _LIMITE_FACIL = 2.0      # log10(100)     -> up to 100 trials is EASY
    _LIMITE_MEDIA = 3.5      # log10(3162)    -> up to ~3160 trials is MEDIUM
    
    _ORDEN_NIVELES = [Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD]


    # Grades the solver trials into a difficulty
    def evaluate(self, trials: int) -> Difficulty:
        nivel_log = self._a_escala_logaritmica(trials)

        if nivel_log <= self._LIMITE_FACIL:
            return Difficulty.EASY
        if nivel_log <= self._LIMITE_MEDIA:
            return Difficulty.MEDIUM
        return Difficulty.HARD

    # How far the target difficulty is from the puzzle's real difficulty
    def distance(self, trials: int, target: Difficulty) -> int:
        
        obtenido = self.evaluate(trials)

        posicion_obtenida = self._ORDEN_NIVELES.index(obtenido)
        posicion_buscada = self._ORDEN_NIVELES.index(target)

        return abs(posicion_obtenida - posicion_buscada)

    
    def _a_escala_logaritmica(self, trials: int) -> float:
        return math.log10(max(trials, 1))
