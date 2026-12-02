with open("2026/1/input.txt") as f:
    hmap = {}
    lines = f.readlines()
    for line in lines:
        line = line.strip()
        if hmap.get(line) != None:
            hmap[line] += 1
        else: 
            hmap[line] = 1
    sorted_hmap = sorted(hmap.items(), key=lambda x: x[1], reverse=False)
    print(int(sorted_hmap[0][0])*int(sorted_hmap[1][0])*int(sorted_hmap[2][0]))
