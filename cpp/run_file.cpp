// run_file in.cf32 out.cf32 N a b c tau : clean a recording (complex float), print speed. Feeds 512 +- odd sizes.
#include "BirdieSuppressor.h"
#include <chrono>
#include <cstdio>
#include <cstdlib>
int main(int argc, char** argv) {
    if (argc < 8) { return 2; }
    std::vector<std::complex<float>> x; std::FILE* f = std::fopen(argv[1], "rb"); if (!f) { return 1; }
    std::fseek(f, 0, SEEK_END); x.resize(std::ftell(f) / 8); std::rewind(f); if (std::fread(x.data(), 8, x.size(), f) != x.size()) { return 1; } std::fclose(f);
    qmx::BirdieSuppressor s; s.setTimeConstant(std::atof(argv[7])); s.retune({ std::atoi(argv[3]), std::atoi(argv[4]), std::atoi(argv[5]), std::atoi(argv[6]) }, 0.0);
    auto t = std::chrono::steady_clock::now(); double worst = 0; std::size_t i = 0; int k = 0;
    while (i < x.size()) { std::size_t n = std::min<std::size_t>(x.size() - i, 512 + (k++ % 3) * 37); auto a = std::chrono::steady_clock::now(); s.process(&x[i], n); worst = std::max(worst, std::chrono::duration<double>(std::chrono::steady_clock::now() - a).count()); i += n; }
    double el = std::chrono::duration<double>(std::chrono::steady_clock::now() - t).count(); auto st = s.stats();
    std::printf("tracked %d subtracted %d removed %.1f dBFS CPU %.3f %% of real time, worst call %.0f us\n", st.tracked, st.subtracted, st.removedDbfs, 100 * el * s.kSampleRate / x.size(), worst * 1e6);
    f = std::fopen(argv[2], "wb"); std::fwrite(x.data(), 8, x.size(), f); std::fclose(f);
}
