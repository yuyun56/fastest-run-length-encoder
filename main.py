import os


def main():
    f = os.listdir('/input')[0]
    s = open('/input/' + f, 'rb').read().rstrip()
    n = len(s)
    # Sample the first bytes and count adjacent equal pairs ("doubles")
    # with one big-int XOR: byte i of x ^ (x >> 8) is 0 exactly where
    # s[i] == s[i + 1]. The sample picks the cheapest method below.
    t = s[:4096]
    m = len(t)
    x = int.from_bytes(t, 'little')
    d = (x ^ (x >> 8)).to_bytes(m, 'little').count(0)
    if d * 10 > m * 9 and s == s[:1] * n:
        # One run for the whole line.
        out = s[:1] + str(n).encode()
    else:
        # Table of b'a0'..b'z9'; TN[c][k] raises IndexError for k >= 10,
        # which the try/except turns into the general formatting path.
        tn = [[]] * 256
        tn[97:123] = [[bytes((c, 48 + k)) for k in range(10)]
                      for c in range(97, 123)]
        if d * 8 < m:
            # Almost every run has length 1: interleave every letter
            # with '1' at C speed, then rewrite only the few longer
            # runs, located via the zero bytes of the same XOR trick
            # applied to the whole line.
            x = int.from_bytes(s, 'little')
            yb = (x ^ (x >> 8)).to_bytes(n, 'little')
            o = bytearray(b'1' * (2 * n))
            o[::2] = s
            find = yb.find
            pos = find(b'\0')
            if pos < 0:
                out = bytes(o)
            else:
                parts = []
                append = parts.append
                last = 0
                while pos >= 0:
                    end = pos + 1
                    while yb[end] == 0:
                        end += 1
                    run = end - pos + 1
                    append(o[last:pos + pos])
                    try:
                        append(tn[s[pos]][run])
                    except IndexError:
                        append(bytes((s[pos],)) + str(run).encode())
                    last = 2 * (pos + run)
                    pos = find(b'\0', end + 1)
                append(o[last:])
                out = b''.join(parts)
        elif d * 10 > m * 9:
            # Very long runs: groupby counts them in C.
            from itertools import groupby
            parts = []
            append = parts.append
            for c, g in groupby(s):
                run = len(list(g))
                try:
                    append(tn[c][run])
                except IndexError:
                    append(bytes((c,)) + str(run).encode())
            out = b''.join(parts)
        else:
            # General case: one plain loop over the bytes.
            parts = []
            append = parts.append
            prev = s[0]
            run = 1
            for c in s[1:]:
                if c == prev:
                    run += 1
                else:
                    try:
                        append(tn[prev][run])
                    except IndexError:
                        append(bytes((prev,)) + str(run).encode())
                    prev = c
                    run = 1
            try:
                append(tn[prev][run])
            except IndexError:
                append(bytes((prev,)) + str(run).encode())
            out = b''.join(parts)
    open('/output/' + f[:-2] + 'out', 'wb').write(out)


main()
