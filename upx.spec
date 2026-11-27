Summary:	The Ultimate Packer for eXecutables
Name:		upx
Version:	5.3.1
Release:	1
License:	GPLv2+
Group:		Archiving/Compression
URL:		https://upx.github.io/
Source0:	https://github.com/upx/upx/releases/download/v%{version}/%{name}-%{version}-src.tar.xz
# 5.3 links the vendored UCL, zlib, bzip2 and zstd copies. There is
# no system-library switch, and cooker has no ucl-devel provider.
BuildRequires:	perl(Pod::Html)
BuildSystem:	cmake

# Pack and unpack a small ELF and a copy of upx. The compressor and
# the format filters are the hot paths.
%pgo
upx=
for cand in ./_OMV_rpm_build/upx ./_OMV_rpm_build/src/upx; do
	if [ -x "$cand" ]; then
		upx=$cand
		break
	fi
done
if [ -z "$upx" ]; then
	upx=$(find ./_OMV_rpm_build -type f -name upx -perm -111 | head -1)
fi
if [ -z "$upx" ]; then
	echo "PGO: instrumented upx not found" >&2
	find ./_OMV_rpm_build -name upx -type f || true
	exit 1
fi
train=$(mktemp -d)
trap 'rm -rf "$train"' EXIT
cat > "$train/hello.c" <<'EOF'
#include <stdio.h>
int main(void) { puts("upx-pgo"); return 0; }
EOF
cc -O2 -o "$train/hello" "$train/hello.c"
# A tiny ELF is below the -1 threshold (NotCompressibleException). -9
# still packs it. The upx binary itself exercises both levels.
"$upx" -9 "$train/hello"
"$upx" -t "$train/hello"
"$upx" -l "$train/hello"
"$upx" -d "$train/hello"
cp -a "$upx" "$train/upx-fast"
cp -a "$upx" "$train/upx-best"
"$upx" -1 "$train/upx-fast"
"$upx" -9 "$train/upx-best"
"$upx" -t "$train/upx-fast"
"$upx" -t "$train/upx-best"
"$upx" -d "$train/upx-fast"
"$upx" -d "$train/upx-best"

%description
UPX is an advanced executable file compressor. UPX will typically
reduce the file size of programs and DLLs by around 50%-70%, thus
reducing disk space, network load times, download times and other
distribution and storage costs.

Programs and libraries compressed by UPX are completely self-contained
and run exactly as before, with no runtime or memory penalty for most
of the supported formats.

UPX supports a number of different executable formats, including
Win95/98/ME/NT/2000 programs and DLLs, DOS programs, and Linux executables.

UPX is rated number one in the well known Archive Comparison Test. Visit
http://compression.ca/act-exepack.html

%files
%{_bindir}/*
%attr(644,root,man) %{_mandir}/man1/*
%doc %{_docdir}/upx
