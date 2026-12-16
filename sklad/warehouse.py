# Sklad - řídí celou simulaci
import random

from sklad.event_log import EventLog
from sklad.parcel import Parcel, PARCEL_TYPES, REGIONS


class Warehouse:
    def __init__(self, arrival_interval=15, seed=None):
        self.arrival_interval = arrival_interval   # průměrně za kolik sekund přijde zásilka
        self.type_weights = [40, 30, 20, 10]       # poměr zásilek S, M, L, XL
        self.damaged_rate = 0.02                   # 2 % zásilek přijde s poškozeným obalem
        self.unreadable_rate = 0.03                # 3 % zásilek má nečitelný štítek
        self.rng = random.Random(seed)             # stejný seed = stejný výsledek
        self.log = EventLog()

        self.stages = []         # etapy skladu, každá etapa je seznam stanic
        self.stage_names = []
        self.parcels = []        # všechny zásilky, které přišly
        self.dispatched = []     # expedované zásilky
        self.rejected = []       # vyřazené zásilky

        self.time = 0
        self.next_id = 1         # číslo další zásilky
        self.next_arrival = 0    # kdy přijde další zásilka

    # přidá etapu (pořadí přidávání = pořadí ve skladu)
    def add_stage(self, name, stations):
        for station in stations:
            station.log = self.log    # všechny stanice píšou do stejného logu
            station.rng = self.rng
        self.stages.append(stations)
        self.stage_names.append(name)

    def get_all_stations(self):
        all_stations = []
        for stage in self.stages:
            for station in stage:
                all_stations.append(station)
        return all_stations

    # kolik zásilek je pořád ve skladu
    def get_in_progress(self):
        return len(self.parcels) - len(self.dispatched) - len(self.rejected)

    # spustí simulaci na zadaný počet sekund
    def run(self, duration, dt=1):
        steps = int(duration / dt)
        for i in range(steps):
            self.step(dt)

    # jeden časový krok simulace
    def step(self, dt):
        self.time += dt

        # 1) přijdou nové zásilky
        while self.next_arrival <= self.time:
            parcel = self.create_parcel()
            self.log.add(self.time, "Sklad", parcel, "příchod zásilky " + str(parcel))
            self.send_to_stage(parcel, 0)
            # další zásilka přijde za náhodnou dobu
            self.next_arrival += self.rng.expovariate(1 / self.arrival_interval)

        # 2) všechny stanice udělají jeden krok
        # jde se od poslední etapy, aby zásilka nepřeskočila dvě etapy v jednom kroku
        for i in range(len(self.stages) - 1, -1, -1):
            for station in self.stages[i]:
                parcel = station.tick(dt)
                if parcel is not None:
                    self.move_on(parcel, i)

    # vytvoří náhodnou zásilku
    def create_parcel(self):
        parcel_type = self.rng.choices(PARCEL_TYPES, weights=self.type_weights)[0]
        region = self.rng.choice(REGIONS)
        damaged = self.rng.random() < self.damaged_rate
        label_readable = self.rng.random() >= self.unreadable_rate

        parcel = Parcel(self.next_id, parcel_type, region, self.next_arrival, damaged, label_readable)
        self.next_id += 1
        self.parcels.append(parcel)
        return parcel

    # pošle zásilku na stanici v dané etapě, která ji bere a má nejkratší frontu
    def send_to_stage(self, parcel, index):
        best = None
        for station in self.stages[index]:
            if station.accepts(parcel):
                if best is None or station.get_load() < best.get_load():
                    best = station

        if best is None:
            parcel.reject_reason = "žádná stanice nebere velikost " + parcel.parcel_type
            self.rejected.append(parcel)
        else:
            best.add_to_queue(parcel)

    # co se zásilkou po dokončení etapy
    def move_on(self, parcel, index):
        if parcel.is_rejected():
            self.rejected.append(parcel)
        elif index + 1 < len(self.stages):
            self.send_to_stage(parcel, index + 1)
        else:
            self.dispatched.append(parcel)   # prošla poslední etapou -> odjela