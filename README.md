# BondScout - Telegram Bot for Bond Search

Automatic bond search via Tinkoff Invest API with yield calculation.

## Features

- 🔍 Search bonds by specified criteria
- 💰 Yield calculation including taxes and commissions
- 👥 Multi-user mode (each user uses their own token)
- 🔐 Token encryption (AES-256)
- 🔄 Automatic restart on crash
- 🤖 Simple Telegram interface

## Bond Selection Criteria

- Maturity period: 1-2 years
- Currency: RUB only
- Coupon type: fixed
- No amortization and call options
- Minimum yield (depends on maturity):
  - up to 1 year: 16.1%
  - 1-1.25 years: 15.65%
  - 1.25-1.5 years: 15.23%
  - 1.5+ years: 15.0%

---

## 🚀 Quick Start

### Local Testing

**Easiest way:**

```bash
# 1. Initial setup (creates venv, installs dependencies)
chmod +x setup.sh
./setup.sh

# 2. Edit .env
nano .env  # Set TELEGRAM_BOT_TOKEN

# 3. Run bot
./start_bot.sh
```

**Or manually:**

```bash
# 1. Create venv and install dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Create configuration
cp env.example .env
nano .env

# 3. Run
python run.py
```

Stop: `Ctrl+C`

### Production Server Setup

```bash
# 1. Install dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Create configuration
cp env.example .env
nano .env  # Set TELEGRAM_BOT_TOKEN

# 3. Install systemd service
chmod +x install_service.sh
sudo ./install_service.sh

# 4. Start
sudo systemctl start bondscout
```

**Done!** Bot will run 24/7 with automatic restart.

---

## 📋 Bot Management

### systemd Commands (on server)

```bash
sudo systemctl start bondscout      # Start
sudo systemctl stop bondscout       # Stop
sudo systemctl restart bondscout    # Restart
sudo systemctl status bondscout     # Status
```

### View Logs

```bash
# Last 100 lines
sudo journalctl -u bondscout -n 100 --no-pager

# Real-time monitoring
sudo journalctl -u bondscout -f

# For specific period
sudo journalctl -u bondscout --since "10 minutes ago"
sudo journalctl -u bondscout --since "2024-01-10 14:00"
```

---

## 🤖 Bot Usage

### Available Commands

- `/start` - Start bot and check token status
- `/help` - Show help
- `/settoken YOUR_TOKEN` - Set Tinkoff Invest API token
- `/find` - Search suitable bonds
- `/deletetoken` - Delete your token

### Getting Tinkoff Invest API Token

1. Open Tinkoff Investments mobile app
2. Go to: Settings → Trading settings → API tokens
3. Create new token:
   - Name: BondScout (or any name)
   - Permissions: **Read only** (recommended)
4. Copy token and send to bot: `/settoken YOUR_TOKEN`

⚠️ **Important:** Message with token will be automatically deleted for security.

### Search Example

1. Set token: `/settoken t.YOUR_ACTUAL_TOKEN_HERE`
2. Search bonds: `/find`
3. Wait few minutes (bot scans all available bonds)
4. Get results:
   - Top-10 bonds in message
   - Full list in Excel file

---

## ⚙️ Configuration

### Environment Variables

Create `.env` file from example:

```bash
cp env.example .env
nano .env
```

**Required parameters:**

```bash
# Telegram Bot Token (required)
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here

# Encryption Key (optional, auto-generated)
ENCRYPTION_KEY=generated_or_your_key_here

# User Tokens Storage (optional)
USER_TOKENS_FILE=user_tokens.json

# Encryption Key File (optional)
ENCRYPTION_KEY_FILE=.encryption_key

# Logging Level (optional)
LOG_LEVEL=INFO

# Bond Search Criteria (optional)
MIN_MATURITY_YEARS=1
MAX_MATURITY_YEARS=2
```

### Encryption Key Management

**View current key:**
```bash
python scripts/generate_key.py show
```

**Generate new key:**
```bash
python scripts/generate_key.py generate
```

Then add to `.env`:
```bash
export ENCRYPTION_KEY='your_generated_key_here'
```

⚠️ **Important:** If you change encryption key, all saved user tokens will become invalid. Users will need to set tokens again.

---

## 📁 Project Structure

```
bonds/
├── run.py                          # Application entry point
├── requirements.txt                # Python dependencies
├── env.example                     # Configuration example
├── .env                            # Configuration (create from env.example)
│
├── scripts/                        # Utility scripts
│   └── generate_key.py            # Encryption key management
│
├── src/                           # Source code
│   ├── bot/                       # Telegram bot
│   │   ├── handlers.py           # Command handlers
│   │   └── main.py               # Bot initialization
│   ├── core/                      # Core functionality
│   │   ├── config.py             # Configuration management
│   │   └── encryption.py         # Token encryption
│   ├── models/                    # Data models
│   │   └── bond.py               # Bond model (Pydantic)
│   └── services/                  # Business logic
│       ├── bonds_finder.py       # Bond search logic
│       └── user_tokens.py        # User token management
│
├── setup.sh                       # Initial setup script
├── start_bot.sh                   # Quick start script
├── install_service.sh             # systemd service installation
└── bondscout.service              # systemd service configuration
```

### Module Descriptions

**`run.py`** - Application entry point
- Initializes logging
- Runs bot with error handling and auto-restart

**`src/bot/`** - Telegram bot
- `handlers.py` - Command handlers (/start, /find, etc.)
- `main.py` - Bot initialization and startup

**`src/core/`** - Core functionality
- `config.py` - Loads and validates configuration from .env
- `encryption.py` - AES-256 token encryption

**`src/models/`** - Data models
- `bond.py` - Bond Pydantic model with validation

**`src/services/`** - Business logic
- `bonds_finder.py` - Bond search via Tinkoff API
- `user_tokens.py` - Encrypted token storage

**`scripts/`** - Utilities
- `generate_key.py` - Encryption key generation and management

---

## 🏗️ Architecture Principles

1. **Modularity**: Code split into logical modules (bot, core, models, services)
2. **Type Safety**: Full type hinting with Python 3.9+ (PEP 604)
3. **Data Validation**: Pydantic for bond models
4. **Security**: AES-256 encryption for user tokens
5. **Error Handling**: Graceful error handling at all levels
6. **Logging**: Structured logging for debugging and monitoring
7. **Async**: Asynchronous operations where beneficial

---

## 🛠️ Development

### Requirements

- Python 3.9+
- pip
- venv (recommended)

### Installation

```bash
# Clone repository
git clone <repository_url>
cd bonds

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Create configuration
cp env.example .env
nano .env
```

### Running

```bash
# Activate venv
source venv/bin/activate

# Run bot
python run.py
```

### Project Structure Changes

If you're migrating from older version:

1. **New entry point**: Use `run.py` instead of `bot.py`
2. **Modular structure**: Code split into `src/` with submodules
3. **Scripts folder**: Utilities moved to `scripts/`
4. **Type hints**: Modern Python 3.9+ syntax (`list[Bond]` instead of `List[Bond]`)

---

## 🔧 Production Deployment

### Via systemd (Recommended)

```bash
# 1. Setup project
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Configure
cp env.example .env
nano .env  # Set TELEGRAM_BOT_TOKEN

# 3. Install service
chmod +x install_service.sh
sudo ./install_service.sh

# 4. Enable autostart
sudo systemctl enable bondscout

# 5. Start
sudo systemctl start bondscout
```

### Service Management

```bash
# Check status
sudo systemctl status bondscout

# View logs
sudo journalctl -u bondscout -f

# Restart
sudo systemctl restart bondscout

# Stop
sudo systemctl stop bondscout
```

### Updating

**Recommended (safest way):**

```bash
# Use automated update script
chmod +x update_bot.sh
./update_bot.sh
```

This script will:
- Show current bot activity
- Ask for confirmation
- Update dependencies
- Perform graceful restart (35s timeout for active operations)
- Verify successful restart

**Manual update:**

```bash
# 1. Update code
git pull  # or upload new files

# 2. Update dependencies (if needed)
source venv/bin/activate
pip install -r requirements.txt

# 3. Graceful restart
sudo systemctl restart bondscout

# 4. Check status
sudo systemctl status bondscout
```

**⚠️ Important:** 
- `restart` performs graceful shutdown (waits up to 35 seconds for active `/find` operations)
- Active users won't lose their progress if operation completes within timeout
- Bot sends SIGTERM → waits for cleanup → SIGKILL only after timeout

---

## 🐛 Troubleshooting

### Bot doesn't start

**Check logs:**
```bash
sudo journalctl -u bondscout -n 50
```

**Common issues:**

1. **"TELEGRAM_BOT_TOKEN is not set"**
   - Solution: Set token in `.env` file

2. **"ModuleNotFoundError"**
   - Solution: Install dependencies: `pip install -r requirements.txt`

3. **"Permission denied"**
   - Solution: Check file permissions: `chmod +x install_service.sh`

### Token issues

**"Token may be invalid or expired"**

1. Check token in Tinkoff app
2. Create new token
3. Delete old token in bot: `/deletetoken`
4. Set new token: `/settoken NEW_TOKEN`

**"Token cannot be decrypted"**

Happens when encryption key changed.

Solution:
1. Users delete old token: `/deletetoken`
2. Users set new token: `/settoken YOUR_TOKEN`

### Search issues

**"No suitable bonds found"**

Possible reasons:
1. Criteria too strict (try adjusting MIN_MATURITY_YEARS, MAX_MATURITY_YEARS)
2. Market conditions changed
3. API access issues

**"API rate limit exceeded"**

Bot automatically waits 60 seconds between rate limit hits. This is normal during bond search.

---

## 📊 Yield Calculation

### Formula

```python
annual_yield = (
    (nominal - price + total_coupons) / 
    (broker_commission * (price + aci)) * 
    tax_coefficient / 
    months_to_maturity * 12
)
```

### Parameters

- **Broker commission**: 1.003 (0.3%)
- **Tax coefficient**: 0.87 (13% tax)
- **Nominal**: Bond face value (usually 1000 ₽)
- **Price**: Current market price
- **ACI**: Accrued Coupon Interest
- **Total coupons**: Sum of all coupons until maturity

### Example

Bond with:
- Price: 990 ₽
- Nominal: 1000 ₽
- ACI: 5 ₽
- 8 coupons × 50 ₽ = 400 ₽
- 18 months to maturity

```python
yield = (1000 - 990 + 400) / (1.003 * (990 + 5)) * 0.87 / 18 * 12
yield ≈ 22.8% per annum
```

---

## 🔐 Security

### Token Storage

- User tokens encrypted with AES-256
- Encryption key stored in `.encryption_key` file or `ENCRYPTION_KEY` environment variable
- File permissions: 600 (readable only by owner)

### Best Practices

1. **Use read-only tokens** in Tinkoff Invest API
2. **Don't share** your `.env` file or encryption key
3. **Set file permissions**:
   ```bash
   chmod 600 .env
   chmod 600 .encryption_key
   chmod 600 user_tokens.json
   ```
4. **Regular backups** of `.encryption_key` (without it, tokens cannot be decrypted)

---

## 📝 License

MIT

---

## 🤝 Contributing

Pull requests welcome! For major changes, please open an issue first.

---

## 📧 Support

If you encounter issues or have questions:

1. Check **Troubleshooting** section
2. Check logs: `sudo journalctl -u bondscout -f`
3. Create issue on GitHub

---

## 🎯 Roadmap

- [ ] Custom search criteria per user
- [ ] Accurate credit ratings from Moscow Exchange
- [ ] Adaptive yield criteria relative to key rate
- [x] Graceful shutdown for safe updates
- [x] Automated update script

---

**Happy investing! 📈**
