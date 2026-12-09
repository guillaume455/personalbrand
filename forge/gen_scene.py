# ---- generic FORGE scene (forge/gen_scene.py, appended to the build.py of each series-1 reel by forge/make_reel.py)
# A scene = real photos full frame, hard cut at each cue, slow push-in; texts appear on cues and replace each other
# within a slot. sp["shots"] = [(image, cue or None, object-position)]; sp["items"] = [(kind, text, cue, top, size, slot)]
# kinds: title (lines separated by |), big, kick, stamp, src. A cue is "word" or ("word", n), the norm()-ed token.
GEN_CSS = """
    .§gbig { position: absolute; left: 30px; width: 1020px; text-align: center; font: 170px/1.02 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;
      text-shadow: 0 8px 40px rgba(0,0,0,0.7); opacity: 0; white-space: nowrap; }
    .§gkick { position: absolute; left: 40px; width: 1000px; text-align: center; font: 58px/1.1 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧;
      text-shadow: 0 4px 24px rgba(0,0,0,0.8); opacity: 0; }
    .§gst { position: absolute; left: 0; width: 1080px; text-align: center; opacity: 0; }
    .§gst span { display: inline-block; padding: 14px 32px; border: 6px solid ⟦LINE⟧; border-radius: 10px; background: rgba(10,10,10,0.88);
      font: 70px/1.05 ⟦FT⟧, sans-serif; color: ⟦TEXT⟧; transform: rotate(-5deg); }
    .§gsrc { position: absolute; left: 40px; width: 1000px; text-align: center; font: 30px/1.2 ⟦FU⟧, sans-serif; color: ⟦TEXT⟧; opacity: 0;
      letter-spacing: 0.08em; text-shadow: 0 2px 12px rgba(0,0,0,0.9); }
    .§title { text-shadow: 0 6px 30px rgba(0,0,0,0.75); }
    .§vid { position: absolute; left: 0; top: 0; width: 100%; height: 100%; object-fit: cover; filter: brightness(0.66) contrast(1.05); }
"""


def _cue(c, off=-0.12):
    if c is None:
        return "0"
    w, n = (c, 1) if isinstance(c, str) else c
    return f'Math.max(0.02, at("{w}", {n}) + ({off}))'


def gen(sp):
    def mk():
        shots, items = sp["shots"], sp.get("items", [])
        # shot start times in scene seconds, from the voice (CUR_W / CUR_DUR set by build() just before mk())
        def tcue(c):
            if c is None:
                return 0.0
            w, n = (c, 1) if isinstance(c, str) else c
            hits = [x[1] for x in CUR_W if x[0] == w]
            if len(hits) < n:
                raise SystemExit(f"gen: shot cue {w} #{n} not in the voice")
            return max(0.02, hits[n - 1] - 0.1)
        T = [tcue(c) for _, c, _ in shots] + [CUR_DUR + 0.1]
        st = ""
        for k, (img, c, pos) in enumerate(shots):
            if "." not in img and os.path.exists(f"assets/vid/{img}.mp4") and not os.environ.get("NOVID"):
                ms = pos if isinstance(pos, (int, float)) else 0
                d = round(min(T[k + 1], CUR_DUR) - T[k] + 0.05, 3)
                st += (f'<div id="§g{k}" class="§bg"><video id="§g{k}v" class="clip §vid" src="assets/vid/{img}.mp4" muted playsinline '
                       f'data-start="{round(T[k], 3)}" data-duration="{d}" data-media-start="{ms}" data-track-index="{30 + k}"></video></div>')
            else:
                f = img if "." in img else img + ".jpg"
                p_ = pos if isinstance(pos, str) else "50% 50%"
                st += f'<div id="§g{k}" class="§bg"><img src="assets/img/{f}" style="object-position:{p_}"></div>'
        st += '<div class="§veil"></div>'
        hud, js = "", MEDIA_JS + BG_JS + "\n      var SL = {}; function slot(s, id, t) { if (SL[s]) go(SL[s], { opacity: 0 }, t - 0.02, 0.08); SL[s] = id; }\n"
        starts = [_cue(c, -0.1) for _, c, _ in shots]
        for k in range(len(shots)):
            end = starts[k + 1] if k + 1 < len(shots) else "DUR + 0.1"
            z = (1.0, 1.12, -30) if k % 2 == 0 else (1.14, 1.0, 30)
            js += f'      bgcut("g{k}", {starts[k]}, ({end}) - ({starts[k]}), {z[0]}, {z[1]}, {z[2]});\n'
        for i, (kind, text, c, top, size, sl) in enumerate(items):
            iid = f"i{i}"
            t = _cue(c)
            first = c is None
            if kind == "title":
                lines = text.split("|")
                hud += title(iid, lines, top, size)
                js += f'      slot("{sl}", "{iid}", {t});\n'
                for j in range(len(lines)):
                    if first:
                        js += f'      tl.set($("{iid}-{j}"), {{ opacity: 1 }}, 0); tl.fromTo($("{iid}-{j}"), {{ scale: 1.12 }}, {{ scale: 1, duration: 0.45, ease: "expo.out", immediateRender: true }}, 0);\n'
                    else:
                        js += f'      slam("{iid}-{j}", {t} + {j * 0.14});\n'
                js += f'      stroke("{iid}", {t} + {0.2 + 0.14 * len(lines)});\n'
            else:
                cls = {"big": "§gbig", "kick": "§gkick", "stamp": "§gst", "src": "§gsrc"}[kind]
                inner = f"<span>{text}</span>" if kind == "stamp" else text
                fs = f"font-size:{size}px;" if size and kind != "stamp" else ""
                hud += f'<div id="§{iid}" class="{cls}" style="top:{top}px;{fs}">{inner}</div>'
                js += f'      slot("{sl}", "{iid}", {t});\n'
                if first:
                    js += f'      tl.set($("{iid}"), {{ opacity: 1 }}, 0); tl.fromTo($("{iid}"), {{ scale: 1.15 }}, {{ scale: 1, duration: 0.45, ease: "expo.out", immediateRender: true }}, 0);\n'
                elif kind in ("big", "stamp"):
                    js += f'      pre("{iid}", {{ opacity: 0, scale: 1.6 }}); go("{iid}", {{ opacity: 1, scale: 1 }}, {t}, 0.16, "expo.in");\n'
                    if kind == "stamp":
                        js += f'      shake("shk", {t} + 0.16, 10);\n'
                else:
                    js += f'      pre("{iid}", {{ opacity: 0, y: 24 }}); go("{iid}", {{ opacity: 1, y: 0 }}, {t}, 0.22, "expo.out");\n'
        sfx = list(sp.get("sfx", []))
        xcss = ""
        if "extra" in sp:   # custom drawn elements of this scene: (css, hud html, js), with § for the frame prefix
            xcss, xhud, xjs = sp["extra"]
            hud += xhud; js += xjs
        return BG_CSS + BIG_CSS + GEN_CSS + xcss, st, hud, js, (540, 900), sfx
    mk.__name__ = "gen_" + sp["id"]
    return mk
