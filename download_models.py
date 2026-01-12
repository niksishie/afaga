import urllib.request
import os
import bz2

def download_file(url, output_path):
    print(f"Downloading {url}...")
    urllib.request.urlretrieve(url, output_path + '.bz2')
    print(f"Extracting {output_path}...")
    with bz2.BZ2File(output_path + '.bz2', 'rb') as f_in:
        with open(output_path, 'wb') as f_out:
            f_out.write(f_in.read())
    os.remove(output_path + '.bz2')
    print(f"Successfully downloaded and extracted {output_path}")

def main():
    models = {
        "shape_predictor_68_face_landmarks.dat": "http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2",
        "dlib_face_recognition_resnet_model_v1.dat": "http://dlib.net/files/dlib_face_recognition_resnet_model_v1.dat.bz2"
    }

    for filename, url in models.items():
        if not os.path.exists(filename):
            try:
                download_file(url, filename)
            except Exception as e:
                print(f"Error downloading {filename}: {e}")
        else:
            print(f"{filename} already exists, skipping download.")

if __name__ == "__main__":
    main()
