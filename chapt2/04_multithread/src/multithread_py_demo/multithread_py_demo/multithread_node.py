import threading
import requests

class Downloader:
    def download(self, url, callback):
        print("Downloading:", url)
        response = requests.get(url)
        response.encoding = 'utf-8'
        callback(url, response.text)

    def start_download(self, url, callback):
        thread = threading.Thread(target=self.download, args=(url, callback))
        thread.start()

def download_callback(url, content):
    print("Downloaded:", url, "with content:", content, "共", len(content), "个字符")

def main():
    downloader = Downloader()
    downloader.start_download("http://localhost:8000/novel1.txt", download_callback)
    downloader.start_download("http://localhost:8000/novel2.txt", download_callback)
    downloader.start_download("http://localhost:8000/novel3.txt", download_callback)
