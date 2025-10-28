# Foxess V2 Integration for Home Assistant

A custom Home Assistant integration for Foxess V2 solar inverter systems. This integration connects to the Foxess Cloud v2 platform using your username and password to retrieve real-time and historical data from your solar system.

## Features

✅ **Real-time Monitoring**
- PV (Solar) Power
- Battery State of Charge (SoC)
- Battery Power (Charge/Discharge)
- Grid Power (Import/Export)
- Load Power (Home Consumption)
- Inverter Power

✅ **Daily Energy Totals**
- Energy Generation Today
- Total Energy Generated
- Feed-in Energy Today
- Grid Consumption Today
- Battery Charge Today
- Battery Discharge Today

✅ **Easy Setup**
- Simple configuration through Home Assistant UI
- No API keys needed - just username and password
- Automatic data updates every 5 minutes

## Installation

### HACS (Recommended)

1. Open HACS in your Home Assistant instance
2. Click on "Integrations"
3. Click the three dots in the top right corner
4. Select "Custom repositories"
5. Add this repository URL: `https://github.com/yourusername/foxess-v2-hacs`
6. Select category: "Integration"
7. Click "Add"
8. Click "Install" on the Foxess V2 integration
9. Restart Home Assistant

### Manual Installation

1. Download the `custom_components/foxess_v2` folder from this repository
2. Copy it to your Home Assistant's `custom_components` directory
3. Restart Home Assistant

## Configuration

1. Go to **Settings** → **Devices & Services**
2. Click **Add Integration**
3. Search for **Foxess V2**
4. Enter your Foxess Cloud credentials:
   - **Username**: Your Foxess Cloud email
   - **Password**: Your Foxess Cloud password
5. Click **Submit**

The integration will automatically discover your inverter and create all available sensors.

## Sensors

All sensors will appear with the prefix `sensor.foxess_`:

| Sensor | Description | Unit |
|--------|-------------|------|
| `foxess_pv_power` | Current solar power generation | kW |
| `foxess_battery_state_of_charge` | Battery charge level | % |
| `foxess_battery_power` | Battery charge/discharge power | kW |
| `foxess_grid_power` | Grid import/export power | kW |
| `foxess_load_power` | Home consumption power | kW |
| `foxess_inverter_power` | Inverter output power | kW |
| `foxess_energy_today` | Solar energy generated today | kWh |
| `foxess_energy_total` | Total solar energy generated | kWh |
| `foxess_feed_in_energy_today` | Energy exported to grid today | kWh |
| `foxess_grid_consumption_today` | Energy imported from grid today | kWh |
| `foxess_battery_charge_today` | Energy charged to battery today | kWh |
| `foxess_battery_discharge_today` | Energy discharged from battery today | kWh |

## Dashboard Example

Here's a simple Lovelace card configuration to display your solar data:

```yaml
type: vertical-stack
cards:
  - type: entities
    title: Solar System
    entities:
      - entity: sensor.foxess_pv_power
        name: Solar Power
      - entity: sensor.foxess_battery_state_of_charge
        name: Battery Level
      - entity: sensor.foxess_battery_power
        name: Battery Power
      - entity: sensor.foxess_grid_power
        name: Grid Power
      - entity: sensor.foxess_load_power
        name: Home Consumption
  - type: entities
    title: Today's Energy
    entities:
      - entity: sensor.foxess_energy_today
        name: Solar Generated
      - entity: sensor.foxess_feed_in_energy_today
        name: Exported to Grid
      - entity: sensor.foxess_grid_consumption_today
        name: Imported from Grid
      - entity: sensor.foxess_battery_charge_today
        name: Battery Charged
      - entity: sensor.foxess_battery_discharge_today
        name: Battery Discharged
```

## Troubleshooting

### Invalid Authentication
- Verify your username and password are correct
- Try logging into https://www.foxesscloud.com/v2/ manually to confirm
- Make sure you're using the V2 platform, not the old API-based system

### No Data Showing
- Check if your inverter is online in the Foxess Cloud
- Wait for the first data update (up to 5 minutes)
- Check Home Assistant logs for errors: Settings → System → Logs

### Sensors Show "Unavailable"
- The integration updates every 5 minutes
- Check your internet connection
- Verify Foxess Cloud is accessible

## Support

If you encounter any issues:
1. Check the [Issues](https://github.com/yourusername/foxess-v2-hacs/issues) page
2. Enable debug logging and check logs
3. Create a new issue with:
   - Home Assistant version
   - Integration version
   - Error messages from logs

## Debug Logging

To enable debug logging, add this to your `configuration.yaml`:

```yaml
logger:
  default: info
  logs:
    custom_components.foxess_v2: debug
```

## Credits

Developed for the Home Assistant community to support Foxess V2 solar systems.

## License

MIT License - see LICENSE file for details

## Disclaimer

This is an unofficial integration and is not affiliated with or endorsed by Foxess. Use at your own risk.
