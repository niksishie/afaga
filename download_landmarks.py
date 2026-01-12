import urllib.request
import bz2
import os

# Download the file
url = "http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2"
output_file = "shape_predictor_68_face_landmarks.dat"
temp_file = "temp_shape_predictor.dat.bz2"

print("Downloading facial landmark predictor file...")
urllib.request.urlretrieve(url, temp_file)

print("Extracting...")
with open(temp_file, 'rb') as source, open(output_file, 'wb') as dest:
    dest.write(bz2.decompress(source.read()))

# Clean up
os.remove(temp_file)
print(f"Successfully downloaded and extracted {output_file}")
print("You can now run the application!")
