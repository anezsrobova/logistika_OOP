# Statistiky - vyhodnocení simulace
from sklad.event_log import format_time
from sklad.stations import Scanner


class Statistics:
    def __init__(self, warehouse):
        self.warehouse = warehouse   # sklad, ze kterého se čtou data

    # kolik zásilek sklad expeduje za hodinu
    def throughput_per_hour(self):
        hours = self.warehouse.time / 3600
        if hours == 0:
            return 0
        return len(self.warehouse.dispatched) / hours

    # průměrná doba zásilky ve skladu
    def average_lead_time(self):
        if len(self.warehouse.dispatched) == 0:
            return 0
        total = 0
        for parcel in self.warehouse.dispatched:
            total += parcel.get_lead_time()
        return total / len(self.warehouse.dispatched)

    # kolik zásilek bylo vyřazeno a proč
    def rejection_reasons(self):
        reasons = {}
        for parcel in self.warehouse.rejected:
            if parcel.reject_reason not in reasons:
                reasons[parcel.reject_reason] = 0
            reasons[parcel.reject_reason] += 1
        return reasons

    # kolik štítků skener úspěšně přečetl (úspěšnost kontroly)
    def scan_success_rate(self):
        ok = 0
        total = 0
        for station in self.warehouse.get_all_stations():
            if isinstance(station, Scanner):
                ok += station.processed
                total += station.processed + station.rejected
        if total == 0:
            return 0
        return ok / total * 100

    # vypíše všechny statistiky
    def print_report(self):
        w = self.warehouse
        print("=" * 70)
        print("STATISTIKY SKLADU (simulovaný čas " + format_time(w.time) + ")")
        print("=" * 70)
        print("Přijato zásilek:        ", len(w.parcels))
        print("Expedováno:             ", len(w.dispatched))
        print("Vyřazeno:               ", len(w.rejected))
        print("Stále ve skladu:        ", w.get_in_progress())
        print("Propustnost:            ", round(self.throughput_per_hour(), 1), "zásilek/h")
        print("Průměrná doba ve skladu:", format_time(self.average_lead_time()))
        print("Úspěšnost skeneru:      ", round(self.scan_success_rate(), 1), "%")

        print()
        print("Důvody vyřazení:")
        reasons = self.rejection_reasons()
        for reason in reasons:
            print("  -", reason + ":", reasons[reason])

        print()
        print("Stanice".ljust(16) + "hotovo".rjust(8) + "vyřaz.".rjust(8) + "poruchy".rjust(9)
              + "vytížení".rjust(10) + "prostoj".rjust(10))
        print("-" * 70)
        for s in w.get_all_stations():
            total_time = s.busy_time + s.idle_time + s.broken_time
            if total_time == 0:
                utilization = 0
            else:
                utilization = s.busy_time / total_time * 100
            print(s.name.ljust(16) + str(s.processed).rjust(8) + str(s.rejected).rjust(8)
                  + str(s.failures).rjust(9) + (str(round(utilization, 1)) + " %").rjust(10)
                  + format_time(s.idle_time).rjust(10))
        print("=" * 70)