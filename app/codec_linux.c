// Native SIMD compression, decompression and CRC-32 helpers for Explorer on Linux:
// libdeflate (AVX2/BMI2/PCLMULQDQ DEFLATE + CRC-32), zlib-ng (streaming raw DEFLATE/GZIP
// and parallel multi-part raw DEFLATE for huge ZIP entries), and libzstd (parallel multi-frame
// and streaming Zstandard).
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <libdeflate.h>
#include <linux/openat2.h>
#include <lzma.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <unistd.h>
#include <zlib.h>
#include <zstd.h>

// Layout must match `CodecStep` and `CodecSheet` in `app/sys.blood`.
typedef struct {
    uint64_t used;
    uint64_t made;
} CodecStep;

typedef struct {
    uint64_t at;
    uint64_t len;
    uint64_t size;
} CodecSheet;

static inline uint16_t load_u16_le(const uint8_t *p) {
    uint16_t v;
    memcpy(&v, p, sizeof(v));
    return v;
}

static inline uint32_t load_u32_le(const uint8_t *p) {
    uint32_t v;
    memcpy(&v, p, sizeof(v));
    return v;
}

static inline void store_u32_le(uint8_t *p, uint32_t v) {
    memcpy(p, &v, sizeof(v));
}

static bool pread_full(int fd, uint8_t *buf, size_t len, uint64_t off) {
    size_t done = 0;
    while (done < len) {
        ssize_t n = pread(fd, buf + done, len - done, (off_t)(off + done));
        if (n < 0) {
            if (errno == EINTR) continue;
            return false;
        }
        if (n == 0) return false;
        done += (size_t)n;
    }
    return true;
}

// --- Hardware-accelerated CRC-32 (libdeflate) ---

uint32_t blood_codec_crc32(uint32_t crc, const uint8_t *buf, size_t len) {
    if (len == 0) return crc;
    return libdeflate_crc32(crc, buf, len);
}

// --- libdeflate whole-buffer raw DEFLATE & indexed GZIP members ---

uint64_t blood_codec_deflate_comp_new(int32_t level) {
    return (uint64_t)(uintptr_t)libdeflate_alloc_compressor(level);
}

void blood_codec_deflate_comp_free(uint64_t h) {
    libdeflate_free_compressor((struct libdeflate_compressor *)(uintptr_t)h);
}

uint64_t blood_codec_deflate_bound(uint64_t h, size_t in_len) {
    return (uint64_t)libdeflate_deflate_compress_bound((struct libdeflate_compressor *)(uintptr_t)h, in_len);
}

uint64_t blood_codec_deflate_compress(uint64_t h, const uint8_t *in, size_t in_len, uint8_t *out, size_t out_cap) {
    struct libdeflate_compressor *c = (struct libdeflate_compressor *)(uintptr_t)h;
    if (!c || !out || out_cap == 0) return 0;
    static const uint8_t empty = 0;
    const uint8_t *src = (in_len == 0 && !in) ? &empty : in;
    return (uint64_t)libdeflate_deflate_compress(c, src, in_len, out, out_cap);
}

// RFC 1952 GZIP member with a 10-byte FEXTRA subfield ('E','X', len=4, total_member_len_u32).
// Every standard gzip reader ignores unknown FEXTRA subfields and concatenates members; Explorer's
// extractor uses the index to decompress members across all CPU cores in parallel.
#define EX_GZIP_HEAD_LEN 20u
#define EX_GZIP_TAIL_LEN 8u
#define EX_GZIP_OVERHEAD (EX_GZIP_HEAD_LEN + EX_GZIP_TAIL_LEN)

uint64_t blood_codec_gzip_member_compress(uint64_t h, const uint8_t *in, size_t in_len, uint8_t *out, size_t out_cap) {
    struct libdeflate_compressor *c = (struct libdeflate_compressor *)(uintptr_t)h;
    if (!c || !out || out_cap <= EX_GZIP_OVERHEAD) return 0;
    static const uint8_t empty = 0;
    const uint8_t *src = (in_len == 0 && !in) ? &empty : in;
    size_t csize = libdeflate_deflate_compress(c, src, in_len, out + EX_GZIP_HEAD_LEN, out_cap - EX_GZIP_OVERHEAD);
    if (csize == 0) return 0;
    uint64_t total = (uint64_t)EX_GZIP_OVERHEAD + (uint64_t)csize;
    if (total > 0xFFFFFFFFuLL) return 0;
    uint32_t crc = libdeflate_crc32(0, src, in_len);
    out[0] = 0x1Fu; out[1] = 0x8Bu; out[2] = 8u; out[3] = 0x04u; // ID1, ID2, CM=DEFLATE, FLG=FEXTRA
    out[4] = 0u;    out[5] = 0u;    out[6] = 0u; out[7] = 0u;    // MTIME=0 (deterministic)
    out[8] = 0u;    out[9] = 3u;                                 // XFL=0, OS=Unix
    out[10] = 8u;   out[11] = 0u;                                // XLEN=8
    out[12] = 'E';  out[13] = 'X';                               // SI1, SI2
    out[14] = 4u;   out[15] = 0u;                                // SLEN=4
    store_u32_le(out + 16, (uint32_t)total);
    store_u32_le(out + EX_GZIP_HEAD_LEN + csize, crc);
    store_u32_le(out + EX_GZIP_HEAD_LEN + csize + 4, (uint32_t)(in_len & 0xFFFFFFFFu));
    return total;
}

uint64_t blood_codec_deflate_decomp_new(void) {
    return (uint64_t)(uintptr_t)libdeflate_alloc_decompressor();
}

void blood_codec_deflate_decomp_free(uint64_t h) {
    libdeflate_free_decompressor((struct libdeflate_decompressor *)(uintptr_t)h);
}

int32_t blood_codec_deflate_decompress(uint64_t h, const uint8_t *in, size_t in_len, uint8_t *out, size_t out_cap, CodecStep *step) {
    struct libdeflate_decompressor *d = (struct libdeflate_decompressor *)(uintptr_t)h;
    if (!d || !step) return -1;
    uint8_t dummy = 0;
    const uint8_t *src = (in_len == 0 && !in) ? &dummy : in;
    uint8_t *dst = (out_cap == 0) ? &dummy : out;
    size_t actual_in = 0, actual_out = 0;
    enum libdeflate_result r = libdeflate_deflate_decompress_ex(d, src, in_len, dst, out_cap, &actual_in, &actual_out);
    step->used = (uint64_t)actual_in;
    step->made = (uint64_t)actual_out;
    return (r == LIBDEFLATE_SUCCESS) ? 0 : -1;
}

static bool is_ex_gzip_head(const uint8_t *p) {
    return p[0] == 0x1Fu && p[1] == 0x8Bu && p[2] == 8u && p[3] == 0x04u
        && p[10] == 8u && p[11] == 0u
        && p[12] == 'E' && p[13] == 'X'
        && p[14] == 4u && p[15] == 0u;
}

int32_t blood_codec_gzip_scan_sheet(int32_t fd, uint64_t at, uint64_t file_size, uint64_t target_size, uint64_t max_frame, uint64_t max_sheet, CodecSheet *out) {
    if (!out) return 0;
    out->at = at;
    out->len = 0;
    out->size = 0;
    uint64_t cur = at;
    uint8_t hdr[EX_GZIP_HEAD_LEN];
    uint8_t tail[EX_GZIP_TAIL_LEN];
    bool any = false;
    while (cur < file_size && out->size < target_size) {
        if (file_size - cur < EX_GZIP_OVERHEAD + 2u) return any ? 1 : 0;
        if (!pread_full(fd, hdr, sizeof(hdr), cur)) return any ? 1 : 0;
        if (!is_ex_gzip_head(hdr)) return any ? 1 : 0;
        uint64_t mlen = (uint64_t)load_u32_le(hdr + 16);
        if (mlen < EX_GZIP_OVERHEAD + 2u || mlen > file_size - cur) return any ? 1 : 0;
        if (cur - at + mlen > max_sheet) {
            if (any) break;
            return 0;
        }
        if (!pread_full(fd, tail, sizeof(tail), cur + mlen - EX_GZIP_TAIL_LEN)) return any ? 1 : 0;
        uint64_t isize = (uint64_t)load_u32_le(tail + 4);
        if (isize > max_frame) return any ? 1 : 0;
        if (any && out->size + isize > max_frame) break;
        cur += mlen;
        out->len = cur - at;
        out->size += isize;
        any = true;
    }
    return any ? 1 : 0;
}

int32_t blood_codec_gzip_members_decompress(uint64_t h, const uint8_t *in, size_t in_len, uint8_t *out, size_t out_cap, CodecStep *step) {
    struct libdeflate_decompressor *d = (struct libdeflate_decompressor *)(uintptr_t)h;
    if (!d || !step) return -1;
    uint8_t dummy = 0;
    size_t pos = 0, out_pos = 0;
    while (pos < in_len) {
        if (in_len - pos < EX_GZIP_OVERHEAD + 2u) return -1;
        const uint8_t *m = in + pos;
        if (!is_ex_gzip_head(m)) return -1;
        size_t mlen = (size_t)load_u32_le(m + 16);
        if (mlen < EX_GZIP_OVERHEAD + 2u || mlen > in_len - pos) return -1;
        uint32_t want_crc = load_u32_le(m + mlen - 8);
        size_t want_len = (size_t)load_u32_le(m + mlen - 4);
        if (want_len > out_cap - out_pos) return -1;
        uint8_t *dst = (want_len == 0) ? &dummy : (out + out_pos);
        size_t actual_in = 0, actual_out = 0;
        enum libdeflate_result r = libdeflate_deflate_decompress_ex(
            d, m + EX_GZIP_HEAD_LEN, mlen - EX_GZIP_OVERHEAD, dst, want_len, &actual_in, &actual_out);
        if (r != LIBDEFLATE_SUCCESS || actual_in != mlen - EX_GZIP_OVERHEAD || actual_out != want_len) return -1;
        if (want_len > 0 && libdeflate_crc32(0, dst, want_len) != want_crc) return -1;
        if (want_len == 0 && want_crc != 0) return -1;
        pos += mlen;
        out_pos += want_len;
    }
    step->used = (uint64_t)pos;
    step->made = (uint64_t)out_pos;
    return 0;
}

// --- zlib-ng multi-part raw DEFLATE (for huge ZIP files > 1 MiB) & streaming inflate ---

uint64_t blood_codec_zdef_new(int32_t level) {
    z_stream *s = (z_stream *)calloc(1, sizeof(z_stream));
    if (!s) return 0;
    if (deflateInit2(s, level, Z_DEFLATED, -15, 8, Z_DEFAULT_STRATEGY) != Z_OK) {
        free(s);
        return 0;
    }
    return (uint64_t)(uintptr_t)s;
}

void blood_codec_zdef_free(uint64_t h) {
    z_stream *s = (z_stream *)(uintptr_t)h;
    if (!s) return;
    deflateEnd(s);
    free(s);
}

uint64_t blood_codec_zdef_part(uint64_t h, const uint8_t *in, size_t in_len, uint8_t *out, size_t out_cap, int32_t is_last) {
    z_stream *s = (z_stream *)(uintptr_t)h;
    if (!s || !out || out_cap == 0 || in_len > 0x7FFFFFFFu || out_cap > 0x7FFFFFFFu) return 0;
    if (deflateReset(s) != Z_OK) return 0;
    static uint8_t empty = 0;
    s->next_in = (Bytef *)((in_len == 0 && !in) ? &empty : in);
    s->avail_in = (uInt)in_len;
    s->next_out = (Bytef *)out;
    s->avail_out = (uInt)out_cap;
    int ret = deflate(s, is_last ? Z_FINISH : Z_SYNC_FLUSH);
    if (is_last) {
        if (ret != Z_STREAM_END || s->avail_in != 0) return 0;
    } else {
        if (ret != Z_OK || s->avail_in != 0) return 0;
    }
    return (uint64_t)(out_cap - (size_t)s->avail_out);
}

uint64_t blood_codec_zinf_new(int32_t gzip) {
    z_stream *s = (z_stream *)calloc(1, sizeof(z_stream));
    if (!s) return 0;
    if (inflateInit2(s, gzip ? (16 + 15) : -15) != Z_OK) {
        free(s);
        return 0;
    }
    return (uint64_t)(uintptr_t)s;
}

void blood_codec_zinf_free(uint64_t h) {
    z_stream *s = (z_stream *)(uintptr_t)h;
    if (!s) return;
    inflateEnd(s);
    free(s);
}

int32_t blood_codec_zinf_reset(uint64_t h) {
    z_stream *s = (z_stream *)(uintptr_t)h;
    if (!s) return -1;
    return inflateReset(s) == Z_OK ? 0 : -1;
}

int32_t blood_codec_zinf_push(uint64_t h, const uint8_t *in, size_t in_len, uint8_t *out, size_t out_cap, CodecStep *step) {
    z_stream *s = (z_stream *)(uintptr_t)h;
    if (!s || !step) return -1;
    uint8_t dummy = 0;
    size_t cin = in_len > 0x7FFFFFFFu ? 0x7FFFFFFFu : in_len;
    size_t cout = out_cap > 0x7FFFFFFFu ? 0x7FFFFFFFu : out_cap;
    s->next_in = (Bytef *)((cin == 0 && !in) ? &dummy : in);
    s->avail_in = (uInt)cin;
    s->next_out = (Bytef *)((cout == 0) ? &dummy : out);
    s->avail_out = (uInt)cout;
    int ret = inflate(s, Z_NO_FLUSH);
    step->used = (uint64_t)(cin - (size_t)s->avail_in);
    step->made = (uint64_t)(cout - (size_t)s->avail_out);
    if (ret == Z_STREAM_END) return 1;
    if (ret == Z_OK || ret == Z_BUF_ERROR) return 0;
    return -1;
}

// --- libzstd parallel multi-frame and streaming Zstandard ---

uint64_t blood_codec_zstd_cctx_new(void) {
    return (uint64_t)(uintptr_t)ZSTD_createCCtx();
}

void blood_codec_zstd_cctx_free(uint64_t h) {
    ZSTD_freeCCtx((ZSTD_CCtx *)(uintptr_t)h);
}

uint64_t blood_codec_zstd_bound(size_t in_len) {
    return (uint64_t)ZSTD_compressBound(in_len);
}

uint64_t blood_codec_zstd_compress(uint64_t h, int32_t level, const uint8_t *in, size_t in_len, uint8_t *out, size_t out_cap) {
    ZSTD_CCtx *c = (ZSTD_CCtx *)(uintptr_t)h;
    if (!c || !out || out_cap == 0) return 0;
    static const uint8_t empty = 0;
    const uint8_t *src = (in_len == 0 && !in) ? &empty : in;
    size_t r = ZSTD_compressCCtx(c, out, out_cap, src, in_len, level);
    return ZSTD_isError(r) ? 0 : (uint64_t)r;
}

uint64_t blood_codec_zstd_dctx_new(void) {
    ZSTD_DCtx *d = ZSTD_createDCtx();
    if (d) {
        // Match previous 128 MiB max window limit.
        (void)ZSTD_DCtx_setParameter(d, ZSTD_d_windowLogMax, 27);
    }
    return (uint64_t)(uintptr_t)d;
}

void blood_codec_zstd_dctx_free(uint64_t h) {
    ZSTD_freeDCtx((ZSTD_DCtx *)(uintptr_t)h);
}

// Parse a ZSTD frame header from `b[0..had]` to get header_len, content_size (if known), and checksum flag.
static bool zstd_parse_head(const uint8_t *b, size_t had, uint64_t *header_len, uint64_t *content_size, bool *has_checksum) {
    if (had < 5) return false;
    uint8_t fhd = b[4];
    unsigned fcs_flag = fhd >> 6;
    bool single_seg = ((fhd >> 5) & 1u) != 0;
    bool checksum = ((fhd >> 2) & 1u) != 0;
    unsigned dict_flag = fhd & 3u;
    if (fhd & 0x08u) return false; // reserved bit
    if (dict_flag != 0) return false; // dictionary frames not supported
    static const uint8_t fcs_sizes[4] = { 0, 2, 4, 8 };
    size_t fcs_len = (fcs_flag == 0 && single_seg) ? 1u : fcs_sizes[fcs_flag];
    if (fcs_len == 0) return false; // unknown content size -> stream it
    size_t pos = 5u + (single_seg ? 0u : 1u);
    if (pos + fcs_len > had) return false;
    uint64_t csize = 0;
    if (fcs_len == 1) {
        csize = b[pos];
    } else if (fcs_len == 2) {
        csize = (uint64_t)load_u16_le(b + pos) + 256uLL;
    } else if (fcs_len == 4) {
        csize = (uint64_t)load_u32_le(b + pos);
    } else {
        memcpy(&csize, b + pos, 8);
    }
    *header_len = (uint64_t)(pos + fcs_len);
    *content_size = csize;
    *has_checksum = checksum;
    return true;
}

// Scans one or more independent ZSTD frames starting at `at`. Skips leading skippable frames
// without reading their payload (so a 4 GiB skippable frame costs 0 RAM). Returns 1 if a sheet
// was found (or all remaining bytes were skippable frames, with out->len == 0 and out->at == file_size),
// or 0 to fall back to streaming ZSTD decompression.
int32_t blood_codec_zstd_scan_sheet(int32_t fd, uint64_t at, uint64_t file_size, uint64_t target_size, uint64_t max_frame, uint64_t max_sheet, CodecSheet *out) {
    if (!out) return 0;
    uint64_t cur = at;
    uint8_t b[18];
    // Skip any leading skippable frames directly by advancing offset.
    while (cur < file_size) {
        if (file_size - cur < 8u) break;
        if (!pread_full(fd, b, 8u, cur)) return 0;
        uint32_t magic = load_u32_le(b);
        if ((magic & 0xFFFFFFF0u) != 0x184D2A50u) break;
        uint64_t skip = 8uLL + (uint64_t)load_u32_le(b + 4);
        if (skip > file_size - cur) return 0;
        cur += skip;
    }
    out->at = cur;
    out->len = 0;
    out->size = 0;
    if (cur >= file_size) return 1;

    uint64_t start = cur;
    bool any = false;
    while (cur < file_size && out->size < target_size) {
        size_t want = (file_size - cur < sizeof(b)) ? (size_t)(file_size - cur) : sizeof(b);
        if (want < 8u) return any ? 1 : 0;
        if (!pread_full(fd, b, want, cur)) return any ? 1 : 0;
        uint32_t magic = load_u32_le(b);
        uint64_t next = cur;
        uint64_t csize = 0;
        if ((magic & 0xFFFFFFF0u) == 0x184D2A50u) {
            uint64_t skip = 8uLL + (uint64_t)load_u32_le(b + 4);
            if (skip > file_size - cur) return any ? 1 : 0;
            if (any && (cur - start) + skip > max_sheet) break;
            if (!any && skip > max_sheet) return 0;
            next += skip;
        } else {
            if (magic != 0xFD2FB528u) return any ? 1 : 0;
            uint64_t hlen = 0;
            bool has_cksum = false;
            if (!zstd_parse_head(b, want, &hlen, &csize, &has_cksum)) return any ? 1 : 0;
            if (csize > max_frame) return any ? 1 : 0;
            if (any && out->size + csize > max_frame) break;
            next += hlen;
            for (;;) {
                uint8_t mark[3];
                if (next + 3u > file_size || !pread_full(fd, mark, 3u, next)) return any ? 1 : 0;
                uint32_t v = (uint32_t)mark[0] | ((uint32_t)mark[1] << 8) | ((uint32_t)mark[2] << 16);
                unsigned btype = (v >> 1) & 3u;
                if (btype == 3u) return any ? 1 : 0; // reserved block type
                uint64_t blen = (btype == 1u) ? 1uLL : (uint64_t)(v >> 3);
                if (3uLL + blen > file_size - next) return any ? 1 : 0;
                next += 3uLL + blen;
                if ((v & 1u) != 0u) break;
            }
            if (has_cksum) {
                if (4uLL > file_size - next) return any ? 1 : 0;
                next += 4uLL;
            }
            if (next - start > max_sheet) {
                if (any) break;
                return 0;
            }
        }
        cur = next;
        out->len = cur - start;
        out->size += csize;
        any = true;
    }
    return any ? 1 : 0;
}

int32_t blood_codec_zstd_decompress(uint64_t h, const uint8_t *in, size_t in_len, uint8_t *out, size_t out_cap, CodecStep *step) {
    ZSTD_DCtx *d = (ZSTD_DCtx *)(uintptr_t)h;
    if (!d || !step) return -1;
    uint8_t dummy = 0;
    size_t pos = 0, out_pos = 0;
    while (pos < in_len) {
        size_t fsize = ZSTD_findFrameCompressedSize(in + pos, in_len - pos);
        if (ZSTD_isError(fsize) || fsize == 0 || fsize > in_len - pos) return -1;
        uint32_t magic = (fsize >= 4) ? load_u32_le(in + pos) : 0;
        if ((magic & 0xFFFFFFF0u) == 0x184D2A50u) {
            pos += fsize;
            continue;
        }
        unsigned long long csize = ZSTD_getFrameContentSize(in + pos, fsize);
        if (csize == ZSTD_CONTENTSIZE_ERROR || csize == ZSTD_CONTENTSIZE_UNKNOWN || csize > out_cap - out_pos) return -1;
        uint8_t *dst = (csize == 0) ? &dummy : (out + out_pos);
        size_t r = ZSTD_decompressDCtx(d, dst, (size_t)csize, in + pos, fsize);
        if (ZSTD_isError(r) || r != (size_t)csize) return -1;
        pos += fsize;
        out_pos += r;
    }
    step->used = (uint64_t)pos;
    step->made = (uint64_t)out_pos;
    return 0;
}

int32_t blood_codec_zstd_stream_push(uint64_t h, const uint8_t *in, size_t in_len, uint8_t *out, size_t out_cap, CodecStep *step) {
    ZSTD_DCtx *d = (ZSTD_DCtx *)(uintptr_t)h;
    if (!d || !step) return -1;
    uint8_t dummy = 0;
    ZSTD_inBuffer ib = { (in_len == 0 && !in) ? &dummy : in, in_len, 0 };
    ZSTD_outBuffer ob = { (out_cap == 0) ? &dummy : out, out_cap, 0 };
    size_t r = ZSTD_decompressStream(d, &ob, &ib);
    step->used = (uint64_t)ib.pos;
    step->made = (uint64_t)ob.pos;
    if (ZSTD_isError(r)) return -1;
    return (r == 0) ? 0 : 1;
}

// --- Fast single-call archive file read & write (openat2 + I/O + futimens + close) ---

typedef struct {
    uint64_t flags;
    uint64_t mode;
    uint64_t resolve;
} OpenHowC;

#ifndef SYS_openat2
#define SYS_openat2 437
#endif

// Creates a new file `name` inside `dir_fd`, writes `data`, sets mtime, and closes it.
// Returns 0 on success, or positive errno on failure (unlinking any partial file).
int32_t blood_codec_write_file(int32_t dir_fd, const uint8_t *name, size_t name_len, uint32_t mode, int64_t mtime_sec, const uint8_t *data, size_t data_len) {
    if (!name || name_len == 0 || name_len > 255) return ENAMETOOLONG;
    if (memchr(name, '/', name_len) || memchr(name, '\0', name_len)) return EINVAL;
    if (data_len > 0 && !data) return EINVAL;
    char nbuf[256];
    memcpy(nbuf, name, name_len);
    nbuf[name_len] = '\0';
    OpenHowC how = {
        .flags = (uint64_t)(O_WRONLY | O_CREAT | O_EXCL | O_CLOEXEC | O_NOFOLLOW),
        .mode = (uint64_t)mode,
        .resolve = RESOLVE_BENEATH | RESOLVE_NO_SYMLINKS,
    };
    long fd = syscall(SYS_openat2, (long)dir_fd, nbuf, &how, (size_t)sizeof(how));
    if (fd < 0) return errno;
    int err = 0;
    size_t done = 0;
    while (done < data_len) {
        ssize_t n = write((int)fd, data + done, data_len - done);
        if (n < 0) {
            if (errno == EINTR) continue;
            err = errno;
            break;
        }
        if (n == 0) { err = EIO; break; }
        done += (size_t)n;
    }
    if (err == 0) {
        struct timespec ts[2] = { { .tv_sec = mtime_sec, .tv_nsec = 0 }, { .tv_sec = mtime_sec, .tv_nsec = 0 } };
        (void)futimens((int)fd, ts);
    }
    int c_err = (close((int)fd) < 0) ? errno : 0;
    if (err != 0 || c_err != 0) {
        (void)unlinkat(dir_fd, nbuf, 0);
        return (err != 0) ? err : c_err;
    }
    return 0;
}

// Opens a file relative to `dir_fd` with `openat2` (`resolve` flags), reads up to `out_len`
// bytes from offset `from`, and closes it. Returns 0 on success (with bytes read in step->made),
// or positive errno on failure. `path` must be NUL-terminated.
int32_t blood_codec_read_file(int32_t dir_fd, const uint8_t *path, uint64_t from, uint8_t *out, size_t out_len, uint64_t resolve, CodecStep *step) {
    if (!path || !step) return EINVAL;
    step->used = 0;
    step->made = 0;
    OpenHowC how = {
        .flags = (uint64_t)(O_RDONLY | O_CLOEXEC | O_NONBLOCK | O_NOFOLLOW),
        .mode = 0,
        .resolve = resolve,
    };
    long fd = syscall(SYS_openat2, (long)dir_fd, (const char *)path, &how, (size_t)sizeof(how));
    if (fd < 0) return errno;
    size_t done = 0;
    int err = 0;
    while (done < out_len) {
        ssize_t n = (from == 0)
            ? read((int)fd, out + done, out_len - done)
            : pread((int)fd, out + done, out_len - done, (off_t)(from + done));
        if (n < 0) {
            if (errno == EINTR) continue;
            err = errno;
            break;
        }
        if (n == 0) break;
        done += (size_t)n;
    }
    (void)close((int)fd);
    step->made = (uint64_t)done;
    return err;
}

// --- Multi-threaded in-process liblzma (XZ and legacy LZMA) ---

uint64_t blood_codec_xz_enc_new(uint32_t preset, uint32_t threads, uint64_t block_size) {
    lzma_stream *s = (lzma_stream *)calloc(1, sizeof(lzma_stream));
    if (!s) return 0;
    *s = (lzma_stream)LZMA_STREAM_INIT;
    lzma_mt mt;
    memset(&mt, 0, sizeof(mt));
    mt.flags = 0;
    mt.threads = threads < 1u ? 1u : (threads > 32u ? 32u : threads);
    mt.block_size = block_size;
    mt.timeout = 50u; // wake every 50 ms so cancellation during LZMA_FINISH is instant
    mt.preset = preset;
    mt.filters = NULL;
    mt.check = LZMA_CHECK_CRC64;
    if (lzma_stream_encoder_mt(s, &mt) != LZMA_OK) {
        free(s);
        return 0;
    }
    return (uint64_t)(uintptr_t)s;
}

uint64_t blood_codec_xz_dec_new(uint32_t threads, int32_t alone_lzma) {
    lzma_stream *s = (lzma_stream *)calloc(1, sizeof(lzma_stream));
    if (!s) return 0;
    *s = (lzma_stream)LZMA_STREAM_INIT;
    lzma_ret r;
    if (alone_lzma) {
        r = lzma_alone_decoder(s, 256uLL * 1024uLL * 1024uLL);
    } else {
        lzma_mt mt;
        memset(&mt, 0, sizeof(mt));
        mt.flags = LZMA_CONCATENATED;
        mt.threads = threads < 1u ? 1u : (threads > 32u ? 32u : threads);
        mt.timeout = 0u;
        mt.memlimit_threading = 256uLL * 1024uLL * 1024uLL;
        mt.memlimit_stop = 512uLL * 1024uLL * 1024uLL;
        r = lzma_stream_decoder_mt(s, &mt);
    }
    if (r != LZMA_OK) {
        free(s);
        return 0;
    }
    return (uint64_t)(uintptr_t)s;
}

void blood_codec_xz_free(uint64_t h) {
    lzma_stream *s = (lzma_stream *)(uintptr_t)h;
    if (!s) return;
    lzma_end(s);
    free(s);
}

int32_t blood_codec_xz_code(uint64_t h, const uint8_t *in, size_t in_len, uint8_t *out, size_t out_cap, int32_t finish, CodecStep *step) {
    lzma_stream *s = (lzma_stream *)(uintptr_t)h;
    if (!s || !step) return -1;
    uint8_t dummy = 0;
    s->next_in = (in_len == 0 && !in) ? &dummy : in;
    s->avail_in = in_len;
    s->next_out = (out_cap == 0) ? &dummy : out;
    s->avail_out = out_cap;
    lzma_ret r = lzma_code(s, finish ? LZMA_FINISH : LZMA_RUN);
    step->used = (uint64_t)(in_len - s->avail_in);
    step->made = (uint64_t)(out_cap - s->avail_out);
    if (r == LZMA_STREAM_END) return 1;
    if (r == LZMA_OK) return 0;
    return -1;
}
