#include <compiler.hpp>
#include <fstream>
#include <iostream>
#include <sstream>

/// Compile the checked-in policy and optional tests using the pinned native model compiler.
int main(int argc, char **argv) {
    std::ostringstream source;
    for (int index = 3; index < argc; ++index) {
        std::ifstream input(argv[index]);
        if (!input || !(source << input.rdbuf() << '\n'))
            return 1;
    }
    try {
        const auto result = pipelang::models::compileObjects(source.str(), {argv[2]}, "discovery");
        std::ofstream output(argv[1]);
        output << result.at("header").get<std::string>();
        output.close();
        return output ? 0 : 1;
    } catch (const std::exception &error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
