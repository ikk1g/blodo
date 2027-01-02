from pathlib import Path
for v in ['before','after']:
 p=Path(v+'/app/shots.blood')
 s=p.read_text()
 s=s[:s.index('        snap(l, mut g')] + '''        settle(l, mut g, mut sh, mut w, mut a)
        let start = std.perf.now_ns()
        send(sh, ui.engine.EV_KEY, CTRL, 103, 0)
        settle(l, mut g, mut sh, mut w, mut a)
        let elapsed = std.perf.now_ns() - start
        std.sys.Stdio.eprintln("grid $elapsed due ${a.prints.due.len()} made ${a.prints.made.len()}")
        if out != "-" { snap(l, mut g, mut sh, mut w, mut a, "grid") }
''' + s[s.rindex('    }\n    0u8\n}'):]
 p.write_text(s)
