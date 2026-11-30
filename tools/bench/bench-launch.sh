#!/bin/sh
# usage: bench-launch.sh <desktop-id> <app_id substring> <exe name> [cold|warm]
export XDG_RUNTIME_DIR=/run/user/$(id -u) WAYLAND_DISPLAY=wayland-0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$(id -u)/bus
desk=$1; aid=$2; exe=$3; mode=${4:-warm}
up() { cut -d' ' -f1 /proc/uptime | tr -d .; }
if [ "$mode" = cold ]; then sync; echo 1234 | sudo -S sh -c 'echo 3 > /proc/sys/vm/drop_caches' 2>/dev/null; sleep 1; fi
t0=$(up)
gtk-launch "$desk" >/dev/null 2>&1 &
n=0
while ! wlrctl toplevel list 2>/dev/null | grep -qi "$aid"; do sleep 0.05; n=$((n+1)); [ $n -gt 800 ] && { echo "$desk $mode TIMEOUT"; exit 1; }; done
t1=$(up)
sleep 1.5
pid=$(pgrep -n -x "$exe" 2>/dev/null)
rss=$(awk '/VmRSS/{printf "%d", $2/1024}' /proc/$pid/status 2>/dev/null)
printf "%-26s %-4s %5d ms  rss=%sMB\n" "$desk" "$mode" $(( (t1-t0)*10 )) "${rss:-?}"
wlrctl toplevel close "app_id:$aid" >/dev/null 2>&1; sleep 0.7
pkill -x "$exe" 2>/dev/null; sleep 1.5
