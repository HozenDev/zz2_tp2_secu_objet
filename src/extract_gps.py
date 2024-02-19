import os
import argparse
import sys

### Argument Parser ###

class MyArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        sys.stderr.write('error: %s\n' % message)
        self.print_help()
        sys.exit(2)

ap = MyArgumentParser()
ap.add_argument("-n", "--name", help="name of the file to extract in files directory")
ap.add_argument("-f", "--file", help="path of the file to extract")
ap.add_argument("-l", "--list", help="list the files in files directory")
args = vars(ap.parse_args())

if args.get("name") == None and args.get("file") == None and args.get("list") == None:
    ap.error("Argument non valide")    
    
### Functions ###

def bytes_to_int(b):
  return int.from_bytes(b, byteorder='little', signed=False)

### Global ###

# Setting src dir the working directory
abspath = os.path.abspath(__file__)
dname = os.path.dirname(abspath)
os.chdir(dname)

# Set files availables
dir_files = "../files"
path_files = {
    "T0": "13caaf25c97e29c8b45ae2e4f9f8ac3b_T0_2e526",
    "T1091": "4d38d6490cf188270b61c1a3e9857097_T1091_b07ca",
    "T1092": "a38a3629b97aacab97855a2a5921385e_T1092_64c9d",
    "T39": "c85756023f98884535e2d920c4e611d0_T39_a537e",
}

if args.get("list") is not None:
    print("List of available files:")
    for keys in path_files.keys():
        print(f"Name: {keys}")
    exit(-1)

# Create csv directory if not exists
try:
    os.mkdir("../csv")
except FileExistsError:
    pass

file_header_size = 584
read_max = 1000

file_bin_path = "../files/fjdk"

if args.get("name") is not None:
    filename = args.get("name")
    if filename is not None:
        file_bin_path = os.path.join(dir_files, path_files[filename])

if args.get("file") is not None:
    file_path = args.get("file")
    if file_path is not None:
        filename = os.path.basename(file_path)
        filename = os.path.splitext(filename)[0]
        file_bin_path = args.get("file")
    
file_csv_path = f"../csv/{filename}.csv"

try:
    file_csv = open(file_csv_path, "w+")
    file_bin = open(file_bin_path, "rb")
except Exception as e:
    print("[ERROR] :", e)
    exit(-1)

### Treatment ###
    
print("Reading header...")
header = file_bin.read(file_header_size)
print("Read header finished.")

latitude = None

print("Reading coordinates...")
while read_max > 0:
    trame = file_bin.read(49)
    read_max -= 1
    if not trame:
        break

    temp_latitude = bytes_to_int(trame[26:30]) / 10_000_000

    if latitude != None and abs(latitude - temp_latitude) > 1 :
        continue
    
    latitude = temp_latitude
    longitude = bytes_to_int(trame[30:34]) / 10_000_000

    # print(f"Latitude: {latitude}, Longitude: {longitude}")
    file_csv.write(f"{latitude},{longitude}\n")
print("Read coordinates finished.")

print(f"{file_csv_path} created.")

file_csv.close()
file_bin.close()
