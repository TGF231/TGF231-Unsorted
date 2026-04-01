import os
import zipfile

def create_zip_files(folder_path, files_per_zip):
    # Get all files in the specified folder
    all_files = [f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f))]
    
    # Calculate how many ZIP files will be created
    num_zips = (len(all_files) + files_per_zip - 1) // files_per_zip

    for i in range(num_zips):
        zip_filename = os.path.join(folder_path, f'archive_{i + 1}.zip')
        with zipfile.ZipFile(zip_filename, 'w') as zipf:
            # Add files to the zip file
            for file in all_files[i * files_per_zip:(i + 1) * files_per_zip]:
                zipf.write(os.path.join(folder_path, file), arcname=file)

    print(f'Created {num_zips} ZIP files.')

if __name__ == "__main__":
    # Prompt for the folder path
    folder_path = input("Enter the path to your folder: ")
    
    # Prompt for the number of files per zip with default value
    files_per_zip_input = input("Enter the number of files per ZIP (default is 100): ")
    files_per_zip = int(files_per_zip_input) if files_per_zip_input else 100

    # Create ZIP files
    create_zip_files(folder_path, files_per_zip)
