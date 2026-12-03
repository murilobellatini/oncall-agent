"""The report's stylesheet. Every colour is a variable made from palette.py; no hex value lives here."""

from __future__ import annotations

MEANINGS = ("failure", "guard", "success", "reasoning", "action", "observation")


def _tones() -> str:
    """One `.m-<meaning>` rule per meaning: `--c` the text colour, `--s` the soft tint, `--f` the fill."""
    return "".join(f".m-{m}{{--c:var(--{m}-ink);--s:var(--{m}-soft);--f:var(--{m})}}" for m in MEANINGS)


CSS = (
    """
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Inter,system-ui,"Segoe UI",sans-serif;padding:28px 18px}
.w{max-width:980px;margin:auto}
svg{width:1em;height:1em;stroke:currentColor;fill:none;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;flex:none}
.brand{display:flex;justify-content:space-between;color:var(--mute);font-size:13px;margin-bottom:14px}
.brand b{color:var(--ink)}
.hero{background:var(--card);border:1px solid var(--line);border-left:6px solid var(--f);border-radius:14px;padding:24px 26px}
.top{display:flex;gap:12px;align-items:center;flex-wrap:wrap;font-size:14px;color:var(--mute)}
.badge{display:inline-flex;align-items:center;gap:7px;background:var(--s);color:var(--c);font-weight:700;
letter-spacing:.06em;padding:6px 12px;border-radius:8px;font-size:13px}
h1{margin:12px 0 4px;font-size:28px;line-height:1.2}
.sub{margin:0;color:var(--mute);font-size:17px}
.cta{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}
.btn{display:inline-flex;align-items:center;gap:8px;text-decoration:none;font-weight:600;font-size:15px;padding:10px 16px;
border-radius:10px;border:1px solid var(--line);color:var(--ink);background:var(--card)}
.btn.pri{background:var(--reasoning-ink);border-color:var(--reasoning-ink);color:var(--card)}
.flow{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0}
.t,.box,details{background:var(--card);border:1px solid var(--line);border-radius:14px}
.t{padding:16px}
.ico{width:38px;height:38px;border-radius:10px;display:grid;place-items:center;font-size:20px;margin-bottom:10px;
background:var(--s);color:var(--c)}
.n{font-size:11px;letter-spacing:.1em;color:var(--mute);font-weight:700}
.big{font-size:18px;font-weight:700;margin-top:2px;overflow-wrap:anywhere}
.s{color:var(--mute);font-size:14px;margin-top:3px;overflow-wrap:anywhere}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.chip{display:inline-flex;align-items:center;gap:5px;font-size:12.5px;font-weight:600;padding:3px 9px;border-radius:99px;
background:var(--s);color:var(--c)}
.row{display:grid;grid-template-columns:1.25fr 1fr;gap:12px}.row.one{grid-template-columns:1fr}
.box{padding:20px}
.box h2{margin:0 0 12px;font-size:12px;letter-spacing:.1em;color:var(--mute)}
.todo{display:grid;grid-template-columns:auto 1fr auto;gap:12px;align-items:center;padding:12px 0;border-top:1px solid var(--line)}
.todo:first-of-type{border-top:0;padding-top:0}
.p{font-weight:700;border-radius:7px;padding:2px 8px;font-size:12px;background:var(--s);color:var(--c)}
.todo b{display:block;overflow-wrap:anywhere}.todo small{color:var(--mute)}
.todo .btn{padding:7px 12px;font-size:14px}
.bars{display:grid;gap:14px}
.bar .l{font-size:14px;font-weight:600;display:block}.bar .cap{display:block}
.cap{color:var(--mute);font-size:12.5px;font-weight:400}
.trk{height:10px;border-radius:99px;background:var(--track);margin:6px 0 3px;position:relative}
.fill{position:absolute;left:0;top:0;bottom:0;border-radius:99px;background:var(--f)}
.lim{position:absolute;top:-3px;bottom:-3px;width:2px;background:var(--ink)}
.now{position:absolute;top:-2px;width:14px;height:14px;margin-left:-7px;border-radius:50%;background:var(--f);
border:2px solid var(--card)}
details{padding:12px 16px;margin-top:10px}
summary{cursor:pointer;font-weight:600;display:flex;align-items:center;gap:8px}
details ul{margin:10px 0 2px;padding-left:20px}li{margin:3px 0}
details p{margin:10px 0 2px}
details h3{font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:var(--mute);margin:14px 0 0}
.step{margin:6px 0;padding:6px 10px;border-left:3px solid var(--f);overflow-wrap:anywhere}
.step b{color:var(--c);font-size:12px;text-transform:uppercase}
@media(max-width:820px){.flow{grid-template-columns:1fr 1fr}.row{grid-template-columns:1fr}
.todo{grid-template-columns:auto 1fr}.todo .btn{grid-column:1/-1}}
"""  # noqa: E501
    + _tones()
)
