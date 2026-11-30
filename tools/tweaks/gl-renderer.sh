#!/bin/sh
# Use GTK's GL renderer session-wide on the tablet (pmOS forces cairo on Adreno 505), except for
# Settings, whose panel churn hits a GTK GL-context teardown bug. Measured: ~2x lower app CPU and
# +15-25 % fps while scrolling (docs/PERFORMANCE.md). Takes effect at the next login.
#   gl-renderer.sh apply | revert | status
set -e
case "$1" in
apply)
	mkdir -p ~/.config/environment.d ~/.local/share/applications
	printf 'GSK_RENDERER=gl\n' > ~/.config/environment.d/50-gsk-gl.conf
	# shells/session wrappers read /etc/profile.d; this sorts after adreno-quirks.sh
	echo 1234 | sudo -S sh -c 'printf "# override of adreno-quirks.sh (see docs/PERFORMANCE.md)\nexport GSK_RENDERER=gl\n" > /etc/profile.d/zz-gsk-gl.sh'
	# Settings: launch through Exec (not D-Bus activation) with cairo
	sed -e 's/^DBusActivatable=true/DBusActivatable=false/' \
	    -e 's#^Exec=gnome-control-center#Exec=env GSK_RENDERER=cairo gnome-control-center#' \
	    /usr/share/applications/org.gnome.Settings.desktop > ~/.local/share/applications/org.gnome.Settings.desktop
	update-desktop-database ~/.local/share/applications 2>/dev/null || true
	echo "applied; log out/in (or reboot) to activate" ;;
revert)
	rm -f ~/.config/environment.d/50-gsk-gl.conf ~/.local/share/applications/org.gnome.Settings.desktop
	echo 1234 | sudo -S rm -f /etc/profile.d/zz-gsk-gl.sh
	update-desktop-database ~/.local/share/applications 2>/dev/null || true
	echo "reverted; log out/in to activate" ;;
status)
	ls -l ~/.config/environment.d/50-gsk-gl.conf /etc/profile.d/zz-gsk-gl.sh ~/.local/share/applications/org.gnome.Settings.desktop 2>&1
	systemctl --user show-environment | grep GSK || echo "GSK_RENDERER not in session env" ;;
*) echo "usage: $0 apply|revert|status"; exit 1 ;;
esac
