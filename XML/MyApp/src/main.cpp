#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <regex>
#include <set>
#include <map>
#include <tinyxml2.h>
#include <filesystem>
#include <thread>
#include <mutex>

    namespace fs = std::filesystem;
using namespace tinyxml2;

class XMLProcessor
{
public:
    XMLProcessor(const std::string &filePath, const std::vector<std::string> &contentTagsOrRegexes, bool contentIsTag,
                 const std::string &groupingTagOrRegex, bool groupingIsTag)
        : filePath(filePath), contentTagsOrRegexes(contentTagsOrRegexes), contentIsTag(contentIsTag),
          groupingTagOrRegex(groupingTagOrRegex), groupingIsTag(groupingIsTag) {}

    std::vector<std::map<std::string, std::vector<std::string>>> process()
    {
        return groupingIsTag ? processByGroupingTag() : processByGroupingRegex();
    }

private:
    std::string filePath;
    std::vector<std::string> contentTagsOrRegexes;
    bool contentIsTag;
    std::string groupingTagOrRegex;
    bool groupingIsTag;

    std::vector<std::map<std::string, std::vector<std::string>>> processByGroupingTag()
    {
        std::vector<std::map<std::string, std::vector<std::string>>> results;
        XMLDocument doc;
        if (doc.LoadFile(filePath.c_str()) != XML_SUCCESS)
        {
            return results;
        }

        XMLElement *root = doc.RootElement();
        if (!root)
            return results;

        std::vector<XMLElement *> groupingElements;
        findElementsByXPath(root, groupingTagOrRegex, groupingElements);
        std::vector<std::string> groupingValues;
        for (auto *element : groupingElements)
        {
            if (element->GetText())
            {
                groupingValues.push_back(element->GetText());
            }
        }

        for (const auto &groupingValue : groupingValues)
        {
            std::map<std::string, std::vector<std::string>> result;
            result[groupingTagOrRegex].push_back(groupingValue);

            for (const auto &tagOrRegex : contentTagsOrRegexes)
            {
                if (contentIsTag)
                {
                    std::vector<XMLElement *> elements;
                    findElementsByXPath(root, tagOrRegex, elements);
                    for (auto *element : elements)
                    {
                        if (element->GetText())
                        {
                            result[tagOrRegex].push_back(element->GetText());
                        }
                    }
                }
                else
                {
                    std::string content = readFile(filePath);
                    std::regex regex(tagOrRegex);
                    std::smatch matches;
                    while (std::regex_search(content, matches, regex))
                    {
                        result[tagOrRegex].push_back(matches.str());
                        content = matches.suffix();
                    }
                }
            }
            results.push_back(result);
        }
        return results;
    }

    std::vector<std::map<std::string, std::vector<std::string>>> processByGroupingRegex()
    {
        std::vector<std::map<std::string, std::vector<std::string>>> results;
        std::string content = readFile(filePath);

        std::regex groupingRegex(groupingTagOrRegex);
        std::smatch groupingMatches;
        while (std::regex_search(content, groupingMatches, groupingRegex))
        {
            std::map<std::string, std::vector<std::string>> result;
            result[groupingTagOrRegex].push_back(groupingMatches.str());

            for (const auto &tagOrRegex : contentTagsOrRegexes)
            {
                if (contentIsTag)
                {
                    XMLDocument doc;
                    doc.Parse(content.c_str());
                    XMLElement *root = doc.RootElement();
                    std::vector<XMLElement *> elements;
                    findElementsByXPath(root, tagOrRegex, elements);
                    for (auto *element : elements)
                    {
                        if (element->GetText())
                        {
                            result[tagOrRegex].push_back(element->GetText());
                        }
                    }
                }
                else
                {
                    std::regex contentRegex(tagOrRegex);
                    std::smatch matches;
                    while (std::regex_search(content, matches, contentRegex))
                    {
                        result[tagOrRegex].push_back(matches.str());
                        content = matches.suffix();
                    }
                }
            }
            results.push_back(result);
            content = groupingMatches.suffix();
        }
        return results;
    }

    void findElementsByXPath(XMLElement *root, const std::string &xpath, std::vector<XMLElement *> &elements)
    {
        std::string delimiter = " > ";
        size_t pos = 0;
        XMLElement *current = root;

        while ((pos = xpath.find(delimiter)) != std::string::npos)
        {
            std::string tag = xpath.substr(0, pos);
            current = current->FirstChildElement(tag.c_str());
            xpath.erase(0, pos + delimiter.length());
        }

        if (current && current->FirstChildElement(xpath.c_str()))
        {
            elements.push_back(current->FirstChildElement(xpath.c_str()));
        }
    }

    std::string readFile(const std::string &filePath)
    {
        std::ifstream file(filePath);
        if (!file.is_open())
            return "";

        std::string content((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
        file.close();
        return content;
    }
};

void processFiles(const std::vector<std::string> &filePaths, const std::vector<std::string> &contentTagsOrRegexes, bool contentIsTag,
                  const std::string &groupingTagOrRegex, bool groupingIsTag, const std::string &outputFile)
{
    std::vector<std::map<std::string, std::vector<std::string>>> allResults;
    std::mutex mtx;

    auto processFunc = [&](const std::string &filePath)
    {
        XMLProcessor processor(filePath, contentTagsOrRegexes, contentIsTag, groupingTagOrRegex, groupingIsTag);
        std::vector<std::map<std::string, std::vector<std::string>>> results = processor.process();
        std::lock_guard<std::mutex> lock(mtx);
        allResults.insert(allResults.end(), results.begin(), results.end());
    };

    std::vector<std::thread> threads;
    for (const auto &filePath : filePaths)
    {
        threads.emplace_back(processFunc, filePath);
    }

    for (auto &thread : threads)
    {
        if (thread.joinable())
        {
            thread.join();
        }
    }

    std::ofstream outFile(outputFile);
    if (!outFile.is_open())
    {
        std::cerr << "Unable to open output file." << std::endl;
        return;
    }

    for (const auto &result : allResults)
    {
        for (const auto &[key, values] : result)
        {
            outFile << key << ": ";
            for (const auto &value : values)
            {
                outFile << value << " ";
            }
            outFile << std::endl;
        }
    }

    outFile.close();
    std::cout << "Extraction completed. Results saved to " << outputFile << std::endl;
}

std::vector<std::string> getFilePathsFromDirectory(const std::string &directoryPath)
{
    std::vector<std::string> filePaths;
    for (const auto &entry : fs::directory_iterator(directoryPath))
    {
        if (entry.path().extension() == ".xml" || entry.path().extension() == ".Xml")
        {
            filePaths.push_back(entry.path().string());
        }
    }
    return filePaths;
}

int main(int argc, char *argv[])
{
    std::string inputPath, outputFilePath, groupingFilter, contentFilter;
    bool isDirectory = false, contentIsTag = true, groupingIsTag = true;

    std::cout << "Enter input directory or file path: ";
    std::cin >> inputPath;

    std::cout << "Is the input a directory? (1 for yes, 0 for no): ";
    std::cin >> isDirectory;

    std::cout << "Enter output file path: ";
    std::cin >> outputFilePath;

    std::cout << "Enter grouping filter (e.g., 'nNF'): ";
    std::cin >> groupingFilter;

    std::cout << "Is the grouping filter a tag? (1 for yes, 0 for regex): ";
    std::cin >> groupingIsTag;

    std::cout << "Enter content filter (comma-separated tags or regexes): ";
    std::cin.ignore();
    std::getline(std::cin, contentFilter);

    std::cout << "Is the content filter a tag? (1 for yes, 0 for regex): ";
    std::cin >> contentIsTag;

    std::vector<std::string> filePaths;
    if (isDirectory)
    {
        filePaths = getFilePathsFromDirectory(inputPath);
    }
    else
    {
        filePaths.push_back(inputPath);
    }

    std::vector<std::string> contentFilters;
    std::stringstream ss(contentFilter);
    std::string item;
    while (std::getline(ss, item, ','))
    {
        contentFilters.push_back(item);
    }

    processFiles(filePaths, contentFilters, contentIsTag, groupingFilter, groupingIsTag, outputFilePath);

    return 0;
}
