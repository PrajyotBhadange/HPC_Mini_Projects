// Parallel Matrix Multiplication Benchmark using OpenMP
// Compares single-threaded vs multi-threaded performance for large matrix multiplication.
//
// Compile: g++ -O2 -fopenmp matrix_mult.cpp -o matrix_mult
// Run:     ./matrix_mult [matrix_size] [num_threads]

#include <iostream>
#include <vector>
#include <chrono>
#include <cstdlib>
#include <iomanip>
#include <omp.h>

using Matrix = std::vector<std::vector<double>>;

// Fill a matrix with pseudo-random values
Matrix generateMatrix(int n) {
    Matrix m(n, std::vector<double>(n));
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            m[i][j] = static_cast<double>(rand() % 100) / 10.0;
    return m;
}

// Single-threaded matrix multiplication
Matrix multiplySerial(const Matrix &A, const Matrix &B, int n) {
    Matrix C(n, std::vector<double>(n, 0.0));
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            double sum = 0.0;
            for (int k = 0; k < n; k++)
                sum += A[i][k] * B[k][j];
            C[i][j] = sum;
        }
    return C;
}

// OpenMP parallel matrix multiplication
Matrix multiplyParallel(const Matrix &A, const Matrix &B, int n, int numThreads) {
    Matrix C(n, std::vector<double>(n, 0.0));
    omp_set_num_threads(numThreads);

    #pragma omp parallel for schedule(dynamic)
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            double sum = 0.0;
            for (int k = 0; k < n; k++)
                sum += A[i][k] * B[k][j];
            C[i][j] = sum;
        }
    }
    return C;
}

int main(int argc, char *argv[]) {
    int n = (argc > 1) ? std::atoi(argv[1]) : 400;
    int numThreads = (argc > 2) ? std::atoi(argv[2]) : omp_get_max_threads();

    std::cout << "Matrix size: " << n << "x" << n << "\n";
    std::cout << "Available hardware threads: " << omp_get_max_threads() << "\n";
    std::cout << "Threads used for parallel run: " << numThreads << "\n\n";

    Matrix A = generateMatrix(n);
    Matrix B = generateMatrix(n);

    // ---- Serial run ----
    auto startSerial = std::chrono::high_resolution_clock::now();
    Matrix Cserial = multiplySerial(A, B, n);
    auto endSerial = std::chrono::high_resolution_clock::now();
    double serialTime = std::chrono::duration<double>(endSerial - startSerial).count();

    // ---- Parallel run ----
    auto startParallel = std::chrono::high_resolution_clock::now();
    Matrix Cparallel = multiplyParallel(A, B, n, numThreads);
    auto endParallel = std::chrono::high_resolution_clock::now();
    double parallelTime = std::chrono::duration<double>(endParallel - startParallel).count();

    // ---- Correctness check ----
    bool correct = true;
    for (int i = 0; i < n && correct; i++)
        for (int j = 0; j < n && correct; j++)
            if (std::abs(Cserial[i][j] - Cparallel[i][j]) > 1e-6)
                correct = false;

    double speedup = serialTime / parallelTime;

    std::cout << std::fixed << std::setprecision(4);
    std::cout << "Serial time:    " << serialTime   << " s\n";
    std::cout << "Parallel time:  " << parallelTime << " s\n";
    std::cout << "Speedup:        " << speedup << "x\n";
    std::cout << "Result match:   " << (correct ? "PASS" : "FAIL") << "\n";

    return 0;
}
