import sys, struct
sys.path.insert(0, r"C:\Users\Mateo\Documents\Ai\ykw-re-data-map\tools")
import xq
b = open(r"C:\Users\Mateo\Documents\Ai\Deepseek\3ds\ykw1\view_sound.xq","rb").read()
n = struct.unpack_from("<10H", b, 4)
noms = ["nfunc","func_off","sym_off","nsym","inst_off","ninst","arg_off","narg","nvar","str_off"]
ch = dict(zip(noms, n))
print("en-tete :", {k: (("0x%X" % (v*4)) if k.endswith("off") else v) for k, v in ch.items()})
for nom, off_key, count_key in (("fonctions","func_off","nfunc"), ("symboles","sym_off","nsym"),
                                ("instructions","inst_off","ninst"), ("arguments","arg_off","narg")):
    off = ch[off_key]*4
    dec = xq.decompress_l5(b[off:])
    c = ch[count_key]
    print("  %-13s @0x%03X : %4d octets / %3d = %.2f" % (nom, off, len(dec), c, len(dec)/c if c else 0))
dec = xq.decompress_l5(b[ch["str_off"]*4:])
print("  chaines       @0x%03X : %d octets" % (ch["str_off"]*4, len(dec)))
# detail des symboles (8 o ?)
sym = xq.decompress_l5(b[ch["sym_off"]*4:])
print("\nsymboles, pas 8 :")
for i in range(min(6, len(sym)//8)):
    a, bb = struct.unpack_from("<II", sym, i*8)
    print("   [%d] 0x%08X 0x%08X" % (i, a, bb))
