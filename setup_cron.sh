#!/bin/bash
# Setup cron job for daily report at 9:00 AM

echo "Setting up daily report cron job..."

# Create the cron entry
CRON_ENTRY="0 9 * * * cd ~/github/EmergentMoney && ./run_report.sh >> ~/github/EmergentMoney/cron.log 2>&1"

# Add to crontab
(crontab -l 2>/dev/null | grep -v "EmergentMoney"; echo "$CRON_ENTRY") | crontab -

echo "✅ Cron job set up successfully!"
echo "Daily report will be generated at 9:00 AM"
echo ""
echo "Current crontab:"
crontab -l | grep EmergentMoney
