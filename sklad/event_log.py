# Log - záznam toho, co se ve skladu dělo
import csv


# převede sekundy na čas ve tvaru hh:mm:ss
def format_time(seconds):
    seconds = int(seconds)
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


class LogEntry:
    # jeden řádek logu
    def __init__(self, time, station, parcel_id, text):
        self.time = time
        self.station = station
        self.parcel_id = parcel_id   # None, když se událost netýká zásilky
        self.text = text

    def __str__(self):
        if self.parcel_id is None:
            parcel_text = "-"
        else:
            parcel_text = "#" + str(self.parcel_id)
        return "[" + format_time(self.time) + "] " + self.station.ljust(15) + parcel_text.ljust(7) + self.text


class EventLog:
    def __init__(self):
        self.entries = []   # seznam všech záznamů

    # přidá nový záznam (parcel může být None)
    def add(self, time, station, parcel, text):
        if parcel is None:
            parcel_id = None
        else:
            parcel_id = parcel.parcel_id
        self.entries.append(LogEntry(time, station, parcel_id, text))

    # vypíše prvních pár záznamů do konzole
    def print_first(self, count):
        for entry in self.entries[:count]:
            print(entry)

    # uloží celý log do csv (dá se otevřít v Excelu)
    def save_csv(self, file_name):
        with open(file_name, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(["cas", "stanice", "zasilka", "udalost"])
            for e in self.entries:
                writer.writerow([format_time(e.time), e.station, e.parcel_id, e.text])

    # díky tomu funguje len(log)
    def __len__(self):
        return len(self.entries)