# Targeted V10 only. No write handle to the input device.
stop() {
    stage "STOP $1"
    exit 5
}
[ "$machine/$arch" = HB_SH7785/shle ] || stop MACHINE
os=$(uname -r)
[ "$os" = 6.3.2 ] || stop RELEASE
l6=
read -r l6 < /etc/L6Version.txt
l6=${l6%%[!A-Za-z0-9]*}
[ "$l6" = M11222A ] || stop VERSION
d=/mnt/EFS_RO/DSP/DM642/dvd_dm642.bin
file_size() {
    line=$(ls -lnL "$1") || line=$(ls -l "$1") || return
    set -- $line
    case "$1" in -*) echo "$5";; esac
}
ds=$(file_size "$d")
[ "$ds" = 2363004 ] || stop DSP
for cmd in dd od; do
    type "$cmd" >/dev/null 2>&1 || stop "NO_$cmd"
done
# Test utility syntax and block skip semantics against the package marker.
set -- $(od -A n -v -t u1 -j 2 -N 4 CIC.TAG)
[ "$*" = "67 73 78 70" ] || stop OD_OPTIONS
[ "$(dd if=CIC.TAG bs=2 skip=1 count=2)" = CINF ] || stop DD_OPTIONS
src=/dev/fs0
[ -r "$src" ] || stop SOURCE
base=7602176
bytes() {
    raw=$(od -A n -v -t u1 -j "$1" -N "$2" "$src") || return 1
    wanted=$2
    set -- $raw
    [ "$#" -eq "$wanted" ] || return 1
    for x in "$@"; do
        case "$x" in 0|[1-9]|[1-9][0-9]|[12][0-9][0-9]) ;; *) return 1;; esac
        [ "$x" -le 255 ] || return 1
    done
    echo "$*"
}
# Limit all 32-bit fields to positive, small offsets before arithmetic.
word() {
    [ "$4" -le 3 ] || return 1
    echo $(( $1 + 256*$2 + 65536*$3 + 16777216*$4 ))
}
header=$(bytes "$base" 20) || stop SHORT_HEADER
set -- $header
case "$header" in "105 109 97 103 101 102 115 "*) ;; *) stop MAGIC;; esac
[ $(( $8 % 2 )) -eq 0 ] || stop ENDIAN
shift 8
total=$(word "$@") || stop IMAGE
shift 4
end=$(word "$@") || stop DIRECTORY
shift 4
pos=$(word "$@") || stop OFFSET
[ "$pos" -ge 88 ] && [ "$pos" -lt "$end" ] && [ "$end" -le 1048576 ] &&
    [ "$end" -lt "$total" ] && [ "$total" -le 33554432 ] || stop BOUNDS
stage IMAGE_OK
entries=0
hs=unknown
while [ $((pos+24)) -le "$end" ]; do
    entries=$((entries+1))
    [ "$entries" -le 512 ] || stop LIMIT
    meta=$(bytes $((base+pos)) 12) || stop SHORT_ENTRY
    set -- $meta
    size=$(( $1 + 256*$2 ))
    [ "$size" -ne 0 ] || break
    [ "$size" -ge 24 ] && [ $((pos+size)) -le "$end" ] || stop ENTRY
    shift 8
    if [ "$size" -ge 52 ] && [ $(( $2 / 16 )) -eq 8 ]; then
        item=$(bytes $((base+pos+24)) 28) || stop SHORT_NAME
        set -- $item
        shift 8
        if [ "$*" = "117 115 114 47 72 109 105 47 98 105 110 47 72 109 105 77 97 105 110 0" ]; then
            [ "$hs" = unknown ] || stop DUPLICATE
            set -- $item
            off=$(word "$@") || stop FILE_OFFSET
            shift 4
            hs=$(word "$@") || stop LENGTH
            [ "$off" -ge "$end" ] && [ "$hs" -ge 52 ] &&
                [ $((off+hs)) -le "$total" ] || stop EXTENT
        fi
    fi
    pos=$((pos+size))
done
[ "$hs" != unknown ] || stop NO_HMI
at=$((base+off))
elf=$(bytes "$at" 20) || stop SHORT_ELF
case "$elf" in "127 69 76 70 1 1 1 "*) ;; *) stop ELF;; esac
set -- $elf
shift 18
[ "$*" = "42 0" ] || stop NOT_SH
# Verify dd and od address the same ELF before opening the USB output.
set -- $(dd if="$src" bs=1 skip="$at" count=20 | od -A n -v -t u1)
[ "$*" = "$elf" ] || stop SEEK
stage HMI_LOCATED
# Split into aligned runs, never round the requested range up.
copy_hmi() {
    left=$hs
    # Align an initial fragment before the larger reads.
    for block in 1 2 4 8 16 32 64 128 256 512 1024 2048; do
        [ "$left" -ge "$block" ] || break
        [ $((at% (2*block))) -eq "$block" ] || continue
        dd if="$src" bs="$block" skip=$((at/block)) count=1 || return 1
        at=$((at+block))
        left=$((left-block))
    done
    for block in 4096 2048 1024 512 256 128 64 32 16 8 4 2 1; do
        [ $((at%block)) -eq 0 ] || continue
        count=$((left/block))
        [ "$count" -gt 0 ] || continue
        dd if="$src" bs="$block" skip=$((at/block)) count="$count" || return 1
        at=$((at+block*count))
        left=$((left-block*count))
    done
    [ "$left" -eq 0 ]
}
copy_hmi > HMI.BIN || stop COPY
[ "$(file_size HMI.BIN)" = "$hs" ] || stop SHORT_COPY
stage "HMI.BIN COPIED"
h=imagefs/usr/Hmi/bin/HmiMain
hb=unknown
build=unknown
dc=unknown
hc=unknown
cpu=SH7785
ram=unknown
storage=unknown
