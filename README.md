# Simulace logistického skladu

Semestrální práce z předmětu Objektově orientované programování
Autor: Anežka Šrobová

## O projektu
Program simuluje provoz skladu. Zásilky rozděleny dle velikosti (S,M,L,XL) přicházejí
v náhodných časech a postupně projdou pěti etapami:

Příjem -> Identifikace -> Třídění -> Přesun -> Expedice

- každá stanice má frontu zásilek, čas cyklu a stav (čeká / pracuje / porucha)
- stanice berou jen určité velikosti - XL nezvládne automatická třídička ani dopravník,
  takže jde přes ruční třídění a vysokozdvižný vozík, který je označen jako VZV 
- stanice se můžou náhodně porouchat, po opravě pokračují
- zásilka může být vyřazena (poškozený obal, nečitelný štítek, poškození při přesunu)
- simulace běží v diskrétních časových krocích (1 s)

Výstupem je **log procesu** (kdy která stanice zpracovala jakou zásilku) a **statistiky**
(počet expedovaných a vyřazených zásilek, prostoje a vytížení stanic, úspěšnost skeneru).

## Struktura
logistika_OOP/
├── main.py            spuštění simulace a nastavení skladu
├── sklad/
│   ├── parcel.py      třída Parcel (zásilka)
│   ├── stations.py    abstraktní třída Station + stanice Receiving, Scanner, Sorter, Transport, Dispatch
│   ├── warehouse.py   třída Warehouse - řídí simulaci
│   ├── event_log.py   třídy EventLog a LogEntry - log procesu
│   └── statistics.py  třída Statistics - vyhodnocení
└── tests/
    └── test_sklad.py  testy

## OOP v projektu

- **Abstrakce** - `Station` je abstraktní třída (`ABC`) s metodami `process(parcel)` a `tick(dt)`,
  `process` je abstraktní metoda, takže `Station` nejde vytvořit přímo
- **Dědičnost** - `Receiving`, `Scanner`, `Sorter`, `Transport` a `Dispatch` dědí ze `Station`
- **Override / polymorfismus** - každá stanice má vlastní `process()`, sklad ale u všech volá stejné `tick()`
- **Kompozice** - `Warehouse` obsahuje stanice, zásilky a log a řídí, jak spolu fungují
- **Zapouzdření** - data a metody jsou spolu v třídách, hodnoty se čtou přes gettery (`get_load()`, `get_lead_time()`)
- **Magické metody** - `__init__`, `__str__`, `__len__`

## Instalace

Stačí Python 3. Používají se jen standardní knihovny.

## Spuštění

Ve složce projektu:

python main.py

(na Windows případně `py main.py`)

Vypíše se začátek logu a statistiky, celý log se uloží do `simulace_log.csv`.
Délka simulace a seed se dají změnit nahoře v `main.py`.

## Testy

```
python -m unittest
```

(na Windows případně `py -m unittest`)