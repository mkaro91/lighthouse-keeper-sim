import random

from enum import Enum
from config import *

# ------------------------------- Enum - Event ------------------------------- #
class Event(Enum):
    # Passive Events
    FOG_BANK        = "fog bank"
    CALM_SEAS       = "calm seas"
    SUPPLY_CACHE    = "supply cache"
    LAMP_TROUBLE    = "lamp trouble"
    STRANDED_SAILOR = "stranded sailor"
    QUIET_NIGHT     = "quiet night"

    # Choice Events
    STRANDED_FISHING_BOAT   = "stranded fishing boat"
    FAILING_BELL            = "failing bell"
    DAMAGED_SUPPLY_CRATE    = "damaged supply crate"
    DISTRESS_SIGNAL         = "distress signal"

# ----------------------------- Enum - EventType ----------------------------- #
# Passive Events occur with no interaction from player
# Choice Events involve interaction that determines effects
class EventType(Enum):
    PASSIVE = "passive"
    CHOICE  = "choice"

# --------------------------------- Constants -------------------------------- #
EVENT_TYPES = {
    EventType.PASSIVE: [Event.FOG_BANK, 
                        Event.CALM_SEAS, 
                        Event.SUPPLY_CACHE, 
                        Event.LAMP_TROUBLE, 
                        Event.STRANDED_SAILOR, 
                        Event.QUIET_NIGHT],
    
    EventType.CHOICE: [Event.STRANDED_FISHING_BOAT, 
                       Event.FAILING_BELL, 
                       Event.DAMAGED_SUPPLY_CRATE, 
                       Event.DISTRESS_SIGNAL]
}

class EventManager:
    """ Stores current event and event related operations """
    def __init__(self):
        self.event: Event | None = None

    # -------------------------------- Properties -------------------------------- #
    @property
    def current_event_is_passive(self) -> bool: 
        return self.event in EVENT_TYPES[EventType.PASSIVE]

    @property
    def current_event_is_choice(self) -> bool: 
        return self.event in EVENT_TYPES[EventType.CHOICE]

    # ------------------------------ Private Methods ----------------------------- #
    def _get_random_event(self, event_type: EventType) -> Event:
        return random.choice(EVENT_TYPES[event_type])

    def _display_choice_options(self, options: list[str]):
        for i, option in enumerate(options, start=1):
            print(f"Option {i}: {option}")

    # ---------------------------------------------------------------------------- #
    # ------------------------------ Public Methods ------------------------------ #
    # ---------------------------------------------------------------------------- #

    # ------------------------------ Generate Event ------------------------------ #
    def generate_event(self, event_type: EventType):
        """ Set event to random event or None depending on roll """
        self.event = self._get_random_event(event_type) if random.random() < EVENT_CHANCE else None

    # ---------------------------- Handle Event Choice --------------------------- #
    def handle_event_choice(self):
        """ Displays event options and collects player choice """
        if not self.current_event_is_choice: return

        self.display_event_choices()

        while True:
            choice = input("\nChoose an Option: ").strip()
            if choice in ["1", "2"]: return choice
            print("Enter 1 for Option 1 or 2 for Option 2") 

    # ---------------------------------------------------------------------------- #
    # ----------------------------- Display Functions ---------------------------- #
    # ---------------------------------------------------------------------------- #

    # ------------------------------- Display Event ------------------------------ #
    def display_event(self, oil_supply: int, has_sturdy_lamp: bool):
        if self.event == None:
            print("Event: None")
            return

        print("Event:", self.event.value.title())
        match self.event:
            case Event.FOG_BANK:
                print("A thick fog rolls in reducing visibility.")
                print("Ship wreck risk increased.")

            case Event.CALM_SEAS:
                print("The seas go silent and smooth.")
                print("Ship wreck risk reduced.")

            case Event.SUPPLY_CACHE:

                print("A supply cache washes onto shore.")
                print("It contained some extra oil!")

            case Event.LAMP_TROUBLE:
                print("The lamp starts to flicker and go dim.")

                if has_sturdy_lamp:
                    print("Having a sturdy lamp has prevented any lamp trouble.")
                elif oil_supply > LAMP_TROUBLE_OIL_COST:
                    print("Some extra oil helps the lamp regain power.")
                else:
                    print("The light remains dim increasing ship wreck risk.")

            case Event.STRANDED_SAILOR:
                print("Cries for help can be heard from the water.")
                print("After a daring rescue the stranded sailor is pulled aboard.")

            case Event.QUIET_NIGHT:
                print("A relaxing night helps with rest.")

            case Event.STRANDED_FISHING_BOAT:
                print("A fishing boat is stranded near the rocks.")
                print("Its crew is asking for assistance.")

            case Event.FAILING_BELL:
                print("The fog bell mechanism has begun to fail.")
                print("The bell may need to be rung manually.")

            case Event.DAMAGED_SUPPLY_CRATE:
                print("A damaged supply crate has washed ashore.")
                print("There may still be useful supplies inside.")

            case Event.DISTRESS_SIGNAL:
                print("A distant ship sends out a distress signal.")
                print("They are asking the lighthouse for help.")

    # --------------------------- Display Event Choices -------------------------- #
    def display_event_choices(self):
        if not self.current_event_is_choice: return

        print("\n" + "-" * 20)
        print("OPTIONS".center(20))
        print("-" * 20)
        
        match self.event:
            case Event.STRANDED_FISHING_BOAT:
                self._display_choice_options(["Share 15 oil", "Keep your oil"])

            case Event.FAILING_BELL:
                self._display_choice_options(["Ring manually", "Leave it alone"])

            case Event.DAMAGED_SUPPLY_CRATE:
                self._display_choice_options(["Salvage it", "Leave it behind"])

            case Event.DISTRESS_SIGNAL:
                self._display_choice_options(["Answer the signal", "Ignore it"])

    # ------------------------ Display Choice Event Result ----------------------- #
    def display_choice_event_result(self, choice: str):
        if not self.current_event_is_choice: return

        print("\n--- Event Result ---")
        match self.event:
            case Event.STRANDED_FISHING_BOAT:
                match choice:
                    case "1": 
                        print("You give the fisherman some oil and send them on their way.")
                        print("+2 sailors saved")
                        print("-15 oil")
                    case "2":
                        print("You ignore the stranded boat and leave them to their fate.")

            case Event.FAILING_BELL:
                match choice:
                    case "1":
                        print("You ring the bell manually. It is very heavy.")
                        print("+10 fatigue")
                        print("0.5x ship wreck risk")
                    case "2":
                        print("You decide the bell isn't necessary and ships can figure it out.")
                        print("1.5x ship wreck risk")

            case Event.DAMAGED_SUPPLY_CRATE:
                match choice:
                    case "1":
                        print("You descend to the beach and search the damaged crate.")
                        print("+10 fatigue")
                        print("+ 15 oil")

                    case "2":
                        print("You decide the damaged crate isn't worth the trip to the beach.")

            case Event.DISTRESS_SIGNAL:
                match choice:
                    case "1": 
                        print("You receive the distress call and spring into action launching a daring rescue.")
                        print("-10 oil")
                        print("+10 fatigue")
                        print("+2 sailors saved")
                        print("0.5x ship wreck risk")
                    case "2":
                        print("You ignore the distress signal. They can figure it out.")
                        print("1.5x ship wreck risk")