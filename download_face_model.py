import urllib.request
import os

def download_model():
    model_url = "http://dlib.net/files/dlib_face_recognition_resnet_model_v1.dat.bz2"
    output_file = "dlib_face_recognition_resnet_model_v1.dat.bz2"
    final_file = "dlib_face_recognition_resnet_model_v1.dat"
    
    if os.path.exists(final_file):
        print("Model file already exists.")
        return True
        
    print("Downloading face recognition model...")
    try:
        # Download the file
        urllib.request.urlretrieve(model_url, output_file)
        
        # Extract the .bz2 file
        import bz2
        with bz2.BZ2File(output_file, 'rb') as f_in:
            with open(final_file, 'wb') as f_out:
                f_out.write(f_in.read())
                
        # Remove the .bz2 file
        os.remove(output_file)
        print("Successfully downloaded and extracted the face recognition model.")
        return True
    except Exception as e:
        print(f"Error downloading the model: {e}")
        return False

if __name__ == "__main__":
    download_model()
