#include <compiler.hpp>
#include <fstream>
#include <iostream>
#include <sstream>

/// Build a fixed policy target from the staged inputs in its private build directory.
int main(int argc, char **argv) {
    if (argc != 2)
        return 1;
    const std::string model = argv[1];
    const bool tests = model == "DiscoveryTests";
    if (!tests && model != "ProjectRules")
        return 1;

    std::ostringstream source;
    std::ifstream rules("ProjectRules.pipe");
    if (!(source << rules.rdbuf()))
        return 1;
    if (tests) {
        std::ifstream assertions("DiscoveryTests.pipe");
        if (!(source << '\n' << assertions.rdbuf()))
            return 1;
    }
    try {
        const auto result = pipelang::models::compileObjects(source.str(), {model}, "discovery");
        std::ofstream output("Discovery.hpp");
        output << result.at("header").get<std::string>();
        output.close();
        return output ? 0 : 1;
    } catch (const std::exception &error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
