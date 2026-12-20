#include <rclcpp/rclcpp.hpp>
#include <thread>
#include <functional>
#include <chrono>
#include <iostream>
#include "cpp-httplib/httplib.h"

class DownLoader
{
public:
    void download(const std::string &url, const std::string &path, 
        std::function<void(const std::string &path, const std::string &content)> callback)
    {
        std::cout << "thread id: " << std::this_thread::get_id() << std::endl;
        httplib::Client client(url);
        auto resp = client.Get(path);
        if (resp && resp->status == 200)
        {
            callback(path, resp->body);
        }
    }

    void start_download(const std::string &url, const std::string &file_path, 
    std::function<void(const std::string &path, const std::string &result)> callback)
    {
        std::thread t(&DownLoader::download, this, url, file_path, callback);
        t.detach();
    }
};

int main()
{
    DownLoader downloader;
    auto word_count = [](const std::string &path, const std::string &content)
    {
        std::cout << "path: " << path <<", word count: " << content.size() 
            <<", content: " << content.substr(0, 9) << std::endl;
    };
    downloader.start_download("http://localhost:8000", "/novel1.txt", word_count);
    downloader.start_download("http://localhost:8000", "/novel2.txt", word_count);
    downloader.start_download("http://localhost:8000", "/novel3.txt", word_count);

    std::this_thread::sleep_for(std::chrono::seconds(10));
    std::cout << "done" << std::endl;

    return 0;
}
