C = "cycles/assets/img/"; J = "jaguar/assets/img/"; PM = "pire-marge/assets/img/"; PO = "porsche997/assets/img/"
SIG = dict(id="sig", name="Signature", kind="sig", window=(0, 3), chunks=["Moi, c'est", "*Guillaume~Herbin*,", "fondateur", "du programme *FORGE*."])
END = dict(id="fin", name="Carton de fin", kind="end", window=(3, 6), chunks=["Si tu veux", "apprendre ce *métier*,", "*abonne-toi*."])
def tail(n):
    return [dict(SIG, id=f"{n:02d}-signature"), dict(END, id=f"{n + 1:02d}-fin")]
def T(text, cue, top=330, size=104, slot="t"): return ("title", text, cue, top, size, slot)
def B(text, cue, top=820, size=190, slot="b"): return ("big", text, cue, top, size, slot)
def K(text, cue, top=1040, size=56, slot="k"): return ("kick", text, cue, top, size, slot)
def ST(text, cue, top=980, slot="b"): return ("stamp", text, cue, top, None, slot)
def SRC(text, cue, top=1200, slot="s"): return ("src", text, cue, top, None, slot)
HOOK = [("impact-bass-1", None, 0, 0.0, .26)]
