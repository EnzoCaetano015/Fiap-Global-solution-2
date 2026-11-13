#!/bin/bash
set -euo pipefail
instance=$1
region=$2
[[ "$instance" =~ ^i-[a-f0-9]+$ ]]
[[ "$region" =~ ^[a-z0-9-]+$ ]]
mkdir -p /opt/perto/monitor
cp /opt/perto/current/infra/aws/health_probe.py /opt/perto/monitor/health_probe.py
chmod 700 /opt/perto/monitor
cat > /etc/systemd/system/perto-health.service <<EOF
[Unit]
Description=Perto de Voce operational health metric
After=docker.service network-online.target
RequiresMountsFor=/srv/perto-state

[Service]
Type=oneshot
User=root
ExecStart=/usr/bin/python3 /opt/perto/monitor/health_probe.py --instance-id $instance --region $region
TimeoutStartSec=55
EOF
cat > /etc/systemd/system/perto-health.timer <<'EOF'
[Unit]
Description=Probe Perto de Voce every minute

[Timer]
OnBootSec=120
OnUnitActiveSec=60
AccuracySec=5

[Install]
WantedBy=timers.target
EOF
systemctl daemon-reload
systemctl enable --now perto-health.timer
systemctl start perto-health.service
