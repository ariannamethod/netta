"""Read retained tapes in an isolated tree. Arguments are three original repo roots."""
import hashlib, json, shutil, subprocess, sys
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[2]
scratch = here.parent / '.replay'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    assert __debug__ and len(sys.argv)==4
    scratch.mkdir()
    for i, source in enumerate(map(Path,sys.argv[1:]),38):
        name = f'turns/turn{i}'
        orig, work = root/name, scratch/name
        work.mkdir(parents=True,exist_ok=True)
        for path in orig.glob('*.json'):
            if path.name != 'VERIFY.json':
                shutil.copyfile(path,work/path.name)
        files = json.loads((orig/'FREEZE.json').read_bytes())['files']
        for rel, expected in files.items():
            path = root/rel if (root/rel).is_file() else source/rel
            assert sha(path)==expected, (rel,sha(path),expected)
            dest = scratch/rel
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy(path,dest)
        for part in ['data','results','memory']:
            (work/part).symlink_to((source/name/part).resolve(strict=True))
        print(i,len(files),'identities checked',flush=True)
        subprocess.run([sys.executable,'-B','verify.py'],cwd=work,check=True)
        digest = sha(work/'VERIFY.json')
        assert digest == sha(orig/'VERIFY.json')
        print(i,digest,'identical',flush=True)

if __name__=='__main__':
    main()
