# Importing functions 
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import argparse
# from pandas_plink import read_rel

def arg_parse():
    parser = argparse.ArgumentParser(description='Script to plot the relationship matrix')
    parser.add_argument('matrix', type=str, help='File containing the relationship matrix issued from plink')
    parser.add_argument('--meta', type=str, help='File containing the ids and metadata')
    parser.add_argument('--id', type=str, help='columns to use as id', default='#IID')
    parser.add_argument('--legend_row', type=str, help='column to use as color legend')
    parser.add_argument('--legend_col', type=str, help='column to use as color legend')
    parser.add_argument('--output', type=str, help='Name for the output plot', default='clustermap.png')
    parser.add_argument('--row_cluster', help='Clustering of the rows', action='store_true')
    parser.add_argument('--col_cluster', help='Clustering of the cols', action='store_true')
    return parser.parse_args()


def relationship_matrix(df, row_legend=dict(title='', serie=pd.Series(), palette='husl'), col_legend=dict(title='', serie=pd.Series(), palette='husl'), name='clustermap.png', row_cluster=False, col_cluster=False):
    if len(row_legend['serie']) != 0:
        row_legend['serie'] = row_legend['serie'].astype(str)
        lut_row = dict(zip(row_legend['serie'].astype(str).unique(), sns.color_palette(row_legend['palette'], row_legend['serie'].astype(str).nunique())))
        mapping_dict = row_legend['serie'].to_dict()
        row_colors = df.index.map(mapping_dict).astype(str).map(lut_row)
    else:
        row_colors=None

    if len(col_legend['serie']) != 0:
        col_legend['serie'] = col_legend['serie'].astype(str)
        lut_col = dict(zip(col_legend['serie'].astype(str).unique(), sns.color_palette(col_legend['palette'], col_legend['serie'].astype(str).nunique())))
        mapping_dict = col_legend['serie'].to_dict()
        col_colors = df.columns.map(mapping_dict).astype(str).map(lut_col)
    else:
        col_colors=None
    print(col_cluster, row_cluster)
    clust= sns.clustermap(df, method='ward', row_colors=row_colors, col_colors=col_colors, cmap='viridis', row_cluster=row_cluster, col_cluster=col_cluster)
    if  len(row_legend['serie']) != 0:
        for label in sorted(row_legend['serie'].astype(str).unique()):
            clust.ax_row_dendrogram.bar(0, 0,
                                        color=lut_row[label],
                                        label=label,
                                        linewidth=0)
            clust.ax_row_dendrogram.legend(title=row_legend['title'],
                                            loc="best",
                                            ncol=1,
                                            # bbox_to_anchor=(1.6, -1.6)
                                            )
    if  len(col_legend['serie']) != 0:
        for label in sorted(col_legend['serie'].astype(str).unique()):
            clust.ax_col_dendrogram.bar(0, 0,
                                        color=lut_col[label],
                                        label=label,
                                        linewidth=0)
            clust.ax_col_dendrogram.legend(title=col_legend['title'],
                                            loc="best",
                                            ncol=1,
                                            bbox_to_anchor=(1.6, -1.6)
                                            )    
    clust.savefig(name)


def main(matrix,  meta=None, id='#IID', legend_row=None, legend_col=None, col_cluster=False, row_cluster=False, output='line_clustermap.png'):
    # Loading relationship matrix ids and metadata
    if '.txt' in meta:
        meta_df = pd.read_table(meta)
    elif '.csv' in meta:
        meta_df = pd.read_csv(meta)
    else:
        meta = matrix.replace('.bin', '.id')

    # Loading the relationship matrix
    if matrix.split('.')[-1] == 'rel':
        df = pd.read_table(matrix, header=None)
        df.index = meta_df[id]
        df.columns = meta_df[id]
    else:
        arr = np.fromfile(matrix)
        df = pd.DataFrame(arr, index=meta_df[id], columns=meta_df[id])
    # assert meta_df[id].nunique() == df.shape[0], 'The number of ids needs to be unique'
#    print(df.head())  
#    print(meta_df.head())  
#    print(meta_df.set_index(id)[legend_col].value_counts(dropna=False), meta_df.set_index(id)[legend_row].value_counts(dropna=False))
    if legend_col: 
        col_legend_kwg=dict(title=legend_col, serie=meta_df.set_index(id)[legend_col], palette='bright')
    else:
        col_legend_kwg=dict(title='', serie=pd.Series(), palette='husl')
    if legend_row:
        row_legend_kwg=dict(title=legend_row, serie=meta_df.set_index(id)[legend_row], palette='colorblind')
    else:
        row_legend_kwg=dict(title='', serie=pd.Series(), palette='husl')
    print(row_cluster, col_cluster)
    relationship_matrix(df, row_legend=row_legend_kwg, col_legend=col_legend_kwg, name=output, col_cluster=col_cluster, row_cluster=row_cluster)

if __name__ == '__main__':
    args = arg_parse()
    main(**vars(args))
