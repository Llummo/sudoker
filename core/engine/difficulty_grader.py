import os
import math

from core.models.types.difficulty import Difficulty
print("ESTE ES EL ARCHIVO NUEVO")

class DifficultyGrader:
    """TEMPORARY grader: grading by trials is not implemented yet.

    Decide qué tan difícil fue un puzzle, a partir de cuántas pruebas
    (trials) necesitó el Solver para resolverlo.
    """

    _LIMITE_FACIL = 2.0      # log10(100)     -> hasta 100 trials es FÁCIL
    _LIMITE_MEDIA = 3.5      # log10(3162)    -> hasta ~3160 trials es MEDIA
    
    _ORDEN_NIVELES = [Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD]


    #Trials del solver para calificarlo en una dificultad.
    def evaluate(self, trials: int) -> Difficulty:
        nivel_log = self._a_escala_logaritmica(trials)

        if nivel_log <= self._LIMITE_FACIL:
            return Difficulty.EASY
        if nivel_log <= self._LIMITE_MEDIA:
            return Difficulty.MEDIUM
        return Difficulty.HARD

    #Distancia de la dificultad bucada de la dificultad real del puzzle
    def distance(self, trials: int, target: Difficulty) -> int:
        
        obtenido = self.evaluate(trials)

        posicion_obtenida = self._ORDEN_NIVELES.index(obtenido)
        posicion_buscada = self._ORDEN_NIVELES.index(target)

        return abs(posicion_obtenida - posicion_buscada)

    
    def _a_escala_logaritmica(self, trials: int) -> float:
        return math.log10(max(trials, 1))
