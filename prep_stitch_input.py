#from cov_calculation import coverage_from_mosdepth
import argparse
import pandas as pd
import subprocess
import os

# 1. TODO: Optional preparation of listposfile
# 2. preparation of samplesheet
# 3. TODO: with or without f1s
# 4. Downsampling TOCHECK


def main(list_file, coverage_file=None, f1s=True, downsampling=True, output_folder='.'):
    #file_out = subprocess.check_output(f'find {folder} -type f -name *cra?', shell=True)
    #files = pd.DataFrame(file_out.decode('utf-8').split('\n'), columns=['file_path'])
    files = pd.read_table(list_file, header=None, names=['file_path'])
    files['file'] = files['file_path'].str.rsplit('/', expand=True, n=1)[1]
    files['type'] = files['file'].str.rsplit('.', n=1, expand=True)[1]
    files['name'] = files['file'].str.split('.', expand=True)[0]
    stitch_samples = files.groupby(['name', 'type'])['file_path'].first().unstack().reset_index()
    stitch_samples.columns = ['sample', 'crai', 'cram']
    stitch_samples['high_cov'] = 'false'
    # if downsampling:
    #     if coverage_file:
    #         cov_df = pd.read_csv(coverage_file)
    #     else:
    #         folder_cov = subprocess.check_output(f'find {folder} -type f -name *cra?', shell=True)
    #         cov_df = coverage_from_mosdepth(folder + "*.md.mosdepth.summary.txt", output_folder='.', suffix='prep_stitch')
    #     print(cov_df.head())
    #     low_cov = cov_df[cov_df['cov'] < 0.01]['file']
    #     print(cov_df[cov_df['cov'] < 0.01].set_index('file')['cov'].round(1).value_counts())
    #     print(stitch_samples[stitch_samples['sample'].isin(low_cov)].shape)

    if f1s:
        stitch_samples['high_cov'] = 'false'
        stitch_samples.loc[stitch_samples['cram'].str.contains('f1s'), 'high_cov'] = 'true'
        print(stitch_samples['high_cov'].value_counts())

    stitch_samples[['sample','cram','crai','high_cov']].to_csv(f'{os.path.abspath(output_folder)}/stitch_file.csv', index=False) ##TODO: naming param

# TODO add preparation of pos_file


if __name__ == '__main__':

    parser = argparse.ArgumentParser(description='Script to prepare stitch input samplesheet from fastq file list')
    parser.add_argument('list_file', type=str, help='Path of file containing list of input cram/crai files')
    #parser.add_argument('folder', type=str, help='Folder where to recuperate the cram files')
    parser.add_argument('-c', '--coverage_file', type=str, help='File containing the coverage values')
    parser.add_argument('--f1s', action='store_true')
    parser.add_argument('--downsampling', action='store_true')
    parser.add_argument('-o', '--output_folder', type=str, default='.', help='Where to save the outputs')


    args = parser.parse_args()


    main(**vars(args))
