SAMPLE_FILE=$1
VCF_FILE=$2
OUTPUT=$3

/hps/software/users/birney/tomas/bcftools-1.9/bcftools view \
    -S $SAMPLE_FILE \
    -o $OUTPUT \
    $VCF_FILE