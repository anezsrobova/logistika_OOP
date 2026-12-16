# Stanice ve skladu
import random
from abc import ABC, abstractmethod


class Station(ABC):
    # stavy stanice
    IDLE = "čeká"
    WORKING = "pracuje"
    BROKEN = "porucha"

    def __init__(self, name, cycle_time, accepted_types, failure_rate=0.0, repair_time=60):
        self.name = name
        self.cycle_time = cycle_time          # jak dlouho trvá zpracovat jednu zásilku (s)
        self.accepted_types = accepted_types  # jaké velikosti zásilek stanice bere
        self.failure_rate = failure_rate      # šance na poruchu za 1 s práce
        self.repair_time = repair_time        # jak dlouho trvá oprava (s)

        self.queue = []            # fronta zásilek
        self.state = Station.IDLE
        self.current = None        # zásilka, kterou stanice zrovna dělá
        self.remaining = 0         # kolik času zbývá do dokončení
        self.repair_left = 0       # kolik času zbývá do konce opravy
        self.time = 0
        self.log = None            # nastaví sklad
        self.rng = random.Random()

        # statistiky
        self.processed = 0
        self.rejected = 0
        self.failures = 0
        self.busy_time = 0
        self.idle_time = 0
        self.broken_time = 0

    @abstractmethod
    def process(self, parcel):
        # každá stanice si to napíše po svém
        # vrací True = zásilka jde dál, False = zásilka je vyřazená
        pass

    def accepts(self, parcel):
        return parcel.parcel_type in self.accepted_types

    def add_to_queue(self, parcel):
        self.queue.append(parcel)

    def get_load(self):
        # kolik zásilek na stanici čeká + ta, co se zrovna dělá
        if self.current is None:
            return len(self.queue)
        return len(self.queue) + 1

    def tick(self, dt):
        # jeden krok simulace - vrací hotovou zásilku, jinak None
        self.time += dt

        # porucha -> opravuje se
        if self.state == Station.BROKEN:
            self.broken_time += dt
            self.repair_left -= dt
            if self.repair_left <= 0:
                self.write_log("oprava hotová", self.current)
                if self.current is None:
                    self.state = Station.IDLE
                else:
                    self.state = Station.WORKING
            return None

        # stanice čeká -> vezme si další zásilku z fronty
        if self.state == Station.IDLE:
            if len(self.queue) == 0:
                self.idle_time += dt
                return None
            self.current = self.queue.pop(0)   # první ve frontě (FIFO)
            self.remaining = self.cycle_time
            self.state = Station.WORKING
            self.write_log("začátek", self.current)

        # stanice pracuje
        self.busy_time += dt

        # může se porouchat
        if self.rng.random() < self.failure_rate * dt:
            self.state = Station.BROKEN
            self.repair_left = self.repair_time
            self.failures += 1
            self.write_log("PORUCHA", self.current)
            return None

        self.remaining -= dt
        if self.remaining > 0:
            return None

        # zásilka je hotová
        parcel = self.current
        self.current = None
        self.state = Station.IDLE
        parcel.history.append(self.name)

        if self.process(parcel):
            self.processed += 1
            self.write_log("hotovo", parcel)
        else:
            self.rejected += 1
            self.write_log("vyřazena - " + parcel.reject_reason, parcel)
        return parcel

    def write_log(self, text, parcel):
        if self.log is not None:
            self.log.add(self.time, self.name, parcel, text)


class Receiving(Station):
    # příjem - kontrola obalu
    def process(self, parcel):
        if parcel.damaged:
            parcel.reject_reason = "poškozený obal"
            return False
        return True


class Scanner(Station):
    # identifikace - načte štítek
    def process(self, parcel):
        if not parcel.label_readable:
            parcel.reject_reason = "nečitelný štítek"
            return False
        return True


class Sorter(Station):
    # třídění - podle regionu přiřadí bránu
    def __init__(self, name, cycle_time, accepted_types, gates, failure_rate=0.0, repair_time=60):
        super().__init__(name, cycle_time, accepted_types, failure_rate, repair_time)
        self.gates = gates   # slovník region -> číslo brány

    def process(self, parcel):
        if parcel.region not in self.gates:
            parcel.reject_reason = "neznámý region"
            return False
        parcel.gate = self.gates[parcel.region]
        return True


class Transport(Station):
    # přesun k bráně (dopravník nebo vozík), zásilka se může poškodit
    def __init__(self, name, cycle_time, accepted_types, damage_rate=0.0, failure_rate=0.0, repair_time=60):
        super().__init__(name, cycle_time, accepted_types, failure_rate, repair_time)
        self.damage_rate = damage_rate

    def process(self, parcel):
        if self.rng.random() < self.damage_rate:
            parcel.reject_reason = "poškozena při přesunu"
            return False
        return True


class Dispatch(Station):
    # expedice - naložení do auta
    def process(self, parcel):
        parcel.finished_at = self.time
        return True