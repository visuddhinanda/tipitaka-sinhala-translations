import sys

from source import P, T, sh

for arg in sys.argv[1:]:
    t, i, j = arg.split(":")
    arr = P if t == "p" else T
    print(" ".join(f"{k}" + sh(arr[k], 10) for k in range(int(i), int(j) + 1)))
