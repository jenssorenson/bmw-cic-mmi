#!/bin/ksh
PATH=/bin:/usr/bin:/sbin:/usr/sbin:/proc/boot:/mnt/EFS_RO/opt/bin:/mnt/EFS_RO/bin
LC_ALL=C
export PATH LC_ALL
set -f
exec 2>/dev/null
# Expand only known USB mount patterns. Require both package files.
found=no
set +f
for volume in /fs/usb0 /fs/usb1 /fs/usb2 /mnt/usb0 /mnt/usb1 /fs/umass0 /fs/umass1 /mnt/umass0 /mnt/umass1 /mnt/umass20100t12 \
    /fs/usb[0-9]* /mnt/usb[0-9]* /fs/umass[0-9]* /mnt/umass[0-9]*; do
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
for f in DIAGNOSTIC.LOG CICINFO.TXT CICINFO.JSON COMPATIBILITY.TXT DSP.BIN HMI.BIN; do
    [ ! -e "$f" ] || exit 3
done
set -C
echo START > DIAGNOSTIC.LOG || exit 4
stage() {
    echo "$1" >> DIAGNOSTIC.LOG || exit 4
}
stop_platform() {
    stage "STOP $1"
    exit 2
}
[ "$(uname -s)" = QNX ] || stop_platform OS
# Limit platform output to short, single-line identifiers. Never log stderr.
record_id() {
    case "$2" in
        '') stage "$1 EMPTY" ;;
        *[!A-Za-z0-9._+/-]*|?????????????????????????????????*) stage "$1 REDACTED" ;;
        *) stage "$1 $2" ;;
    esac
}
if arch=$(uname -m); then
    record_id UNAME_M "$arch"
else
    stage "UNAME_M ERROR $?"
    arch=
fi
if processor=$(uname -p); then
    record_id UNAME_P "$processor"
else
    stage "UNAME_P ERROR $?"
    processor=
fi
machine=$arch
case "$arch" in
    HB_SH7785)
        [ "$processor" = shle ] || stop_platform ARCH
        arch=$processor
        ;;
    sh|sh4|SH4|SH|shle|sh4le) ;;
    *) stop_platform ARCH ;;
esac
stage PLATFORM_OK
h=/usr/Hmi/bin/HmiMain
d=/mnt/EFS_RO/DSP/DM642/dvd_dm642.bin
# Fixed candidate paths only. Never walk directories or read flash devices.
choose_file() {
    for path in "$@"; do
        if [ -f "$path" ] && [ -r "$path" ]; then
            echo "$path"
            return
        fi
    done
    echo unknown
}
h=$(choose_file "$h" /proc/boot/HmiMain /ifs/usr/Hmi/bin/HmiMain /proc/boot/usr/Hmi/bin/HmiMain /mnt/EFS_RO/Hmi/bin/HmiMain)
d=$(choose_file "$d" /mnt/EFS_RO/DSP/dm642/dvd_dm642.bin)
fingerprint() {
    [ "$1" != unknown ] || return
    [ -f "$1" ] || return
    pair=$(cksum < "$1") && { echo "$pair"; return; }
    bytes=$(wc -c < "$1") && { echo "unknown $bytes"; return; }
    listing=$(ls -lnL "$1") || listing=$(ls -l "$1") || return
    set -- $listing
    case "$1" in -*) echo "unknown $5";; esac
}
number() {
    case "$1" in ''|*[!0-9]*) echo unknown;; *) echo "$1";; esac
}
set -- $(fingerprint "$h")
hc=$(number "$1")
hs=$(number "$2")
stage HMI_CHECKED
set -- $(fingerprint "$d")
dc=$(number "$1")
ds=$(number "$2")
stage DSP_CHECKED
build=unknown
if [ "$h" != unknown ]; then
    candidate=$(strings "$h" | awk '
    match($0,/CIC_L[56]_[A-Za-z0-9]+ B[0-9]+-[0-9]+-[0-9]+[A-Z]+ Build [0-9]+/) {
        v=substr($0,RSTART,RLENGTH)
        if (b && b!=v) bad=1
        b=v
    } END {if(!bad) print b}')
    case "$candidate" in CIC_L*) build="$candidate";; esac
fi
os=$(uname -r)
case "$os" in ''|*[!0-9.]*) os=unknown;; esac
cpu=unknown
ram=unknown
storage=unknown
l6=unknown
hb=unknown
allowed=no
case "$build" in
    @BLOCKED@) ;;
    *)
        allowed=yes
        # Read only the first line and accept specific software ID formats.
        v=
        if [ -f /etc/L6Version.txt ]; then
            read -r v < /etc/L6Version.txt
            v=${v%%[!A-Za-z0-9]*}
            case "$v" in [A-Z][0-9][0-9][0-9][0-9][0-9][A-Z]) l6=$v;; esac
        fi
        v=
        if [ -f /mnt/hbdata/.version ]; then
            read -r v < /mnt/hbdata/.version
            prefix=${v%%[!A-Za-z0-9_]*}
            case "$prefix" in *_[a-z][a-z]) prefix=${prefix%_??};; esac
            case "$prefix" in
                LxH_[A-Z]_[A-Z][0-9][0-9][0-9][0-9][0-9][A-Z]_CL*)
                    cl=${prefix##*_CL}
                    case "$cl" in ''|*[!0-9]*|?????????*) ;; *) hb=$prefix;; esac ;;
            esac
        fi
        info=$(pidin info) || info=
        set -- $info
        while [ "$#" -gt 0 ]; do
            case "$1" in
                SH[0-9][0-9][0-9][0-9]) cpu=$1;;
                FreeMem:)
                    value=${2%%/*}
                    case "$value" in
                        *[!0-9.KMG]*) ;;
                        [0-9]*[KMG]) ram=$value;;
                    esac ;;
            esac
            shift
        done
        disk=$(df -k /mnt/hbdebug) || disk=
        set -- $disk
        while [ "$#" -ge 6 ]; do
            if [ "$6" = /mnt/hbdebug ]; then
                storage=$(number "$4")
                break
            fi
            shift
        done
        ;;
esac
stage REPORTS
echo "CICINFO" > CICINFO.TXT || exit 4
echo '{' > CICINFO.JSON || exit 4
sep=
field() {
    echo "$1 = $2" >> CICINFO.TXT || exit 4
    echo "$sep  \"$1\": \"$2\"" >> CICINFO.JSON || exit 4
    sep=','
}
field hardware unknown
field hmi_readable_path "$h"
field dsp_readable_path "$d"
field l6_version "$l6"
field hbdata_build "$hb"
for tool in cksum wc ls strings awk pidin df cat cp; do
    if command -v "$tool" >/dev/null 2>&1 || type "$tool" >/dev/null 2>&1; then
        field "tool_$tool" available
    else
        field "tool_$tool" unavailable
    fi
done
field hmi_file_build "$build"
field hmi_bytes "$hs"
field hmi_cksum "$hc"
field dsp_identifier unknown
field dsp_bytes "$ds"
field dsp_cksum "$dc"
field qnx "$os"
field machine "$machine"
field architecture "$arch"
field processor "${cpu:-unknown}"
field free_ram "${ram:-unknown}"
field hbdebug_free_kib "$storage"
for key in software_part hardware_part coding_index display_resolution audio microphone; do
    field "$key" unknown
done
field compatibility unknown
echo 'Vehicle compatibility unknown. File profiles only.' > COMPATIBILITY.TXT || exit 4
echo "HmiMain $build" >> COMPATIBILITY.TXT || exit 4
echo "DSP bytes observed $ds" >> COMPATIBILITY.TXT || exit 4
echo '}' >> CICINFO.JSON || exit 4
echo 'Run assess.py on the computer for release profiles. Size alone cannot verify firmware.' >> COMPATIBILITY.TXT || exit 4
capture() {
    [ "$allowed" = yes ] && [ "$1" != unknown ] || return 0
    case "$2" in unknown|0|?????????*) return 0;; esac
    [ "$2" -le 33554432 ] || return 0
    if type cat >/dev/null 2>&1; then
        cat "$1" > "$3" || exit 4
    elif type cp >/dev/null 2>&1; then
        cp "$1" "$3" || exit 4
    else
        return 0
    fi
    stage "$3 COPIED"
}
capture "$d" "$ds" DSP.BIN
capture "$h" "$hs" HMI.BIN
stage COMPLETE
