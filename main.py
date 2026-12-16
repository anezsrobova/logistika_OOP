# Simulace logistického skladu - spuštění: python main.py
from sklad.warehouse import Warehouse
from sklad.stations import Receiving, Scanner, Sorter, Transport, Dispatch
from sklad.statistics import Statistics

# nastavení simulace
SIM_HOURS = 8            # jak dlouho simulace běží (hodiny)
SEED = 1                 # stejný seed = pokaždé stejný výsledek
LOG_FILE = "simulace_log.csv"

# která brána je pro který region
GATES = {"Praha": 1, "Brno": 2, "Ostrava": 3, "Plzeň": 4}


# postaví sklad: 5 etap, v každé jedna nebo víc stanic
def build_warehouse(seed):
    warehouse = Warehouse(arrival_interval=15, seed=seed)

    warehouse.add_stage("Příjem", [
        Receiving("Příjem-1", 25, ["S", "M", "L", "XL"], failure_rate=0.0003, repair_time=180),
        Receiving("Příjem-2", 25, ["S", "M", "L", "XL"], failure_rate=0.0003, repair_time=180),
    ])
    warehouse.add_stage("Identifikace", [
        Scanner("Skener", 8, ["S", "M", "L", "XL"], failure_rate=0.0005, repair_time=120),
    ])
    warehouse.add_stage("Třídění", [
        # automatická třídička nezvládne XL, ty se třídí ručně
        Sorter("Třídička", 10, ["S", "M", "L"], GATES, failure_rate=0.0005, repair_time=240),
        Sorter("Ruční třídění", 30, ["XL"], GATES),
    ])
    warehouse.add_stage("Přesun", [
        Transport("Dopravník", 12, ["S", "M", "L"], damage_rate=0.005, failure_rate=0.0002, repair_time=300),
        Transport("VZV", 45, ["XL"]),   # vysokozdvižný vozík
    ])
    warehouse.add_stage("Expedice", [
        Dispatch("Expedice-1", 20, ["S", "M", "L", "XL"]),
        Dispatch("Expedice-2", 20, ["S", "M", "L", "XL"]),
    ])
    return warehouse


def main():
    warehouse = build_warehouse(SEED)
    warehouse.run(SIM_HOURS * 3600)

    # ukázka logu, celý log je v csv souboru
    print("LOG - prvních 25 záznamů:")
    warehouse.log.print_first(25)
    print("... celkem", len(warehouse.log), "záznamů")
    print()
    warehouse.log.save_csv(LOG_FILE)

    stats = Statistics(warehouse)
    stats.print_report()
    print("Celý log je uložený v souboru", LOG_FILE)


# spustí se jen při "python main.py" (ne při importu v testech)
if __name__ == "__main__":
    main()