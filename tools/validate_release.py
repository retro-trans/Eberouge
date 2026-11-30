"""Validate uploaded Retro Trans assets with the same protocol used by SRW-Z."""
import argparse
from retro_trans.catalog import Catalog
from retro_trans.catalog_builder import release_record
from retro_trans.core import GitHubClient
def main():
    p=argparse.ArgumentParser();p.add_argument('tag');a=p.parse_args();repo='retro-trans/Eberouge';client=GitHubClient();release=client.json('https://api.github.com/repos/'+repo+'/releases/tags/'+a.tag);record=release_record(repo,release,client)
    if record is None:raise SystemExit('Missing BUILD-MANIFEST.json')
    Catalog({'schema_version':1,'releases':[record]});print('Published manifest, checksums, round-trip report and every patch asset verified.')
if __name__=='__main__':main()
