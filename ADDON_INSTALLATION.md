# Foxess V2 - Complete Installation Guide

## Two-Part Installation

This integration requires **TWO components**:

1. **Foxess V2 Scraper Add-on** - Does the browser scraping
2. **Foxess V2 Integration** - Creates the sensors in Home Assistant

Both are needed for the system to work!

---

## Part 1: Install the Add-on

### Step 1: Add Repository to Add-on Store

1. Go to **Settings → Add-ons → Add-on Store**
2. Click the **3 dots** (top right) → **Repositories**
3. Add this URL: `https://github.com/YOUR_USERNAME/foxess-v2-addon`
4. Click **Add**

### Step 2: Install Foxess V2 Scraper

1. Refresh the add-on store
2. Find **"Foxess V2 Scraper"**
3. Click **Install** (takes 2-3 minutes to download Chromium)

### Step 3: Configure the Add-on

1. Go to the **Configuration** tab
2. Enter your Foxess credentials:
   ```yaml
   username: eddie@toolsinabox.com.au
   password: Asc221210%
   port: 8099
   ```
3. Click **Save**

### Step 4: Start the Add-on

1. Go to the **Info** tab
2. Click **Start**
3. Enable **"Start on boot"**
4. Enable **"Watchdog"**

### Step 5: Check Logs

Click the **Log** tab - you should see:
```
[INFO] Starting Foxess V2 Scraper...
[INFO] Logging in to Foxess V2...
[INFO] Login successful!
[INFO] Foxess V2 Scraper running on port 8099
```

---

## Part 2: Install the Integration

### Step 1: Install via HACS

1. Open **HACS → Integrations**
2. Click **3 dots → Custom repositories**
3. Add: `https://github.com/YOUR_USERNAME/foxess-v2-hacs`
4. Category: **Integration**
5. Click **Install**

### Step 2: Restart Home Assistant

**Settings → System → Restart**

### Step 3: Add Integration

1. **Settings → Devices & Services → Add Integration**
2. Search for **"Foxess V2"**
3. Enter your credentials (same as add-on):
   - Username: `eddie@toolsinabox.com.au`
   - Password: `Asc221210%`
4. Click **Submit**

### Step 4: Verify Sensors

Go to **Settings → Devices & Services → Foxess V2**

You should see 12 sensors:
- `sensor.foxess_pv_power`
- `sensor.foxess_battery_state_of_charge`
- `sensor.foxess_battery_power`
- `sensor.foxess_grid_power`
- `sensor.foxess_load_power`
- `sensor.foxess_inverter_power`
- `sensor.foxess_energy_today`
- `sensor.foxess_energy_total`
- `sensor.foxess_feed_in_energy_today`
- `sensor.foxess_grid_consumption_today`
- `sensor.foxess_battery_charge_today`
- `sensor.foxess_battery_discharge_today`

---

## How It Works

```
┌─────────────────────────────────────────┐
│   Foxess V2 Scraper Add-on              │
│   - Runs Chromium browser               │
│   - Logs into Foxess Cloud              │
│   - Scrapes data every request          │
│   - HTTP API on port 8099               │
└──────────────┬──────────────────────────┘
               │
               │ HTTP Request
               ↓
┌─────────────────────────────────────────┐
│   Foxess V2 Integration                 │
│   - Calls add-on API                    │
│   - Updates every 5 minutes             │
│   - Creates 12 sensors                  │
└─────────────────────────────────────────┘
```

---

## Troubleshooting

### Add-on Won't Start

1. Check logs in add-on
2. Verify credentials are correct
3. Try logging in manually at https://www.foxesscloud.com/v2/

### Integration Shows "Unavailable"

1. Make sure add-on is **running**
2. Check add-on logs for errors
3. Restart both add-on and integration

### Sensors Show 0 Values

1. Wait 5 minutes for first update
2. Check if your inverter is online in Foxess Cloud
3. Enable debug logging:

```yaml
logger:
  default: info
  logs:
    custom_components.foxess_v2: debug
```

### Add-on Uses Too Much CPU/Memory

This is normal - browser automation is resource-intensive:
- **CPU**: 5-10% during scraping (only for ~10 seconds every 5 min)
- **Memory**: ~200MB constant
- **Disk**: ~175MB for Chromium

---

## Performance

- **Update frequency**: Every 5 minutes
- **Scraping time**: 8-12 seconds per update
- **Browser startup**: 3-5 seconds
- **Login time**: 5-8 seconds
- **Session reuse**: 4 minutes (to reduce logins)

---

## Uninstallation

### Remove Integration
Settings → Devices & Services → Foxess V2 → Delete

### Remove Add-on
Settings → Add-ons → Foxess V2 Scraper → Uninstall

---

## Support

- **Integration issues**: https://github.com/YOUR_USERNAME/foxess-v2-hacs/issues
- **Add-on issues**: https://github.com/YOUR_USERNAME/foxess-v2-addon/issues
- **Home Assistant Community**: https://community.home-assistant.io/

---

## Security Note

Your Foxess credentials are stored:
- In the add-on configuration (encrypted by Home Assistant)
- Never sent anywhere except directly to foxesscloud.com
- Used only for logging into Foxess

---

**You're all set! Your Foxess V2 solar data should now be available in Home Assistant!** ☀️🔋
