# Amtron Wallbox – Home Assistant Integration

Eine HACS-kompatible Custom Integration für **Mennekes AMTRON Wallboxen** (4You, 4Business, Charge Control) mit Anbindung über **Modbus TCP**.

## Features

- **22 Sensoren**: Spannung, Strom, Leistung, Energie pro Phase und gesamt
- **Ladestatus & Fahrzeugstatus** (IEC 61851 CP States A–E)
- **4 Binary Sensoren**: Ladevorgang aktiv, Fahrzeug verbunden, Fehler, Ladepunkt verfügbar
- **Steuerung**: Ladevorgang starten/stoppen, HEMS-Stromlimit, Safe Current, Phasenumschaltung
- **Konfiguration über die UI** (Config Flow) – kein YAML nötig
- **Deutsch & Englisch** sprachunterstützt

## Unterstützte Modelle

| Serie | Modelle |
|-------|---------|
| AMTRON 4You | 400, 500 |
| AMTRON 4Business | 600, 700 |
| AMTRON Charge Control | Professional, Compact |

## Voraussetzungen

- Home Assistant 2024.1.0 oder höher
- [HACS](https://hacs.xyz/) installiert
- Modbus TCP auf der Wallbox aktiviert (Menü: *Einstellungen → Modbus TCP*)
- Die Wallbox erlaubt **nur eine Modbus-TCP-Verbindung gleichzeitig** – stelle sicher, dass kein anderes System (z.B. Energiemanagement) die Verbindung hält.

## Installation

### Über HACS (empfohlen)

1. Öffne **HACS** in Home Assistant
2. Gehe zu **Integrationen** → **⋮** → **Benutzerdefinierte Repositories**
3. Füge diese Repository-URL hinzu und wähle Kategorie **Integration**:
   ```
   https://github.com/danielbitzer/amtron-home-assistant-hacs
   """
4. Klicke auf **Hinzufügen** und installiere die Integration
5. Starte Home Assistant neu

### Manuell

1. Lade das neueste Release herunter
2. Entpacke die ZIP und kopiere `custom_components/amtron_wallbox/` nach `config/custom_components/` in deiner Home-Assistant-Installation
3. Starte Home Assistant neu

## Konfiguration

1. Gehe zu **Einstellungen** → **Geräte & Dienste**
2. Klicke auf **+ Integration hinzufügen**
3. Suche nach **Amtron Wallbox**
4. Gib die IP-Adresse deiner Wallbox ein (Standard-Port: `502`, Slave-ID: `1`)

## Entitäten

### Sensoren

| Entität | Beschreibung | Einheit |
|---------|-------------|---------|
| `voltage_l1/l2/l3` | Spannung pro Phase | V |
| `current_l1/l2/l3` | Strom pro Phase | A |
| `power_l1/l2/l3` | Leistung pro Phase | W |
| `total_power` | Gesamtleistung | W |
| `energy_l1/l2/l3` | Energie pro Phase (kumuliert) | kWh |
| `total_energy` | Gesamtenergie (kumuliert) | kWh |
| `session_energy` | Energie des aktuellen Ladevorgangs | kWh |
| `session_duration` | Dauer des aktuellen Ladevorgangs | s |
| `signaled_current` | Signalisierter Ladestrom | A |
| `max_current_ev` | Maximaler Strom (Fahrzeug) | A |
| `safe_current` | Safe Current | A |
| `hems_current_limit` | HEMS Stromlimit | A |
| `cp_status` | Ladestatus (IEC 61851) | – |
| `vehicle_state` | Fahrzeugstatus (CP State A–E) | – |

### Binary Sensoren

| Entität | Beschreibung |
|---------|-------------|
| `charging_active` | Ladevorgang läuft |
| `vehicle_connected` | Fahrzeug ist verbunden |
| `error_active` | Fehlerzustand aktiv |
| `cp_available` | Ladepunkt verfügbar |

### Steuerungen

| Entität | Typ | Beschreibung |
|---------|-----|-------------|
| `charging_switch` | Switch | Ladevorgang starten/stoppen |
| `hems_current_limit` | Number | HEMS-Stromlimit (6–32 A) |
| `safe_current` | Number | Safe Current (6–32 A) |
| `phase_switch_mode` | Select | Phasenumschaltung (Auto/1-phasig/3-phasig) |

## Modbus-Register (Referenz)

Die Integration nutzt das **Modbus-Protokoll v1.5** der AMTRON Wallboxen:

| Register | Beschreibung |
|----------|-------------|
| 104 | CP Status |
| 122 | Vehicle State |
| 124 | CP Availability |
| 131 | Safe Current |
| 200–227 | Meter Block (Spannung, Strom, Leistung, Energie) |
| 706 | Signaled Current |
| 715 | Max Current EV |
| 716–719 | Session Energy & Duration |
| 2000 | HEMS Current Limit |
| 2020 | Phase Switch Mode |

Vollständige Registerdokumentation: [Mennekes Modbus TCP Spezifikation](https://update.mennekes.de/hcc3/1.13/Description%20Modbus_AMTRON%20HCC3_v01_2021-06-25_en.pdf)

## Fehlerbehebung

### "Verbindung fehlgeschlagen"

- Prüfe, ob Modbus TCP auf der Wallbox aktiviert ist
- Stelle sicher, dass kein anderes System die Modbus-Verbindung hält (die Wallbox erlaubt nur **einen** Client)
- Prüfe IP-Adresse und Port (Standard: `502`)
- Prüfe die Firewall-Regeln zwischen Home Assistant und der Wallbox

### Sensoren zeigen "unavailable"

- Die Wallbox hat die Modbus-Verbindung getrennt – prüfe, ob ein anderes System zugreift
- Starte die Integration neu (Einstellungen → Geräte & Dienste → Amtron Wallbox → ⋮ → Neu laden)

## Lizenz

MIT License – siehe [LICENSE](LICENSE)

## Credits

Inspiriert von der Community-Arbeit rund um Mennekes AMTRON Integrationen, insbesondere:
- [nobelp/mennekes-amtron-ha](https://github.com/nobelp/mennekes-amtron-ha)
- [TenOfNine/Mennekes-HA-Integration](https://github.com/TenOfNine/Mennekes-HA-Integration)
