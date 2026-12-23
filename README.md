# VLSM IPv4 Calculator

Narzędzie CLI w Pythonie do podziału puli adresowej IPv4 metodą **VLSM** (Variable Length Subnet Mask) na podstawie pliku JSON.

## Funkcje
- Automatyczne sortowanie wymagań podsieci malejąco po liczbie hostów.
- Wyliczanie prefiksu CIDR, maski, adresu sieci, zakresu użytecznych hostów oraz broadcastu.
- Walidacja brakującej przestrzeni adresowej, duplikatów nazw i niepoprawnych wartości.
- Eksport wyników do pliku JSON `--output` ``[cite: 3].
- Testy jednostkowe (`pytest`).

## Uruchomienie
```bash
python src/vlsm_calc.py --config examples/sample_subnets.json
python src/vlsm_calc.py --config examples/sample_subnets.json --output wynik.json

### Format wejścia (JSON)
Kodowanie **UTF-8 bez BOM**, wymagane klucze `base_cidr` oraz `subnets`:
```json
{
  "base_cidr": "10.50.0.0/22",
  "subnets": [
    {"name": "CORE_LAN", "hosts": 300},
    {"name": "LINKS", "hosts": 2}
  ]
}