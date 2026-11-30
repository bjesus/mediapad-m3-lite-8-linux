#!/bin/sh
B=/tmp/bench-launch.sh
run() { $B "$1" "$2" "$3" cold; $B "$1" "$2" "$3" warm; $B "$1" "$2" "$3" warm; }
run org.gnome.Settings org.gnome.Settings gnome-control-center
run org.gnome.Nautilus org.gnome.Nautilus nautilus
run org.gnome.Console org.gnome.Console kgx
run org.gnome.Calculator org.gnome.Calculator gnome-calculator
run org.gnome.TextEditor org.gnome.TextEditor gnome-text-editor
run org.gnome.Snapshot org.gnome.Snapshot snapshot
run org.mozilla.firefox-esr firefox firefox-esr
