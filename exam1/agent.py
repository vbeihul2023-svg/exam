import os
from abc import ABC, abstractmethod
from dotenv import load_dotenv
from google.adk import Agent

load_dotenv()


class Exercise(ABC):
    def __init__(self, name: str, duration_min: int):
        self.name = name
        self.duration_min = duration_min

    @abstractmethod
    def calories_burned(self) -> float:
        pass


class CardioExercise(Exercise):
    def __init__(self, name: str, duration_min: int, intensity: float = 1.4):
        super().__init__(name, duration_min)
        self._intensity = intensity

    def calories_burned(self) -> float:
        return self.duration_min * 8 * self._intensity


class StrengthExercise(Exercise):
    def __init__(self, name: str, duration_min: int, weight_kg: float):
        super().__init__(name, duration_min)
        self._weight_kg = weight_kg

    def calories_burned(self) -> float:
        return self.duration_min * 5 + self._weight_kg * 0.5


class Workout:
    def __init__(self):
        self.__exercises: list[Exercise] = []

    def add(self, exercise: Exercise):
        self.__exercises.append(exercise)

    def total_calories(self) -> float:
        return sum(ex.calories_burned() for ex in self.__exercises)

    def summary(self) -> dict:
        return {
            "exercises": [
                {
                    "name": ex.name,
                    "type": type(ex).__name__,
                    "duration_min": ex.duration_min,
                    "calories": round(ex.calories_burned(), 1),
                }
                for ex in self.__exercises
            ],
            "total_calories": round(self.total_calories(), 1),
        }


def calculate_workout(exercises: list) -> dict:
    """
    Розраховує витрачені калорії для набору вправ.

    Кожен елемент списку — словник з полями:
      - type         : "cardio" або "strength"
      - name         : назва вправи
      - duration_min : тривалість у хвилинах
      - intensity    : (тільки для cardio) коефіцієнт 1.0–2.0
      - weight_kg    : (тільки для strength) вага у кг
    """
    workout = Workout()

    for item in exercises:
        ex_type  = str(item.get("type", "")).lower()
        name     = str(item.get("name", "Вправа"))
        duration = int(item.get("duration_min", 30))

        if ex_type == "cardio":
            workout.add(CardioExercise(name, duration, float(item.get("intensity", 1.4))))
        elif ex_type == "strength":
            workout.add(StrengthExercise(name, duration, float(item.get("weight_kg", 60))))
        else:
            raise ValueError(f"Невідомий тип вправи: {ex_type!r}")

    return workout.summary()


root_agent = Agent(
    name="FitnessTrainerAgent",
    model="gemini-3.1-flash-lite",
    instruction=(
        "Ти — персональний фітнес-тренер. Твоє завдання: розраховувати калорії для тренувань. "
        "Використовуй інструмент calculate_workout для розрахунку спалених калорій. "
        "Для кардіо intensity: 1.0=легко, 1.4=помірно, 1.8=інтенсивно, 2.0=максимально. "
        "Для силових вправ weight_kg — вага снаряду (за замовчуванням 60). "
        "На основі результату давай короткі рекомендації щодо тренування. "
        "Відповідай завжди українською мовою."
    ),
    tools=[calculate_workout]
)
