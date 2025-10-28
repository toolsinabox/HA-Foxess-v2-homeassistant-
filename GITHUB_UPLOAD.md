# 🚀 Quick GitHub Setup - 2 Minutes!

Follow these steps to upload your Foxess V2 integration to GitHub:

## Step 1: Create GitHub Repository (Web)

1. Go to https://github.com/new
2. **Repository name**: `foxess-v2-hacs`
3. **Description**: `Home Assistant integration for Foxess V2 solar inverters using browser automation`
4. **Visibility**: ✅ Public (required for HACS)
5. **DO NOT** check "Initialize with README" (we already have one)
6. Click **"Create repository"**

## Step 2: Upload Files (Terminal)

Open terminal in `/app` directory and run these commands:

```bash
cd /app

# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit
git commit -m "Initial release: Foxess V2 browser-based HACS integration"

# Add your GitHub repo as remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/foxess-v2-hacs.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Step 3: Create Release

1. Go to your repo: `https://github.com/YOUR_USERNAME/foxess-v2-hacs`
2. Click **"Releases"** → **"Create a new release"**
3. **Tag**: `v1.0.0`
4. **Release title**: `v1.0.0 - Initial Release`
5. **Description**:
   ```
   # Foxess V2 Integration v1.0.0
   
   Initial release of Home Assistant HACS integration for Foxess V2 solar systems.
   
   ## Features
   - ✅ Browser-based authentication (no API key needed)
   - ✅ Real-time solar monitoring
   - ✅ Battery state of charge
   - ✅ Daily energy statistics
   - ✅ 12 comprehensive sensors
   
   ## Installation
   See [README.md](README.md) and [BROWSER_INSTALLATION.md](BROWSER_INSTALLATION.md)
   
   ## Requirements
   - Home Assistant 2024.1.0+
   - Playwright browser automation
   ```
6. Click **"Publish release"**

## Step 4: Install in Home Assistant

### Option A: HACS Custom Repository

1. Open Home Assistant
2. Go to **HACS** → **Integrations**
3. Click **⋮** (three dots) → **Custom repositories**
4. Add repository:
   - **URL**: `https://github.com/YOUR_USERNAME/foxess-v2-hacs`
   - **Category**: Integration
5. Click **"Add"**
6. Find "Foxess V2" and click **"Install"**

### Option B: Manual Install

```bash
# SSH into Home Assistant
cd /config/custom_components/
git clone https://github.com/YOUR_USERNAME/foxess-v2-hacs.git foxess_v2_temp
mv foxess_v2_temp/custom_components/foxess_v2 ./
rm -rf foxess_v2_temp
```

## Step 5: Install Playwright

```bash
# SSH into Home Assistant
docker exec homeassistant pip install playwright
docker exec homeassistant playwright install chromium

# Or for HA Core
source /srv/homeassistant/bin/activate
pip install playwright
playwright install chromium
```

## Step 6: Configure Integration

1. Restart Home Assistant
2. **Settings** → **Devices & Services** → **Add Integration**
3. Search **"Foxess V2"**
4. Enter credentials:
   - Username: `eddie@toolsinabox.com.au`
   - Password: Your password
5. Done! Sensors will appear in 5 minutes

## Your Sensor IDs

After setup, you'll have these sensors:

```yaml
sensor.foxess_pv_power              # 0.37 kW
sensor.foxess_battery_state_of_charge  # 89%
sensor.foxess_load_power            # 0.36 kW
sensor.foxess_energy_today          # 0 kWh
sensor.foxess_energy_total          # 5.0 kWh
sensor.foxess_feed_in_energy_today  # 0 kWh
sensor.foxess_grid_consumption_today # 0.1 kWh
```

## Sharing with Others

Once on GitHub, others can install by:

1. HACS → Custom repositories
2. Add your GitHub URL
3. Install "Foxess V2"
4. They use their own Foxess credentials

---

## Quick Copy-Paste Commands

Replace `YOUR_USERNAME` with your GitHub username:

```bash
cd /app
git init
git add .
git commit -m "Initial release: Foxess V2 HACS integration"
git remote add origin https://github.com/YOUR_USERNAME/foxess-v2-hacs.git
git branch -M main
git push -u origin main
```

---

## Need Help?

If you get stuck:
1. **Git not installed?**: `apt-get install git`
2. **GitHub authentication?**: Use Personal Access Token instead of password
3. **Files missing?**: Check `/app/custom_components/foxess_v2/` has all files

Your repo URL will be:
`https://github.com/YOUR_USERNAME/foxess-v2-hacs`

This is what you share for people to install! 🎉
