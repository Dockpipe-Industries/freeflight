#include <Discovery.hpp>
#include <iostream>

/// Run the generated PipeLang assertions and propagate failures to CTest.
int main() {
    discovery::DiscoveryTests tests;
    const auto result = tests.Run();
    if (result.is_success() && result.value().empty())
        return 0;
    std::cerr << (result.is_success() ? result.value() : result.error()) << '\n';
    return 1;
}
