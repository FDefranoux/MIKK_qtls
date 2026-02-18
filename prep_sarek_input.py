import os
import pandas as pd
import argparse
import glob
import sys
import traceback

def main(input, copy_suffix='', output_folder='.'):
    if os.path.isdir(input):
        file_ls = glob.glob(os.path.join(os.path.abspath(input), '*_sequence*.txt*'))
    elif os.path.isfile(input):
        file_ls = pd.read_table(os.path.abspath(input), header=None)[0].tolist()
    else:
        print('Error with the input format')
        sys.exit()
    # print(os.path.join(folder, '*_sequence*.txt*'))
    fastq_df = pd.DataFrame(file_ls)
    try:
        fastq_df['sample'] = fastq_df[0].str.rsplit('/', n=1, expand=True)[1].str.replace('(_[12])?_sequence.*', '', regex=True)
        #print(fastq_df)
        # weird_df = fastq_df['sample'].nunique()[fastq_df['sample'].nunique() != 2]
        # if weird_df.shape[0] > 0: print('[WARNING] These samples have inconsistent number of sequences\n', weird_df.to_markdown())
        fastq_df['patient'] = fastq_df['sample']
        fastq_df['lane'] = 1
        fastq_df['num'] = 'fastq_' + fastq_df[0].str.rsplit('_', expand=True, n=2)[1]
    except Exception:
        print(traceback.format_exc())
        print(fastq_df.head().to_markdown())
        sys.exit()
    print(fastq_df)
    sarek_input_df = fastq_df.groupby(['patient', 'sample', 'lane', 'num'])[0].first().unstack().reset_index().dropna()
    print('[INFO] Saving the Sarek input samplesheet\n', sarek_input_df.head(5).to_markdown())
    #sarek_input_df.to_csv(f'{os.path.abspath(output_folder)}/heartrate_tox_input_sarek.csv', index=False)
    if copy_suffix != '':
        sarek_input_df.to_csv(f'{os.path.abspath(output_folder)}/heartrate_tox_input_sarek_{copy_suffix}.csv', index=False)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Script to prepare sarek input samplesheet from fastq file list')
    parser.add_argument('input', type=str, help='Folder where to recuperate the fastq files')
    parser.add_argument('-s', '--copy_suffix', type=str, help='Info to be used if file has to be copied')
    parser.add_argument('-o', '--output_folder', type=str, default='.', help='Where to save the outputs')

    args = parser.parse_args()
    main(**vars(args))

