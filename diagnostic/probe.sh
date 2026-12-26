#!/bin/ksh
PATH=/bin:/usr/bin:/sbin:/usr/sbin:/proc/boot:/mnt/EFS_RO/opt/bin:/mnt/EFS_RO/bin
LC_ALL=C
export PATH LC_ALL
set -f
exec 2>/dev/null
# Expand only known USB mount patterns. Require both package files.
found=no
set +f
for volume in /fs/usb[0-9]* /mnt/usb[0-9]* /fs/umass[0-9]* /mnt/umass[0-9]*; do
    [ -f "$volume/CIC.TAG" ] && [ -f "$volume/copie_scr.sh" ] || continue
    read mark < "$volume/CIC.TAG" || continue
    [ "$mark" = CICINFO-USB-1 ] || continue
    cd "$volume" || exit 1
    found=yes
    break
done
set -f
[ "$found" = yes ] || exit 1
read mark < CIC.TAG || exit 1
[ "$mark" = CICINFO-USB-1 ] || exit 1
for f in DIAGNOSTIC.LOG CICINFO.TXT CICINFO.JSON COMPATIBILITY.TXT; do
    [ ! -e "$f" ] || exit 3
done
set -C
exec 3>DIAGNOSTIC.LOG || exit 4
printf "START\n" >&3 || exit 4
stop_platform() {
    printf 'STOP %s\n' "$1" >&3
    exit 2
}
[ "$(uname -s)" = QNX ] || stop_platform OS
arch=$(uname -m)
case "$arch" in sh|sh4|SH4|SH|shle|sh4le) ;; *) stop_platform ARCH;; esac
h=/usr/Hmi/bin/HmiMain
d=/mnt/EFS_RO/DSP/DM642/dvd_dm642.bin
fingerprint() {
    [ -f "$1" ] || return
    pair=$(cksum < "$1") && { printf '%s\n' "$pair"; return; }
    bytes=$(wc -c < "$1") && printf 'unknown %s\n' "$bytes"
}
number() {
    case "$1" in ''|*[!0-9]*) echo unknown;; *) echo "$1";; esac
}
set -- $(fingerprint "$h")
hc=$(number "$1")
hs=$(number "$2")
set -- $(fingerprint "$d")
dc=$(number "$1")
ds=$(number "$2")
build=unknown
if [ -f "$h" ]; then
    candidate=$(strings "$h" | awk '
    match($0,/CIC_L[56]_[A-Za-z0-9]+ B[0-9]+-[0-9]+-[0-9]+[A-Z]+ Build [0-9]+/) {
        v=substr($0,RSTART,RLENGTH)
        if (b && b!=v) bad=1
        b=v
    } END {if(!bad) print b}')
    case "$candidate" in CIC_L*) build="$candidate";; esac
fi
a=unknown
b=unknown
c=unknown
expected=unknown
case "$build" in
@PROFILES@
esac
os=$(uname -r)
case "$os" in ''|*[!0-9.]*) os=unknown;; esac
cpu=unknown
ram=unknown
storage=unknown
case "$a $b $c" in
    *unsupported*|'unknown unknown unknown') ;;
    *)
        info=$(pidin info)
        cpu=$(printf '%s\n' "$info" | awk 'match($0,/SH[0-9][0-9][0-9][0-9]/){print substr($0,RSTART,6);exit}')
        ram=$(printf '%s\n' "$info" | awk '/^FreeMem:/ && $2 ~ /^[0-9.]+[KMG]$/ {print $2;exit}')
        storage=$(number "$(df -k /mnt/hbdebug | awk '$NF=="/mnt/hbdebug" {print $4}')")
        ;;
esac
exec 4>CICINFO.TXT 5>CICINFO.JSON 6>COMPATIBILITY.TXT || exit 4
printf '{\n' >&5 || exit 4
sep=
field() {
    printf '%s = %s\n' "$1" "$2" >&4 || exit 4
    printf '%s  "%s": "%s"' "$sep" "$1" "$2" >&5 || exit 4
    sep=', '
}
field hardware unknown
field hmi_file_build "$build"
field hmi_bytes "$hs"
field hmi_cksum "$hc"
field dsp_identifier unknown
field dsp_bytes "$ds"
field dsp_cksum "$dc"
field qnx "$os"
field architecture "$arch"
field processor "${cpu:-unknown}"
field free_ram "${ram:-unknown}"
field hbdebug_free_kib "$storage"
for key in software_part hardware_part coding_index display_resolution audio microphone; do
    field "$key" unknown
done
field compatibility unknown
printf 'Vehicle compatibility unknown. File profiles only.\nHmiMain %s\nDSP bytes observed %s expected %s\n' "$build" "$ds" "$expected" >&6 || exit 4
assess() {
    status=$2
    if [ "$status" != unsupported ] && [ "$ds" != "$expected" ]; then status=unknown; fi
    field "$1" "$status"
    printf '%s profile %s\n' "$1" "$status" >&6 || exit 4
}
@ASSESS@
printf "\n}\n" >&5 || exit 4
printf 'See PROFILES.CSV for upstream commits. Size cannot verify DSP identity or active firmware.\n' >&6 || exit 4
exec 4>&- 5>&- 6>&-
printf 'COMPLETE\n' >&3 || exit 4
