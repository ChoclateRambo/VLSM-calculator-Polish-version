# VLSM IPv4 Calculator

Narzędzie CLI w Pythonie do podziału puli adresowej IPv4 metodą **VLSM** (Variable Length Subnet Mask) na podstawie pliku JSON.

## Funkcje
- Automatyczne sortowanie wymagań podsieci malejąco po liczbie hostów.
- Wyliczanie prefiksu CIDR, maski, adresu sieci, zakresu użytecznych hostów oraz broadcastu.
- Walidacja brakującej przestrzeni adresowej, duplikatów nazw i niepoprawnych wartości.
- Eksport wyników do pliku JSON (`--output`).
- Testy jednostkowe (`pytest`).

## Uruchomienie
```bash
python src/vlsm_calc.py --config examples/sample_subnets.json