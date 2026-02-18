directory=$1
position=$2

set -o pipefail
for files in "$directory/*.cram"; do
	echo $files
	samtools tview -p$position -dT $files
done
