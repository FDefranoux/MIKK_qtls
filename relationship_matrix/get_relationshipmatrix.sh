#!/bin/bash
#
#SBATCH --job-name=plink2
#SBATCH --output=plink.txt
#
#SBATCH --ntasks=1
#SBATCH --time=05:00:00
#SBATCH --mem-per-cpu=10GB


plink2 --make-rel square --vcf $1 "dosage=DS" --out $2

