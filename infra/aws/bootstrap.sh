#!/bin/bash
set -euo pipefail
dnf install -y docker awscli-2 unzip
systemctl enable --now docker amazon-ssm-agent
mkdir -p /usr/local/lib/docker/cli-plugins
cd /tmp
curl --fail --location --retry 3 https://github.com/docker/compose/releases/download/v2.39.4/docker-compose-linux-x86_64 -o docker-compose-linux-x86_64
curl --fail --location --retry 3 https://github.com/docker/compose/releases/download/v2.39.4/checksums.txt -o checksums.txt
grep ' [*]\?docker-compose-linux-x86_64$' checksums.txt | sha256sum -c -
install -m 0755 docker-compose-linux-x86_64 /usr/local/lib/docker/cli-plugins/docker-compose
volume_serial=$(echo '${DataVolume}' | tr -d '-')
device=''
for attempt in $(seq 1 90); do
  for serial in /sys/block/nvme*/device/serial; do
    if [ "$(tr -d ' \n' < "$serial")" = "$volume_serial" ]; then
      device=/dev/$(echo "$serial" | cut -d/ -f4)
      break
    fi
  done
  [ -n "$device" ] && break
  sleep 2
done
[ -n "$device" ] || { echo 'Persistent EBS device not found'; exit 1; }
if ! blkid "$device"; then mkfs.ext4 "$device"; fi
mkdir -p /srv/perto-state /opt/perto/releases
uuid=$(blkid -s UUID -o value "$device")
grep -q "UUID=$uuid " /etc/fstab || echo "UUID=$uuid /srv/perto-state ext4 defaults,nofail 0 2" >> /etc/fstab
mount /srv/perto-state
mkdir -p /srv/perto-state/db /srv/perto-state/caddy-data /srv/perto-state/caddy-config /srv/perto-state/backups
chown 10001:10001 /srv/perto-state/db
mkdir -p /etc/systemd/system/docker.service.d
printf '[Unit]\nRequiresMountsFor=/srv/perto-state\n' > /etc/systemd/system/docker.service.d/persistent-state.conf
systemctl daemon-reload
touch /opt/perto/bootstrap-ready
