"""Build the 1.21.1 NeoForge candidate from the combined Forge output and shared Java source."""
import argparse
from pathlib import Path
from port import neo
H=Path(__file__).absolute().parent
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--server',required=True,type=Path,help='NeoForge 21.1.252 server, containing libraries/')
    a.add_argument('--jdk',required=True,type=Path,help='JDK 21')
    a.add_argument('--out',type=Path,default=H/'dist-neo')
    ns=a.parse_args()
    ns.out.mkdir(parents=True,exist_ok=False)
    neo.build(H,H/'dist/waystone_ruins-1.21.0-beta.3.jar',ns.server.resolve()/'libraries',ns.jdk.resolve()/'bin',ns.out.resolve())
