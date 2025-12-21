with open("2025/5/input.txt") as f:
    data = f.readlines()

pos = data.index("\n")

ranges = data[:pos]
items = data[pos+1:]    

good_ranges = []
for range in ranges:
    a,b = range.strip().split("-")
    good_ranges.append((int(a),int(b)))

fresh = 0
for item in items:
    i = int(item.strip())
    for a,b in good_ranges:
        if a <= i and i <= b:
            fresh += 1
            print(i)
            break
print(fresh)