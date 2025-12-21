with open("2025/5/input.txt") as f:
    data = f.readlines()

pos = data.index("\n")

ranges = data[:pos]
items = data[pos+1:]    

good_ranges = []
for rang in ranges:
    a,b = rang.strip().split("-")
    good_ranges.append((int(a),int(b)))


good_ranges.sort()

clean_ranges = []
for a,b in good_ranges:
    if not clean_ranges:
        clean_ranges.append((a,b))
        continue
    last_a, last_b = clean_ranges[-1]

    if a <= last_b:
        clean_ranges[-1] = (last_a, max(last_b, b))
    else:
        clean_ranges.append((a,b))

fresh=0
for range in clean_ranges:
    a,b = range
    fresh += b + 1 - a

print(fresh)