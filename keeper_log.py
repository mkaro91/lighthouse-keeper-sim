import random

class KeeperLog:
    """ Stores lighthouse keeper's nightly journal """
    def __init__(self):
        self.entries: list[str] = []

    def add_entry(self, night: int, entry: str):
        """ Add a journal entry for a completed night """
        self.entries.append(f"NIGHT {night}\n{entry}")

    def generate_entry(self, weather, ships_saved: int, ships_wrecked: int, event=None) -> str:
        """ Generate an atmospheric entry based on the night's events """

        if ships_wrecked > 0:
            outcome = [
                "Another vessel vanished into the darkness. I can only hope someone made it home.",
                "The sea claimed its share tonight. The sound of the storm lingers in my ears.",
                "I watched the waves swallow a ship's lights. There was nothing I could do."
            ]
        elif ships_saved > 0:
            outcome = [
                "Every vessel passed safely tongight. For now, the light has done its duty.",
                "The ships made it through. A quiet satisfaction settles over the tower.",
                "The coastline remains merciful tonight. All lights disappeared safely beyond the horizon."
            ]
        else:
            outcome = [
                "No ships crossed my waters tonight. The silence was almost unsettling.",
                "The sea was empty tonight. I spent hours listening to the wind."
            ]

        weather_entries = {
            "clear": "The stars watched over a calm and open sea.",
            "cloudy": "Heavy clouds hung over the coastline, hiding the stars.",
            "stormy": "The storm battered the tower throughout the night."
        }

        
        event_entries = {
            "fog bank": "A thick fog rolled across the coastline, swallowing the distant lights.",
            "calm seas": "The waters were unusually still beneath the lighthouse.",
            "supply cache": "A supply cache washed ashore. A welcome bit of luck.",
            "lamp trouble": "The lamp flickered during my watch. I cannot afford another night like that.",
            "stranded sailor": "A sailor was pulled from the cold water tonight. One more soul made it home.",
            "quiet night": "The quiet brought a rare moment of rest.",
            "stranded fishing boat": "A fishing boat became stranded near the rocks. Its crew needed my help.",
            "failing bell": "The fog bell began to fail. Its silence made the coastline feel more dangerous.",
            "damaged supply crate": "A damaged supply crate washed ashore. I spent part of the night searching it.",
            "distress signal": "A distant distress signal called out through the darkness."
        }


        weather_description = weather_entries[weather.value]
        event_description = event_entries[event.value] if event is not None else ""

        return f"{weather_description} {event_description} {random.choice(outcome)}".strip()

    def save(self, filename="keeper_log.txt"):
        """ Save all journal entries to a text file """
        with open(filename, "w", encoding="utf-8") as file:
            file.write("\n\n".join(self.entries))

    def display_last_log(self):
        print(self.entries[-1])