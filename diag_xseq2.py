import sys, struct
sys.path.insert(0, r"C:\Users\Mateo\Documents\Ai\ykw-re-data-map\tools")
import xq
ARC = r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\yw1_a.fa"
IDX = r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\arc0_index.txt"
DATA = 0x7CB78
blob = None
for line in open(IDX, encoding="utf-8", errors="replace"):
    p = line.rstrip("\n").split("\t")
    if len(p) == 3 and p[2] == "seq/view/view_sound.xq":
        with open(ARC, "rb") as f:
            f.seek(DATA + int(p[1])); blob = f.read(int(p[0]))
nfunc = struct.unpack_from("<H", blob, 4)[0]
func_off = struct.unpack_from("<H", blob, 6)[0] * 4
ninst = struct.unpack_from("<H", blob, 14)[0]
print("nfunc=%d func_off=0x%X ninst=%d" % (nfunc, func_off, ninst))
sec = xq.decompress_l5(blob[func_off:])
print("section fonctions decompressee : %d octets | /nfunc = %.1f" % (len(sec), len(sec)/nfunc))
for pas in (20, 24):
    print("\n--- pas de %d ---" % pas)
    for i in range(min(nfunc, 5)):
        d = sec[i*pas:(i+1)*pas]
        if len(d) < pas: break
        name_off, crc = struct.unpack_from("<II", d, 0)
        u = struct.unpack_from("<%dH" % ((pas-8)//2), d, 8)
        print("   [%d] name_off=0x%X crc=0x%08X u16=%s" % (i, name_off, crc, u))
