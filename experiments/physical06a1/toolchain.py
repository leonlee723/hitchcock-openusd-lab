"""Rehydrate the isolated SDK from reviewed archives, with no package manager writes."""
import sys,subprocess
from pathlib import Path
from source_identity import sha,load,LOCK,check
JAMMY='https://apt.llvm.org/jammy/'
def setup(lab:Path):
    sdk=lab/'sdk'
    sdk.mkdir()
    def archive(name,url,h):
        p=lab/name
        if not p.exists():
            subprocess.run(['curl','--proto','=https','--proto-redir','=https','-fsSL',url,'-o',p],check=True)
        check(sha(p)==h,'INVALID_ARTIFACT')
        return p
    packages=load(LOCK/'llvm.json')
    for n,spec in packages.items():
        p=archive(n+'.deb',JAMMY+spec['Filename'],spec['SHA256'])
        subprocess.run(['dpkg-deb','-x',p,sdk],check=True)
    z3=archive('z3.deb','https://archive.ubuntu.com/ubuntu/pool/universe/z/z3/libz3-4_4.8.12-1_amd64.deb',
        'd83fda4b2e58d9b30f0f85b02a3eb48ca7d33ca88e9d4584249e698bc2e451cf')
    subprocess.run(['dpkg-deb','-x',z3,sdk],check=True)
    lib=sdk/'usr/lib/x86_64-linux-gnu/libz3.so.4'
    (lab/'abi').mkdir()
    (lab/'abi/libz3.so.4').write_bytes(lib.read_bytes())
    exports=sdk/'usr/lib/llvm-22/lib/cmake/llvm/LLVMExports.cmake'
    text=exports.read_text()
    old='/usr/lib/x86_64-linux-gnu/libz3.so'
    check(old in text,'ABI_MISMATCH')
    exports.write_text(text.replace(old,str(lib)))
    glsl=archive('glsl.tar.xz','https://github.com/Genesis-Embodied-AI/quadrants-sdk-builds/releases/download/'
        'glslang-15.4.0-202610051822/glslang-15.4.0-manylinux_2_28_x86_64.tar.xz',
        'fdaab840fddc91acda447eaabb9d0f534177d40acff610bcefa81929a26954f0')
    (lab/'glsl').mkdir()
    subprocess.run(['tar','-xJf',glsl,'--strip-components=1','-C',lab/'glsl'],check=True)
    check((lab/'glsl/bin/glslangValidator').is_file(),'DEPENDENCY_MISMATCH')
if __name__=='__main__':setup(Path(sys.argv[1]).resolve())
