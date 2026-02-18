import os
import subprocess
import argparse
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns 

def arg_parse():
    parser = argparse.ArgumentParser(description='Script to calculate coverage of sequencing files')
    group = parser.add_argument_group('Input')
    exclusive_group = group.add_mutually_exclusive_group(required=True)
    exclusive_group.add_argument('-c', '--coverage_file', type=str, help='Table containing coverage')
    exclusive_group.add_argument('-f', '--folder', type=str, help='Folder containing the mosdepth files to extract coverage from')
    parser.add_argument('-o', '--output_folder', type=str, default='.', help='Where to save the outputs')
    parser.add_argument('-s', '--suffix', type=str, default='', help='Suffix to name the files')
    parser.add_argument('-p', '--type_plot', type=str, choices=['hist_log', 'hist', 'bar', 'bar_bin', 'kde', 'kde_log'], default='hist_log', help='Type of plot')
    parser.add_argument('--color_plot', type=str, help='Name of the column for categorical coloring', default=None)
    parser.add_argument('--lowcov', type=float, help='Threshold to save low coverage files', default=None) 
    return parser.parse_args()
    

def coverage_from_mosdepth(folder, output_folder='.', suffix=''):
    cov={}

    file_out = subprocess.check_output(f'find {folder} -type f -name *.md.mosdepth.summary.txt', shell=True)
    file_ls = file_out.decode('utf-8').split('\n')

    print(f'[INFO] Found {len(file_ls)} corresponding files')
    for file in file_ls:
        try:
            df_file = pd.read_table(file)
            df_file = df_file[(df_file['chrom'].str.contains('region') == False) & (df_file['chrom'].isin(['total', 'MT']) == False)]
            cov[file] = df_file['bases'].sum() / df_file['length'].sum()
        except Exception as err:
            print('\n[WARNING] Issue with file:\t', file, '\t', err)
    cov_df = pd.DataFrame(cov, index=['cov']).T
    cov_df.reset_index(inplace=True)
    cov_df['ID'] = cov_df['index'].str.split('lane1', expand=True)[1].str.split('/', expand=True)[0].str.replace('lane1', '')
    cov_df['file_id'] = cov_df['index'].apply(os.path.dirname).apply(os.path.basename)
    print(cov_df.head().to_markdown())
    cov_df.to_csv(os.path.join(output_folder, f'coverage_df{suffix}.csv'), index=False)
    return cov_df

def plot_coverage(cov_df, output_folder='.', suffix='', type='hist_log', color=None):
    if type == 'hist_log':
        g = sns.histplot(data=cov_df, x='cov', log_scale=True, hue=color)
        g.get_figure().savefig(os.path.join(os.path.abspath(output_folder), f'coverage_hist_log{suffix}.png'))
    elif type == 'hist':
        g2 = sns.histplot(data=cov_df, x='cov', log_scale=False, hue=color)
        g2.get_figure().savefig(os.path.join(os.path.abspath(output_folder), f'coverage_hist{suffix}.png'))
    elif type == 'bar':
        g3 = sns.barplot(data=cov_df.sort_values('cov'), x='file', y='cov', hue=color)
        g3.get_figure().savefig(os.path.join(os.path.abspath(output_folder), f'coverage_bar{suffix}.png'))
    elif type == 'bar_bin':
        cov_df['cov_bin'] = pd.cut(cov_df['cov'], bins=[0,0.01, 0.1, 0.5, 1, 2, 3, 4, 5, 10, 50, 100, cov_df['cov'].max()+100]).astype(str)

        g4 = sns.countplot(data=cov_df.sort_values('cov'), y='cov_bin', hue=color)
        g4.get_figure().savefig(os.path.join(os.path.abspath(output_folder), f'coverage_bar_bin{suffix}.png'))
    elif type == 'kde':
        g2 = sns.displot(data=cov_df, x='cov', log_scale=False, hue=color, kind='kde')
        g2.savefig(os.path.join(os.path.abspath(output_folder), f'coverage_kde{suffix}.png'))       
    elif type == 'kde_log':
        g2 = sns.displot(data=cov_df, x='cov', log_scale=True, hue=color, kind='kde')
        g2.savefig(os.path.join(os.path.abspath(output_folder), f'coverage_kde_log{suffix}.png'))    
    else: 
        print('Choose between [hist_log, hist, bar, bar_bin, kde, kde_log]')


if __name__ == '__main__':
    args = arg_parse()
    
    if args.folder:
        cov_df = coverage_from_mosdepth(args.folder, output_folder=args.output_folder, suffix=args.suffix)
    else:
        cov_df = pd.read_csv(args.coverage_file)
    print('\n[INFO] Coverage overview\n{}'.format(pd.cut(cov_df['cov'], bins=[0, 0.0001, 0.001, 0.01, 0.1, 0.5, 1, 5, 10, 20, 50, 100, 1000]).value_counts().sort_index().to_markdown()))
    if args.lowcov:
        lowcov_df = cov_df[cov_df['cov'] < args.lowcov]
        print('\n[INFO] Found {} files with low coverage'.format(lowcov_df['ID'].nunique()))
        (lowcov_df['file_id'] + '.md.cram').to_csv('Low_coverage_files_inf{}{}.txt'.format(args.lowcov, args.suffix), index=False, header=False)
    plot_coverage(cov_df,  output_folder=args.output_folder, suffix=args.suffix, type= args.type_plot, color=args.color_plot)




