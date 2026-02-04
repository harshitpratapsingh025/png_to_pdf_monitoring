import img2pdf
from pathlib import Path
import time
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


# 1. Define the behavior for when a file is created
class MyHandler(FileSystemEventHandler):
    def on_created(self, event):
        # We only care about files, not new folders
        if not event.is_directory:
            file_path = event.src_path
            file_name = os.path.basename(file_path)
            time.sleep(0.5)
            with open(file_path, "rb") as f:
                # Read the first 8 bytes (PNG magic number length)
                magic_bytes = f.read(8)
                # The PNG signature is \x89PNG\r\n\x1a\n
                if magic_bytes == b"\x89PNG\r\n\x1a\n":
                    self.process_file(file_path, file_name)

    def process_file(self, path: str, file_name):
        try:
            convert_to_file = str(file_name).replace(".png", ".pdf")
            pdf_path = path.replace(file_name, "")
            if not os.path.exists(
                f"{pdf_path}PDF"
            ):  # Create the PDF folder if it doesn't exist
                os.makedirs(f"{pdf_path}PDF")
            convert_to = f"{pdf_path}PDF/{convert_to_file}"
            print(f"🔄 Converting {file_name} to PDF...")
            # os.remove(convert_to) # Delete the old pdf with the same name

            with open(path, "rb") as img:
                with open(convert_to, "wb") as f:
                    f.write(img2pdf.convert(img.read()))
                    print(f"Conversion complete: {convert_to}")
            size = os.path.getsize(path)
            print(f"📊 Processing file... Size: {size} bytes")
        except Exception as e:
            print(f"❌ Could not process file: {e}")


if __name__ == "__main__":
    # 2. Set the folder you want to watch
    # Use "." for current folder or a specific path like "C:/Users/Downloads"
    current_script_dir = Path(__file__).resolve().parent.parent
    png_file = "data"
    path_to_watch = current_script_dir / png_file

    # Create the folder if it doesn't exist yet
    if not os.path.exists(path_to_watch):
        os.makedirs(path_to_watch)

    # 3. Setup the Observer
    event_handler = MyHandler()
    observer = Observer()
    observer.schedule(event_handler, path_to_watch, recursive=False)

    # 4. Start the loop
    print(f"🚀 Monitoring started on: {os.path.abspath(path_to_watch)}")
    observer.start()

    try:
        while True:
            time.sleep(2)  # Keep the script running
    except KeyboardInterrupt:
        print("\n🛑 Stopping monitor...")
        observer.stop()

    observer.join()
