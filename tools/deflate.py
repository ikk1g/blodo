"""Makes pkg/deflate out of Blood's own encoder: the level 6-9 planner and what it needs."""
import re, sys, pathlib
src = pathlib.Path(sys.argv[1]) / "std/compress/deflate/encode"
out = pathlib.Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)

def items(text):
    """Top-level items with their comments and attributes, in order."""
    lines = text.split("\n")
    got, head, i = [], [], 0
    while i < len(lines):
        l = lines[i]
        if re.match(r"(pub |priv )?(fn|const|struct|enum) ", l):
            name = re.match(r"(?:pub |priv )?(?:fn|const|struct|enum) ([A-Za-z0-9_.]+)", l).group(1)
            body = [l]
            # A definition ends at a line that closes it in the first column, or on its own line.
            opens = l.count("{") - l.count("}") + l.count("[") - l.count("]") + l.count("(") - l.count(")")
            while opens != 0:
                i += 1
                l = lines[i]
                body.append(l)
                opens += l.count("{") - l.count("}") + l.count("[") - l.count("]") + l.count("(") - l.count(")")
            got.append((name, "\n".join(head + body)))
            head = []
        else:
            head.append(l)
        i += 1
    return got

every = {}
order = []
for f in ["scratch", "huff", "tokens", "dp", "dispatch"]:
    text = (src / f"{f}.blood").read_text()
    # The file's own comment and namespace go away with the first item.
    text = text.split("namespace std.compress.deflate\n", 1)[1]
    for name, body in items(text):
        assert name not in every, name
        every[name] = (f, body)
        order.append(name)

want = ["deflate_planned", "CompressScratch", "CompressScratch.new"]
keep = set()
while want:
    n = want.pop()
    if n in keep or n not in every:
        continue
    keep.add(n)
    code = re.sub(r"//.*", "", every[n][1])
    for word in set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[a-z_][A-Za-z0-9_]*)?", code)):
        for w in {word, word.split(".")[0]}:
            if w in every and w not in keep:
                want.append(w)
print("kept", len(keep), "left out", len(order) - len(keep))
print("left out:", ", ".join(n for n in order if n not in keep))

def once(text, old, new):
    assert text.count(old) == 1, (text.count(old), old)
    return text.replace(old, new)

for f in ["scratch", "huff", "tokens", "dp", "dispatch"]:
    text = "\n".join(every[n][1].strip("\n") + "\n" for n in order if n in keep and every[n][0] == f)
    (out / f"{f}.blood").write_text(text)

HEAD = {
    "scratch": "/// Tables and working space kept from one part to the next.",
    "huff": "/// Huffman codes and how a block is written.",
    "tokens": "/// What a block will say, and where to cut one from the next.",
    "dp": """/// The planner of levels 6 to 9.
///
/// Notice: the optimal parser follows Zstandard (Copyright Meta Platforms, Inc., BSD License);
/// modified for Blood. See `pkg/deflate/NOTICES.md`.""",
    "dispatch": """/// The driver of levels 6 to 9.
///
/// Notice: the optimal parser follows Zstandard (Copyright Meta Platforms, Inc., BSD License);
/// modified for Blood. See `pkg/deflate/NOTICES.md`.""",
}
for f, head in HEAD.items():
    text = (out / f"{f}.blood").read_text()
    text = re.sub(r"(?<![.\w])stored_block_count\(", "std.compress.deflate.stored_block_count(", text)
    text = re.sub(r"\bCompressScratch\b", "Scratch", text)
    text = text.replace("mut out: Vec<u8>", "mut out: Sink")
    text = re.sub(r"^priv struct BlockPlan|^pub const CL_ORDER|^pub fn reverse_bits|^pub struct BitWriter",
                  lambda m: m.group(0).replace("pub ", "priv "), text, flags=re.M)
    if f == "scratch":
        text = once(text, "/// Reusable compression tables and block workspace for [[deflate_with_scratch_into]],\n/// [[deflate_level_with_scratch_into]], and [[deflate_zlib_level_with_scratch_into]].\n",
                    "/// Reusable compression tables and block workspace for [[part_into]].\n")
        text = once(text, "each call clears only the active hash-head slice in place via `memset` and produces output\n/// byte-identical to one-shot `deflate_level_into` across all levels and input sizes.",
                    "each call clears only the active hash-head slice in place via `memset`.")
        text = "/// RFC 1951's furthest look back.\npriv const WINDOW: u64 = 32_768\n" + text
    text = re.sub(r"(?<![.\w])(LENGTH_EXTRA|LENGTH_BASE|DIST_EXTRA|DIST_BASE)\b", r"std.compress.deflate.\1", text)
    if f == "huff":
        # The library lengthens a list without filling it, a way that is not open to others: here
        # what is written goes to a `Sink` instead, which stays at its full length.
        grow = [b for n, b in items(text) if n == "emit_grow_u8"]
        text = once(text, grow[0].strip("\n") + "\n\n", "")
        old = "    if out.items.len() < base + need {\n        emit_grow_u8(mut out.items, base, base + need)\n    }\n    if out.items.len() < base + need { return }\n"
        assert text.count(old) == 2
        text = text.replace(old, "    out.reserve_u8(need)\n")
        assert text.count("out.items.slice_u8_mut(base, base + need)") == 2
        text = text.replace("out.items.slice_u8_mut(base, base + need)", "out.bytes.slice_mut(base, base + need)")
        text = once(text, "out.items.len() >= 262_144u64", "out.bytes.len() >= 262_144u64")
        text = once(text, "out.truncate(base + bp)", "out.used = base + bp")
        text = once(text, "out.truncate(base + hp)", "out.used = base + hp")
    if f == "tokens":
        # The one change that matters: nothing here is ever the last block of its stream.
        text = once(text, "ts_write_all(mut slab, mut ts, mut w, mut out, input, input.len(), true)",
                    "// The whole difference with the standard encoder: more may follow.\n    ts_write_all(mut slab, mut ts, mut w, mut out, input, input.len(), false)")
    if f == "dp":
        text = once(text, "    let is_final: bool = run_end == n\n    emit_stored_multi(mut w, mut out, data, from, run_end, is_final)\n    if is_final { return (n, true) }\n",
                    "    // Never marked as the last one, not even at the end: more may follow.\n    emit_stored_multi(mut w, mut out, data, from, run_end, false)\n    if run_end == n { return (n, true) }\n")
        text = once(text, "flushing via `emit_stored_multi`. Returns `(run_end, finished)` where `finished` is true iff the\n/// final block reached `data.len()`, avoiding a trailing empty stored block.",
                    "flushing via `emit_stored_multi`. Returns `(run_end, finished)` where `finished` is true iff the\n/// last block reached `data.len()`.")
    (out / f"{f}.blood").write_text(head + "\nnamespace deflate\n\n" + text.strip("\n") + "\n")

(out / "part.blood").write_text('''/// Deflate in parts, so that several threads can share one big file. Blood's own encoder always
/// marks its last block as the end of the stream; here nothing is marked, and what comes out ends
/// on a whole byte, so parts can simply be put one after another. The end itself, which does need
/// the mark, is for the standard encoder.
namespace deflate

/// Where a part is written: the first `used` of `bytes`. The list only ever grows, so one sink
/// used again and again, setting `used` back to 0, asks for memory once.
pub struct Sink { pub bytes: Vec<u8>, pub used: u64 }

pub fn Sink.new() -> Sink { Sink { bytes: [], used: 0 } }

@inline
pub fn Sink.len(s: Sink) -> u64 { s.used }

/// Makes sure that `more` bytes fit after those already used.
@inline
pub fn Sink.reserve_u8(mut s: Sink, more: u64) {
    if s.bytes.len() - s.used < more { s.lengthen(more) }
}

@cold
priv fn Sink.lengthen(mut s: Sink, more: u64) {
    let want: u64 = std.num.max(s.used + more, s.bytes.len() * 2)
    let longer: Vec<u8> = Vec.filled<u8>(want, 0u8)
    longer.items.copy_from_slice(0, s.bytes[0..s.used], 0, s.used)
    s.bytes = move longer
}

@inline
pub fn Sink.push(mut s: Sink, byte: u8) {
    s.reserve_u8(1)
    s.bytes[s.used] = byte
    s.used += 1
}

pub fn Sink.push_bytes(mut s: Sink, more: [u8]) {
    s.reserve_u8(more.len())
    s.bytes.items.copy_from_slice(s.used, more, 0, more.len())
    s.used += more.len()
}

/// Appends `input` to `out` as one more part of a raw DEFLATE stream (RFC 1951), and gives how
/// many bytes that took. It looks back at nothing written before, so parts may be made in any
/// order. `level` goes from 6 to 9.
pub fn part_into(input: [u8], level: u8, mut scratch: Scratch, mut out: Sink) -> u64 {
    let base: u64 = out.len()
    let n: u64 = input.len()
    let w: BitWriter = BitWriter { acc: 0, nb: 0 }
    // Stored blocks end on a byte by themselves.
    if n <= 1_024 {
        emit_stored_multi(mut w, mut out, input, 0, n, false)
        return out.len() - base
    }
    out.reserve_u8(n / 2 + 64)
    let kept: u8 = if level < 6u8 { 6u8 } else if level > 9u8 { 9u8 } else { level }
    deflate_planned(mut w, mut out, input, kept, mut scratch.sc)
    // An empty stored block: the usual way to fill up the byte.
    emit_stored(mut w, mut out, input, n, n, false)
    out.len() - base
}
''')
(out / "package.blood").write_text('''/// `deflate`: raw DEFLATE in parts that can be joined, for compressing one file with every core.
/// Taken from Blood's standard library by `tools/deflate.py`; pure Blood, no capabilities.
Package {
    name: "deflate"
    caps: []
    batches: [
        Batch { name: "deflate", include: ["pkg/deflate/*.blood"] }
    ]
}
''')
