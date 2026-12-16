# Testy simulace skladu - spuštění: py -m unittest
import unittest

from sklad.parcel import Parcel
from sklad.stations import Station, Receiving, Scanner, Sorter, Transport, Dispatch
from sklad.warehouse import Warehouse
from main import build_warehouse


# pomocná funkce - tiká stanicí, dokud nevrátí hotovou zásilku
def run_until_done(station):
    for i in range(1000):
        parcel = station.tick(1)
        if parcel is not None:
            return parcel
    return None


class TestParcel(unittest.TestCase):

    def test_wrong_type(self):
        # neexistující velikost musí vyhodit chybu
        with self.assertRaises(ValueError):
            Parcel(1, "XXL", "Praha", 0)

    def test_lead_time(self):
        parcel = Parcel(1, "S", "Praha", 10)
        self.assertIsNone(parcel.get_lead_time())
        parcel.finished_at = 70
        self.assertEqual(parcel.get_lead_time(), 60)


class TestStation(unittest.TestCase):

    def test_station_is_abstract(self):
        # abstraktní třídu nejde vytvořit
        with self.assertRaises(TypeError):
            Station("X", 10, ["S"])

    def test_accepts_only_some_types(self):
        vzv = Transport("VZV", 10, ["XL"])
        self.assertTrue(vzv.accepts(Parcel(1, "XL", "Praha", 0)))
        self.assertFalse(vzv.accepts(Parcel(2, "S", "Praha", 0)))

    def test_cycle_time(self):
        # zásilka je hotová přesně po 5 krocích
        station = Receiving("Příjem", 5, ["S"])
        station.add_to_queue(Parcel(1, "S", "Praha", 0))
        for i in range(4):
            self.assertIsNone(station.tick(1))
            self.assertEqual(station.state, Station.WORKING)
        self.assertIsNotNone(station.tick(1))
        self.assertEqual(station.state, Station.IDLE)
        self.assertEqual(station.processed, 1)

    def test_queue_fifo(self):
        # první zásilka ve frontě se zpracuje jako první
        station = Receiving("Příjem", 1, ["S"])
        first = Parcel(1, "S", "Praha", 0)
        second = Parcel(2, "S", "Praha", 0)
        station.add_to_queue(first)
        station.add_to_queue(second)
        self.assertIs(station.tick(1), first)
        self.assertIs(station.tick(1), second)

    def test_idle_time(self):
        station = Receiving("Příjem", 5, ["S"])
        station.tick(1)
        station.tick(1)
        self.assertEqual(station.idle_time, 2)

    def test_breakdown_and_repair(self):
        # failure_rate = 1 -> porucha hned v prvním kroku
        station = Receiving("Příjem", 5, ["S"], failure_rate=1, repair_time=3)
        station.add_to_queue(Parcel(1, "S", "Praha", 0))
        station.tick(1)
        self.assertEqual(station.state, Station.BROKEN)
        for i in range(3):
            station.tick(1)
        self.assertEqual(station.state, Station.WORKING)   # po opravě pokračuje
        self.assertEqual(station.broken_time, 3)


class TestSpecialStations(unittest.TestCase):

    def test_receiving_rejects_damaged(self):
        station = Receiving("Příjem", 1, ["S"])
        station.add_to_queue(Parcel(1, "S", "Praha", 0, damaged=True))
        self.assertTrue(run_until_done(station).is_rejected())

    def test_scanner_rejects_unreadable(self):
        station = Scanner("Skener", 1, ["S"])
        station.add_to_queue(Parcel(1, "S", "Praha", 0, label_readable=False))
        self.assertEqual(run_until_done(station).reject_reason, "nečitelný štítek")

    def test_sorter_sets_gate(self):
        station = Sorter("Třídička", 1, ["S"], {"Praha": 7})
        station.add_to_queue(Parcel(1, "S", "Praha", 0))
        self.assertEqual(run_until_done(station).gate, 7)

    def test_dispatch_sets_finish_time(self):
        station = Dispatch("Expedice", 3, ["S"])
        parcel = Parcel(1, "S", "Praha", 0)
        station.add_to_queue(parcel)
        run_until_done(station)
        self.assertEqual(parcel.finished_at, 3)


class TestWarehouse(unittest.TestCase):

    def test_no_parcel_is_lost(self):
        # každá zásilka je buď expedovaná, vyřazená, nebo pořád ve skladu
        w = build_warehouse(seed=3)
        w.run(3600)
        self.assertGreater(len(w.dispatched), 0)
        self.assertEqual(len(w.parcels), len(w.dispatched) + len(w.rejected) + w.get_in_progress())

    def test_same_seed_same_result(self):
        a = build_warehouse(seed=5)
        b = build_warehouse(seed=5)
        a.run(1800)
        b.run(1800)
        self.assertEqual(len(a.dispatched), len(b.dispatched))

    def test_parcel_goes_through_all_stages(self):
        w = build_warehouse(seed=1)
        w.run(1800)
        parcel = w.dispatched[0]
        self.assertEqual(len(parcel.history), len(w.stages))

    def test_xl_goes_to_forklift(self):
        # XL zásilky musí jet vozíkem, ne dopravníkem
        w = build_warehouse(seed=2)
        w.run(3600)
        for parcel in w.dispatched:
            if parcel.parcel_type == "XL":
                self.assertIn("VZV", parcel.history)
                self.assertNotIn("Dopravník", parcel.history)


if __name__ == "__main__":
    unittest.main()