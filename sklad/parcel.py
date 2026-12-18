PARCEL_TYPES = ["S", "M", "L", "XL"]  #druhy zásilek dle velikosti 
REGIONS = ["Praha", "Brno", "Ostrava", "Plzeň"] #města, kam zásilky mohou jet 
class Parcel:
    def __init__(self, parcel_id, parcel_type, region, created_at, damaged=False, label_readable=True):
        if parcel_type not in PARCEL_TYPES:
            raise ValueError("neznámý druh zásilky")

        self.parcel_id = parcel_id #přiřazené číslo zásilky 
        self.parcel_type = parcel_type #velikst zásilky s,m,l,xl     
        self.region = region #města, kam zásilky mohou jet              
        self.created_at = created_at #čas, kdy zásilka byla přijmuta na skladě       
        self.damaged = damaged #označení poškozeného obalu>vyřadí se na stanici příjem            
        self.label_readable = label_readable #označení pro nečitelný štítek>vyřadí se na stanici skener 

        self.gate = None #brána odkud zásilka odchází        
        self.finished_at = None #čas expedice    
        self.reject_reason = None #důvod vyřazení  
        self.history = [] #, kterými stanicemi prošla        

    def is_rejected(self): #vrátí true, pokud nějakýá stanice zásilku vyřadí
        return self.reject_reason is not None

    def get_lead_time(self): #čas strávený ve skladu 
        if self.finished_at is None:
            return None
        return self.finished_at - self.created_at

    def __str__(self):
        return "#" + str(self.parcel_id) + " (" + self.parcel_type + ", " + self.region + ")"