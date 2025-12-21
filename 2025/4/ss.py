with open("2025/4/input.txt") as f:
    lines = f.readlines()
    data = []
    for line in lines:
        row = []
        for c in line:
            if c == ".":
                row.append(0)
            elif c == "@":
                row.append(1)
        data.append(row)
    print(data)

minx = 0
miny = 0
maxx = len(data[0])
maxy = len(data)

total = 0

for j in range(maxy):
    for i in range(maxx):
        value = 0
        if data[j][i] == 1:
            for dj in (-1, 0, 1):
                for di in (-1, 0, 1):
                    if dj == 0 and di == 0:
                        continue
                    nj = j + dj
                    ni = i + di
                    if 0 <= nj < maxy and 0 <= ni < maxx:
                        value += data[nj][ni]
            if value < 4:
                total +=1

print(total)