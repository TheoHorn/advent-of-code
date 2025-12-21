with open("2025/6/input.txt") as f:
    lines = f.readlines()
    
operators_line = lines[-1].strip()
data_lines = lines[:-1]

operators = operators_line.split(" ")
cope = []
for x in operators:
    if x != "":
        cope.append(x)

cdata = []
for line in data_lines:
    cline = []
    for value in line.split(" "):
        if value != "":
            cline.append(int(value))
    cdata.append(cline)

minx = 0
miny = 0
maxx = len(cdata[0])
maxy = len(cdata)

total = 0

for i in range(maxx):
    op = cope[i]
    current = 0 if op == "+" else 1
    for j in range(maxy):
        if op == "+":
            current += cdata[j][i]
        else:
            current *= cdata[j][i]
    total += current
print(total)